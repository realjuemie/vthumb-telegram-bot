"""Pull workers that render a sheet and hand the file back.

The main process is the only update listener. A worker dials in, so a new
machine joins without a restart. If it stops calling, its job returns to the
main server and the bot keeps running.
"""
from __future__ import annotations

import asyncio
import hashlib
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
        self._assigned: dict[str, set[str]] = {}

    def allowed(self, header: str | None) -> bool:
        if not self.token or not header:
            return False
        return hmac.compare_digest(self.token, header.strip())

    async def beat(self, name: str, slots: int, device: str = "") -> None:
        now = time.monotonic()
        label = " ".join(str(device or "").split())[:40]
        async with self._lock:
            row = self._workers.setdefault(name, {"slots": 1, "busy": 0, "seen": now})
            row["slots"] = max(1, int(slots))
            row["seen"] = now
            if label:
                row["device"] = label

    async def try_reserve(self) -> str | None:
        now = time.monotonic()
        async with self._lock:
            for name, row in self._workers.items():
                if now - float(row["seen"]) > STALE_SEC:
                    continue
                if int(row["busy"]) >= int(row["slots"]):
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

    async def handoff(self, name: str, spec: dict, progress=None, timeout: float = 900.0):
        job_id = secrets.token_hex(8)
        loop = asyncio.get_running_loop()
        future: asyncio.Future = loop.create_future()
        payload = dict(spec)
        payload["id"] = job_id
        async with self._lock:
            self._jobs[job_id] = future
            self._progress[job_id] = progress
            held = self._assigned.get(name)
            if not isinstance(held, set):
                held = set()
                self._assigned[name] = held
            held.add(job_id)
            row = self._workers.setdefault(name, {"slots": 1, "busy": 1, "seen": time.monotonic()})
            queue = row.get("queue")
            if not isinstance(queue, list):
                queue = []
                row["queue"] = queue
            queue.append(payload)
            row["seen"] = time.monotonic()
        try:
            result = await asyncio.wait_for(future, timeout)
        except (asyncio.TimeoutError, asyncio.CancelledError):
            result = None
        finally:
            async with self._lock:
                self._jobs.pop(job_id, None)
                self._progress.pop(job_id, None)
                held = self._assigned.get(name)
                if isinstance(held, set):
                    held.discard(job_id)
                    if not held:
                        self._assigned.pop(name, None)
                elif held == job_id:
                    self._assigned.pop(name, None)
                row = self._workers.get(name)
                if row is not None:
                    queued = row.get("queue")
                    if isinstance(queued, list):
                        row["queue"] = [item for item in queued if item.get("id") != job_id]
                    row.pop("spec", None)
        if not isinstance(result, dict):
            return None
        if result.get("error") == "requeue":
            raise asyncio.CancelledError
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
                if isinstance(job_id, set):
                    job_ids = list(job_id)
                elif isinstance(job_id, str):
                    job_ids = [job_id]
                else:
                    job_ids = []
                row["busy"] = 0
                row["queue"] = []
                row.pop("spec", None)
                for held in job_ids:
                    future = self._jobs.get(held)
                    if future is not None and not future.done():
                        failed.append(future)
        for future in failed:
            if not future.done():
                future.set_result({"path": None, "error": "offline"})

    async def take_job(self, name: str, slots: int, device: str = "") -> dict | None:
        await self.beat(name, slots, device)
        async with self._lock:
            row = self._workers.get(name) or {}
            queue = row.get("queue")
            if isinstance(queue, list) and queue:
                return queue.pop(0)
            spec = row.get("spec")
            if isinstance(spec, dict):
                row["spec"] = None
                return spec
        return None

    async def note_progress(self, job_id: str, stage: str, current: int, total: int) -> None:
        async with self._lock:
            progress = self._progress.get(job_id)
            row_name = next(
                (
                    name
                    for name, held in self._assigned.items()
                    if held == job_id or (isinstance(held, set) and job_id in held)
                ),
                None,
            )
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

    async def abort_all(self) -> int:
        """Drop every job a worker is holding so the main queue can start them again."""
        async with self._lock:
            futures = [item for item in self._jobs.values() if not item.done()]
            self._assigned.clear()
            for row in self._workers.values():
                row["busy"] = 0
                row["queue"] = []
                row["spec"] = None
        for future in futures:
            if not future.done():
                future.set_result({"path": None, "error": "requeue"})
        return len(futures)

    def worker_index(self, name: str) -> int:
        try:
            return list(self._workers).index(name) + 1
        except ValueError:
            return 1

    def display_name(self, name: str) -> str:
        return f"副节点 {self.worker_index(name)}"

    async def status_lines(self, local_busy: bool) -> list[str]:
        now = time.monotonic()
        async with self._lock:
            rows = list(self._workers.items())
        lines = ["节点", "", "· 主节点 · " + ("处理中" if local_busy else "空闲")]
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
            device = str(row.get("device") or "").strip()
            title = f"副节点 {index}"
            if device:
                title += f" · {device}"
            lines.append(f"· {title} {state} · 线程 {int(row['slots'])}")
        if not fresh:
            lines.append("· 副服务器 无")
        return lines


