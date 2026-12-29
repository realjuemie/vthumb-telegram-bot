"""Secondary renderer. It does not listen for Telegram updates.

It asks the main server for a job, reads that video with its own login,
and posts the finished picture back. If this process dies, the main
server keeps the bot working.
"""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

from telethon import TelegramClient
from telethon.sessions import SQLiteSession

from .bot import ConnectionTcpKeepalive, _install_fast_upload, _limit_borrowed_dc_connect, _png_to_jpeg, extract_video
from .mtproto_range import MTProtoRangeServer
from .settings import Settings
from .vthumb import THEME_BY_NAME, SourceInfo, create_contact_sheet


def _get(url: str, token: str) -> bytes:
    req = urllib.request.Request(url, method="GET")
    req.add_header("X-Fleet-Token", token)
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read()


def _apply_update(root: Path, blob: bytes, rev: str) -> None:
    requirements = root / "requirements.txt"
    before = requirements.read_bytes() if requirements.is_file() else b""
    with tarfile.open(fileobj=__import__("io").BytesIO(blob), mode="r:gz") as archive:
        for member in archive.getmembers():
            name = member.name
            if member.isdir() or not name or name.startswith("/") or ".." in Path(name).parts:
                continue
            if not (name.startswith("app/") or name in {"requirements.txt", "vthumb-node"}):
                continue
            archive.extract(member, root)
    after = requirements.read_bytes() if requirements.is_file() else b""
    pip = root / ".venv" / "bin" / "pip"
    if after != before and pip.is_file():
        subprocess.check_call([str(pip), "install", "-q", "-r", str(requirements)])
    script = root / "vthumb-node"
    if script.is_file():
        prefix = os.environ.get("PREFIX", "").strip()
        if prefix:
            dest = Path(prefix) / "bin" / "vthumb-node"
        elif os.geteuid() != 0:
            dest = Path.home() / ".local" / "bin" / "vthumb-node"
        else:
            dest = Path("/usr/local/bin/vthumb-node")
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(script, dest)
            dest.chmod(0o755)
        except OSError:
            pass
    (root / ".rev").write_text(rev + "\n")
    os.execv(sys.executable, [sys.executable, "-m", "app.worker"])


def _post(url: str, token: str, body: bytes, headers: dict[str, str] | None = None) -> bytes:
    req = urllib.request.Request(url, data=body, method="POST")
    req.add_header("X-Fleet-Token", token)
    req.add_header("Content-Length", str(len(body)))
    for key, value in (headers or {}).items():
        req.add_header(key, value)
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read()


async def _render(client: TelegramClient, media: MTProtoRangeServer, settings: Settings, job: dict, post) -> Path:
    message = await client.get_messages(int(job["chat_id"]), ids=int(job["message_id"]))
    video = extract_video(message)
    if not video:
        raise RuntimeError("no video")
    file_size = int(video.get("file_size") or job.get("file_size") or 0)
    filename = Path(str(video.get("file_name") or job.get("filename") or "telegram-video.mp4")).name
    tmp = Path(tempfile.mkdtemp(prefix="vthumb_worker_"))
    key = None
    try:
        key, file_url = media.register(
            video["media"],
            file_size,
            filename,
            settings.source_fetch_budget(file_size),
            hard_budget=settings.source_fetch_hard_budget(file_size),
            budget_growth=settings.source_fetch_growth_mb * 1024 * 1024,
        )
        output = tmp / f"{filename}.png"
        source = SourceInfo(url=file_url, filename=filename, size=file_size)

        def progress(stage: str, current: int, total: int) -> None:
            post(
                "/fleet/v1/progress",
                json.dumps({"id": job["id"], "stage": stage, "current": int(current), "total": int(total)}).encode(),
            )

        await asyncio.to_thread(
            create_contact_sheet,
            source,
            output,
            count=int(job["count"]),
            cols=int(job["cols"]),
            width=int(job["width"]),
            timeout=int(job["timeout"]),
            theme=THEME_BY_NAME[str(job["theme"])],
            progress_callback=progress,
            lang=str(job.get("lang") or "zh"),
            watermark=str(job.get("watermark") or ""),
        )
        send = output
        if str(job.get("delivery") or "") != "file":
            jpeg = output.with_suffix(".jpg")
            await asyncio.to_thread(_png_to_jpeg, output, jpeg)
            if jpeg.is_file() and jpeg.stat().st_size > 0:
                send = jpeg
        return send
    finally:
        if key:
            media.unregister(key)


