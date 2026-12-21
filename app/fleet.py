"""Pull workers that render a sheet and hand the file back.

The main process is the only update listener. A worker dials in, so a new
machine joins without a restart. If it stops calling, its job returns to the
main server and the bot keeps running.
"""
from __future__ import annotations

import asyncio
import hmac
import io
import json
import os
import re
import secrets
import tarfile
import time
from pathlib import Path


STALE_SEC = 20.0
LEASE_SEC = 180.0
REMEMBER_SEC = 600.0


class Fleet:
    def __init__(self, token: str) -> None:
        self.token = token
        self._lock = asyncio.Lock()
        self._workers: dict[str, dict] = {}
        self._jobs: dict[str, asyncio.Future] = {}
        self._progress: dict[str, object] = {}
        self._assigned: dict[str, str] = {}

    def allowed(self, header: str | None) -> bool:
        if not self.token or not header:
            return False
        return hmac.compare_digest(self.token, header.strip())

    async def beat(self, name: str, slots: int) -> None:
        now = time.monotonic()
        async with self._lock:
            row = self._workers.setdefault(name, {"slots": 1, "busy": 0, "seen": now})
            row["slots"] = max(1, int(slots))
            row["seen"] = now

    async def try_reserve(self) -> str | None:
        now = time.monotonic()
        async with self._lock:
            for name, row in self._workers.items():
                if now - float(row["seen"]) > STALE_SEC:
                    continue
                if int(row["busy"]) >= int(row["slots"]):
                    continue
                if name in self._assigned:
                    continue
                row["busy"] = int(row["busy"]) + 1
                row["seen"] = now
                return name
        return None

    async def release(self, name: str) -> None:
        async with self._lock:
            row = self._workers.get(name)
            if row is not None:
                row["busy"] = max(0, int(row["busy"]) - 1)
            job_id = self._assigned.pop(name, None)
            if job_id:
                self._jobs.pop(job_id, None)
                self._progress.pop(job_id, None)

    async def handoff(self, name: str, spec: dict, progress=None, timeout: float = 900.0):
        job_id = secrets.token_hex(8)
        loop = asyncio.get_running_loop()
        future: asyncio.Future = loop.create_future()
        payload = dict(spec)
        payload["id"] = job_id
        async with self._lock:
            self._jobs[job_id] = future
            self._progress[job_id] = progress
            self._assigned[name] = job_id
            row = self._workers.setdefault(name, {"slots": 1, "busy": 1, "seen": time.monotonic()})
            row["spec"] = payload
            row["seen"] = time.monotonic()
        try:
            result = await asyncio.wait_for(future, timeout)
        except (asyncio.TimeoutError, asyncio.CancelledError):
            result = None
        finally:
            async with self._lock:
                self._jobs.pop(job_id, None)
                self._progress.pop(job_id, None)
                if self._assigned.get(name) == job_id:
                    self._assigned.pop(name, None)
                    row = self._workers.get(name)
                    if row is not None:
                        row.pop("spec", None)
        if not isinstance(result, dict):
            return None
        return result.get("path")

    async def sweep(self) -> None:
        """Only take a job back when the worker has really gone quiet.

        A short gap is normal while ffmpeg is busy. Reclaiming then makes the
        main server restart a sheet the worker is still building, as soon as
        the main server's own job finishes and the local slot frees.
        """
        now = time.monotonic()
        failed: list[asyncio.Future] = []
        async with self._lock:
            for name, row in self._workers.items():
                age = now - float(row["seen"])
                limit = LEASE_SEC if name in self._assigned else STALE_SEC
                if age <= limit:
                    continue
                job_id = self._assigned.pop(name, None)
                row["busy"] = 0
                row.pop("spec", None)
                if not job_id:
                    continue
                future = self._jobs.get(job_id)
                if future is not None and not future.done():
                    failed.append(future)
        for future in failed:
            if not future.done():
                future.set_result({"path": None, "error": "offline"})

    async def take_job(self, name: str, slots: int) -> dict | None:
        await self.beat(name, slots)
        async with self._lock:
            row = self._workers.get(name) or {}
            spec = row.get("spec")
            if isinstance(spec, dict):
                row["spec"] = None
                return spec
        return None

    async def note_progress(self, job_id: str, stage: str, current: int, total: int) -> None:
        async with self._lock:
            progress = self._progress.get(job_id)
            row_name = next((name for name, jid in self._assigned.items() if jid == job_id), None)
            if row_name and row_name in self._workers:
                self._workers[row_name]["seen"] = time.monotonic()
        if progress is not None:
            try:
                progress(stage, current, total)
            except Exception:
                return

    async def finish(self, job_id: str, path: Path | None, error: str) -> bool:
        async with self._lock:
            future = self._jobs.get(job_id)
        if future is None or future.done():
            return False
        future.set_result({"path": path, "error": error})
        return True

    def display_name(self, name: str) -> str:
        try:
            index = list(self._workers).index(name) + 1
        except ValueError:
            index = 1
        return f"副节点 {index}"

    async def status_lines(self, local_busy: bool) -> list[str]:
        now = time.monotonic()
        async with self._lock:
            rows = list(self._workers.items())
        lines = ["服务器：", "· 主节点 在线 · " + ("处理中" if local_busy else "空闲")]
        fresh = False
        for index, (name, row) in enumerate(rows, start=1):
            age = now - float(row["seen"])
            if age > REMEMBER_SEC:
                continue
            fresh = True
            if age > STALE_SEC and name not in self._assigned:
                state = "离线"
            elif int(row["busy"]) > 0 or name in self._assigned:
                state = "处理中"
            else:
                state = "空闲"
            lines.append(f"· 副节点 {index} {state} · 线程 {int(row['slots'])}")
        if not fresh:
            lines.append("· 副服务器 无")
        return lines