def bundle_rev() -> str:
    digest = hashlib.sha256()
    root = Path(__file__).resolve().parent
    for path in sorted(root.glob("*.py")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    for extra in (
        root.parent / "requirements.txt",
        root.parent / "scripts" / "vthumb-node",
        root / "fonts" / "wqy-microhei.ttc",
    ):
        if extra.is_file():
            digest.update(extra.name.encode())
            digest.update(extra.read_bytes())
    return digest.hexdigest()[:16]


def app_bundle() -> bytes:
    buf = io.BytesIO()
    root = Path(__file__).resolve().parent
    with tarfile.open(fileobj=buf, mode="w:gz") as archive:
        for path in sorted(root.glob("*.py")):
            archive.add(path, arcname=f"app/{path.name}")
        req = root.parent / "requirements.txt"
        if req.is_file():
            archive.add(req, arcname="requirements.txt")
        ctl = root.parent / "scripts" / "vthumb-node"
        if ctl.is_file():
            archive.add(ctl, arcname="vthumb-node")
        font = root / "fonts" / "wqy-microhei.ttc"
        if font.is_file():
            archive.add(font, arcname="app/fonts/wqy-microhei.ttc")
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


def node_setup_script(name: str) -> str | None:
    """The long install steps. The pasted command only opens the tunnel, then runs this."""
    host = os.getenv("FLEET_SSH_HOST", "").strip()
    port = os.getenv("FLEET_SSH_PORT", "").strip()
    token = os.getenv("FLEET_TOKEN", "").strip()
    if not host or not port.isdigit() or not token:
        return None
    safe = re.sub(r"[^A-Za-z0-9_-]", "", name)[:32] or "node"
    return f"""set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq ffmpeg python3-venv python3-pip openssh-client ca-certificates curl
mkdir -p /root/.ssh /opt/vthumb/data
test -s /root/.ssh/vthumb_node
cat > /opt/vthumb/node.conf << EOF
ROLE=worker
KEYFILE=/root/.ssh/vthumb_node
SSH_HOST={host}
SSH_PORT={port}
EOF
cat > /etc/systemd/system/vthumb-fleet-tunnel.service << 'UNIT'
[Unit]
Description=Thumbnail worker tunnel
After=network-online.target
[Service]
ExecStart=/usr/bin/ssh -i /root/.ssh/vthumb_node -p {port} -N -L 127.0.0.1:8792:127.0.0.1:8792 -o ExitOnForwardFailure=yes -o ServerAliveInterval=15 -o StrictHostKeyChecking=yes -o UserKnownHostsFile=/root/.ssh/known_hosts_vthumb root@{host}
Restart=always
RestartSec=3
[Install]
WantedBy=multi-user.target
UNIT
curl -fsS -H "X-Fleet-Token: {token}" -H "X-Fleet-Name: {safe}" http://127.0.0.1:8792/fleet/v1/env -o /opt/vthumb/.env
device=$(hostname -s 2>/dev/null || hostname 2>/dev/null || true)
device=$(printf '%s' "$device" | tr -cd 'A-Za-z0-9._ -' | cut -c1-40)
if [ -n "$device" ]; then echo "FLEET_DEVICE=$device" >> /opt/vthumb/.env; fi
curl -fsS -H "X-Fleet-Token: {token}" http://127.0.0.1:8792/fleet/v1/bundle -o /tmp/vthumb-app.tgz
rm -rf /opt/vthumb/app
tar xzf /tmp/vthumb-app.tgz -C /opt/vthumb
rm -f /tmp/vthumb-app.tgz
if ip -6 route show default 2>/dev/null | grep -q .; then
  grep -q '^USE_IPV6=' /opt/vthumb/.env || echo USE_IPV6=1 >> /opt/vthumb/.env
fi
python3 -m venv /opt/vthumb/.venv
/opt/vthumb/.venv/bin/pip install -q -r /opt/vthumb/requirements.txt
pkill -f -- '-i /root/.ssh/vthumb_node' || true
sleep 0.5
systemctl daemon-reload
systemctl enable --now vthumb-fleet-tunnel
ok=0
for _ in 1 2 3 4 5 6 7 8 9 10 11 12; do
  if curl -fsS -o /dev/null -H "X-Fleet-Token: {token}" http://127.0.0.1:8792/fleet/v1/env; then
    ok=1
    break
  fi
  sleep 1
done
test "$ok" = 1
cat > /etc/systemd/system/vthumb-worker.service << 'UNIT'
[Unit]
Description=Thumbnail worker
After=vthumb-fleet-tunnel.service
[Service]
WorkingDirectory=/opt/vthumb
EnvironmentFile=/opt/vthumb/.env
ExecStart=/opt/vthumb/.venv/bin/python -m app.worker
Restart=always
RestartSec=5
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now vthumb-worker
systemctl is-active vthumb-worker
if [ -f /opt/vthumb/vthumb-node ]; then
  cp /opt/vthumb/vthumb-node /usr/local/bin/vthumb-node
  chmod 755 /usr/local/bin/vthumb-node
fi
echo "以后可以直接用："
echo "  vthumb-node start    启动"
echo "  vthumb-node stop     停止"
echo "  vthumb-node status   查看"
echo "  vthumb-node threads 2     同时做 2 条"
echo "  vthumb-node update    拉取主服务器最新代码"
"""


def node_setup_script_user(name: str) -> str | None:
    """Install into the home directory. No root and no apt. For a NAS."""
    host = os.getenv("FLEET_SSH_HOST", "").strip()
    port = os.getenv("FLEET_SSH_PORT", "").strip()
    token = os.getenv("FLEET_TOKEN", "").strip()
    if not host or not port.isdigit() or not token:
        return None
    safe = re.sub(r"[^A-Za-z0-9_-]", "", name)[:32] or "node"
    return f"""set -e
command -v ffmpeg >/dev/null || {{ echo '这台机器没有 ffmpeg'; exit 1; }}
command -v python3 >/dev/null || {{ echo '这台机器没有 python3'; exit 1; }}
mkdir -p "$HOME/vthumb/data" "$HOME/.ssh" "$HOME/.local/bin"
cat > "$HOME/vthumb/node.conf" << EOF
ROLE=worker
KEYFILE=$HOME/.ssh/vthumb_node
SSH_HOST={host}
SSH_PORT={port}
EOF
curl -fsS -H "X-Fleet-Token: {token}" -H "X-Fleet-Name: {safe}" http://127.0.0.1:8792/fleet/v1/env -o "$HOME/vthumb/.env"
echo "ACCESS_FILE=$HOME/vthumb/data/access.json" >> "$HOME/vthumb/.env"
device=$(hostname -s 2>/dev/null || hostname 2>/dev/null || true)
device=$(printf '%s' "$device" | tr -cd 'A-Za-z0-9._ -' | cut -c1-40)
if [ -n "$device" ]; then echo "FLEET_DEVICE=$device" >> "$HOME/vthumb/.env"; fi
curl -fsS -H "X-Fleet-Token: {token}" http://127.0.0.1:8792/fleet/v1/bundle -o "$HOME/vthumb/app.tgz"
rm -rf "$HOME/vthumb/app"
tar xzf "$HOME/vthumb/app.tgz" -C "$HOME/vthumb"
rm -f "$HOME/vthumb/app.tgz"
python3 -m venv "$HOME/vthumb/.venv"
"$HOME/vthumb/.venv/bin/pip" install -q -r "$HOME/vthumb/requirements.txt"
chmod 755 "$HOME/vthumb/vthumb-node"
if [ -f "$HOME/vthumb/vthumb-node" ]; then
  cp "$HOME/vthumb/vthumb-node" "$HOME/.local/bin/vthumb-node"
  chmod 755 "$HOME/.local/bin/vthumb-node"
fi
"$HOME/vthumb/vthumb-node" start
echo "安装结束。NAS 不用 root。进程掉了会自己拉起来。"
echo "命令：$HOME/.local/bin/vthumb-node status"
tail -n 15 "$HOME/vthumb/worker.log"
"""


def node_setup_script_termux(name: str) -> str | None:
    """Install into the Termux home directory. No root and no systemd."""
    host = os.getenv("FLEET_SSH_HOST", "").strip()
    port = os.getenv("FLEET_SSH_PORT", "").strip()
    token = os.getenv("FLEET_TOKEN", "").strip()
    if not host or not port.isdigit() or not token:
        return None
    safe = re.sub(r"[^A-Za-z0-9_-]", "", name)[:32] or "node"
    return f"""set -e
mkdir -p "$HOME/vthumb/data" "$HOME/.ssh"
cat > "$HOME/vthumb/node.conf" << EOF
ROLE=worker
KEYFILE=$HOME/.ssh/vthumb_node
SSH_HOST={host}
SSH_PORT={port}
EOF
curl -fsS -H "X-Fleet-Token: {token}" -H "X-Fleet-Name: {safe}" http://127.0.0.1:8792/fleet/v1/env -o "$HOME/vthumb/.env"
echo "ACCESS_FILE=$HOME/vthumb/data/access.json" >> "$HOME/vthumb/.env"
device=$(hostname -s 2>/dev/null || hostname 2>/dev/null || true)
model=$(getprop ro.product.model 2>/dev/null || true)
if [ -n "$model" ]; then device=$model; fi
device=$(printf '%s' "$device" | tr -cd 'A-Za-z0-9._ -' | cut -c1-40)
if [ -n "$device" ]; then echo "FLEET_DEVICE=$device" >> "$HOME/vthumb/.env"; fi
curl -fsS -H "X-Fleet-Token: {token}" http://127.0.0.1:8792/fleet/v1/bundle -o "$HOME/vthumb/app.tgz"
rm -rf "$HOME/vthumb/app"
tar xzf "$HOME/vthumb/app.tgz" -C "$HOME/vthumb"
rm -f "$HOME/vthumb/app.tgz"
pkg update -y
pkg install -y libplacebo
pkg upgrade -y
pkg install -y python libjpeg-turbo libpng zlib
python -m venv "$HOME/vthumb/.venv"
"$HOME/vthumb/.venv/bin/pip" install -q -r "$HOME/vthumb/requirements.txt"
chmod 755 "$HOME/vthumb/vthumb-node"
if [ -n "${{PREFIX:-}}" ] && [ -d "$PREFIX/bin" ]; then
  cp "$HOME/vthumb/vthumb-node" "$PREFIX/bin/vthumb-node"
  chmod 755 "$PREFIX/bin/vthumb-node"
fi
"$HOME/vthumb/vthumb-node" start
echo "安装结束。进程掉了会自己拉起来。"
echo "不要划掉 Termux。"
echo "以后可以直接用："
echo "  vthumb-node start    启动"
echo "  vthumb-node stop     停止"
echo "  vthumb-node status   查看"
echo "  vthumb-node threads 2     同时做 2 条"
echo "  vthumb-node update    拉取主服务器最新代码"
tail -n 20 "$HOME/vthumb/worker.log"
"""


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
                job = await fleet.take_job(
                    str(data.get("name") or "worker"),
                    int(data.get("slots") or 1),
                    str(data.get("device") or ""),
                )
                await _send(writer, 200, json.dumps({"job": job, "rev": bundle_rev()}).encode())
                return
            if path == "/fleet/v1/beat":
                data = json.loads(body.decode() or "{}")
                await fleet.beat(
                    str(data.get("name") or "worker"),
                    int(data.get("slots") or 1),
                    str(data.get("device") or ""),
                )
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
            if path == "/fleet/v1/version":
                await _send(writer, 200, bundle_rev().encode())
                return
            if path == "/fleet/v1/env":
                await _send(writer, 200, worker_env(headers.get("x-fleet-name") or "node"))
                return
            if path == "/fleet/v1/setup":
                kind = (headers.get("x-fleet-os") or "").lower()
                if kind == "termux":
                    script = node_setup_script_termux(headers.get("x-fleet-name") or "node")
                elif kind == "user":
                    script = node_setup_script_user(headers.get("x-fleet-name") or "node")
                else:
                    script = node_setup_script(headers.get("x-fleet-name") or "node")
                await _send(writer, 200 if script else 404, (script or "no").encode())
                return
            await _send(writer, 404, b"no")
        except Exception:
            try:
                await _send(writer, 400, b"bad")
            except Exception:
                writer.close()

    return await asyncio.start_server(handle, host, port)