def device_name() -> str:
    """Name recorded at install, or this machine's hostname / phone model."""
    saved = os.environ.get("FLEET_DEVICE", "").strip()
    if saved:
        return _clean_device(saved)
    if os.environ.get("TERMUX_VERSION", "").strip():
        try:
            model = subprocess.check_output(
                ["getprop", "ro.product.model"],
                text=True,
                timeout=3,
                stderr=subprocess.DEVNULL,
            ).strip()
            if model:
                return _clean_device(model)
        except (OSError, subprocess.SubprocessError):
            pass
    return _clean_device(os.uname().nodename)


def _clean_device(value: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in "._- " else " " for ch in value)
    return " ".join(cleaned.split())[:40]


async def main() -> None:
    settings = Settings.from_env()
    token = os.environ["FLEET_TOKEN"].strip()
    base = os.environ.get("FLEET_URL", "http://127.0.0.1:8792").rstrip("/")
    name = os.environ.get("FLEET_NAME", "副服务器")
    slots = int(os.environ.get("FLEET_SLOTS", "1"))
    device = device_name()
    session_path = Path(settings.access_file).with_name("fleet-worker")
    session = SQLiteSession(str(session_path))
    if not session.auth_key and os.getenv("USE_IPV6", "").strip().lower() in {"1", "true", "yes"}:
        session.set_dc(5, "2001:b28:f23f:f005::a", 443)
    client = TelegramClient(
        session,
        settings.api_id,
        settings.api_hash,
        receive_updates=False,
        connection=ConnectionTcpKeepalive,
        use_ipv6=os.getenv("USE_IPV6", "").strip().lower() in {"1", "true", "yes"},
        auto_reconnect=True,
        flood_sleep_threshold=0,
    )
    await client.start(bot_token=settings.bot_token)
    _limit_borrowed_dc_connect(client)
    _install_fast_upload(client)
    media = MTProtoRangeServer(client, cache_bytes=settings.range_cache_mb * 1024 * 1024)
    await media.start()
    print("worker polling", name, flush=True)

    def post(path: str, body: bytes, headers: dict[str, str] | None = None) -> bytes:
        return _post(base + path, token, body, headers)

    async def beats() -> None:
        while True:
            try:
                await asyncio.to_thread(
                    post,
                    "/fleet/v1/beat",
                    json.dumps({"name": name, "slots": slots, "device": device}).encode(),
                )
            except Exception:
                pass
            await asyncio.sleep(5)

    asyncio.create_task(beats())

    inflight = 0

    async def run_job(job: dict) -> None:
        nonlocal inflight
        parent = None
        try:
            path = await _render(client, media, settings, job, lambda p, b: post(p, b))
            data = path.read_bytes()
            parent = path.parent
            await asyncio.to_thread(
                post,
                "/fleet/v1/result",
                data,
                {"X-Job-Id": str(job["id"])},
            )
        except Exception as exc:
            await asyncio.to_thread(
                post,
                "/fleet/v1/result",
                b"",
                {"X-Job-Id": str(job["id"]), "X-Error": type(exc).__name__},
            )
        finally:
            if parent is not None:
                shutil.rmtree(parent, ignore_errors=True)
            inflight -= 1

    while True:
        try:
            if inflight >= slots:
                await asyncio.sleep(0.4)
                continue
            raw = await asyncio.to_thread(
                post,
                "/fleet/v1/poll",
                json.dumps({"name": name, "slots": slots, "device": device}).encode(),
            )
            payload = json.loads(raw.decode() or "{}")
            job = payload.get("job")
            rev = str(payload.get("rev") or "")
            if not job and inflight == 0 and rev:
                root = Path(__file__).resolve().parents[1]
                stamp = root / ".rev"
                have = stamp.read_text().strip() if stamp.is_file() else ""
                if not have:
                    stamp.write_text(rev + "\n")
                elif have != rev:
                    try:
                        _apply_update(root, _get(base + "/fleet/v1/bundle", token), rev)
                    except Exception as exc:
                        print("update failed", type(exc).__name__, flush=True)
            if not job:
                await asyncio.sleep(1)
                continue
            inflight += 1
            asyncio.create_task(run_job(job))
        except Exception:
            await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(main())