def app_bundle() -> bytes:
    buf = io.BytesIO()
    root = Path(__file__).resolve().parent
    with tarfile.open(fileobj=buf, mode="w:gz") as archive:
        for path in sorted(root.glob("*.py")):
            archive.add(path, arcname=f"app/{path.name}")
        req = root.parent / "requirements.txt"
        if req.is_file():
            archive.add(req, arcname="requirements.txt")
    return buf.getvalue()


def worker_env(name: str) -> bytes:
    safe = re.sub(r"[^A-Za-z0-9_-]", "", name)[:32] or "node"
    lines = []
    for key in ("BOT_TOKEN", "TG_API_ID", "TG_API_HASH", "FLEET_TOKEN"):
        value = os.environ.get(key, "").strip()
        if value:
            lines.append(f"{key}={value}")
    lines.extend([
        "FLEET_URL=http://127.0.0.1:8792",
        "FLEET_SLOTS=1",
        f"FLEET_NAME={safe}",
        "ACCESS_FILE=/opt/vthumb/data/access.json",
    ])
    return ("\n".join(lines) + "\n").encode()


async def serve_fleet(fleet: Fleet, host: str, port: int) -> asyncio.AbstractServer:
    async def _send(writer: asyncio.StreamWriter, status: int, payload: bytes) -> None:
        reason = {200: "OK", 400: "Bad", 401: "No", 404: "No", 409: "Gone"}.get(status, "Err")
        writer.write(
            f"HTTP/1.1 {status} {reason}\r\nContent-Length: {len(payload)}\r\nConnection: close\r\n\r\n".encode()
            + payload
        )
        await writer.drain()
        writer.close()

    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            request = await reader.readuntil(b"\r\n\r\n")
            head, _, _rest = request.partition(b"\r\n\r\n")
            lines = head.decode("latin1", "replace").split("\r\n")
            parts = lines[0].split(" ")
            path = parts[1].split("?", 1)[0] if len(parts) > 1 else "/"
            headers = {}
            for line in lines[1:]:
                if ":" in line:
                    key, value = line.split(":", 1)
                    headers[key.strip().lower()] = value.strip()
            length = int(headers.get("content-length") or "0")
            body = await reader.readexactly(length) if length else b""
            if not fleet.allowed(headers.get("x-fleet-token")):
                await _send(writer, 401, b"unauthorized")
                return
            if path == "/fleet/v1/poll":
                data = json.loads(body.decode() or "{}")
                job = await fleet.take_job(str(data.get("name") or "worker"), int(data.get("slots") or 1))
                await _send(writer, 200, json.dumps({"job": job}).encode())
                return
            if path == "/fleet/v1/beat":
                data = json.loads(body.decode() or "{}")
                await fleet.beat(str(data.get("name") or "worker"), int(data.get("slots") or 1))
                await _send(writer, 200, b"ok")
                return
            if path == "/fleet/v1/progress":
                data = json.loads(body.decode() or "{}")
                await fleet.note_progress(
                    str(data.get("id") or ""),
                    str(data.get("stage") or "frames"),
                    int(data.get("current") or 0),
                    int(data.get("total") or 1),
                )
                await _send(writer, 200, b"ok")
                return
            if path == "/fleet/v1/result":
                job_id = headers.get("x-job-id") or ""
                error = headers.get("x-error") or ""
                path_out = None
                if body and not error:
                    path_out = Path(f"/tmp/vthumb-fleet-{job_id}.jpg")
                    path_out.write_bytes(body)
                ok = await fleet.finish(job_id, path_out, error)
                await _send(writer, 200 if ok else 409, b"ok" if ok else b"gone")
                return
            if path == "/fleet/v1/bundle":
                await _send(writer, 200, app_bundle())
                return
            if path == "/fleet/v1/env":
                await _send(writer, 200, worker_env(headers.get("x-fleet-name") or "node"))
                return
            await _send(writer, 404, b"no")
        except Exception:
            try:
                await _send(writer, 400, b"bad")
            except Exception:
                writer.close()

    return await asyncio.start_server(handle, host, port)
