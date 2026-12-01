import asyncio
import json
import time
from pathlib import Path


class AccessControl:
    def __init__(self, path: Path, admin_ids: frozenset[int], open_access: bool = False) -> None:
        if not admin_ids:
            raise RuntimeError("At least one ADMIN_IDS entry is required.")
        self.path = path
        self.admin_ids = admin_ids
        self.open_access = open_access
        self.user_ids, self.timed = self._load()
        self.lock = asyncio.Lock()

    def _load(self) -> tuple[set[int], dict[int, int]]:
        if not self.path.exists():
            return set(), {}
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            users = payload.get("users", [])
            user_ids = {int(user_id) for user_id in users if int(user_id) > 0}
            timed: dict[int, int] = {}
            raw_timed = payload.get("timed")
            if isinstance(raw_timed, dict):
                for key, value in raw_timed.items():
                    try:
                        uid = int(key)
                        expires = int(value)
                    except (TypeError, ValueError):
                        continue
                    if uid > 0 and expires > 0:
                        timed[uid] = expires
            return user_ids, timed
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            raise RuntimeError(f"Cannot read access list: {self.path}") from exc

    def is_admin(self, user_id: int | None) -> bool:
        return user_id is not None and user_id in self.admin_ids

    def is_allowed(self, user_id: int | None) -> bool:
        if user_id is None:
            return False
        if self.open_access:
            return True
        return self.is_admin(user_id) or user_id in self.user_ids

    def timed_expires(self, user_id: int | None) -> int | None:
        if user_id is None:
            return None
        expires = int(self.timed.get(user_id) or 0)
        if expires > int(time.time()):
            return expires
        return None

    def has_grant(self, user_id: int | None) -> bool:
        """Admin, permanent allow list, or an unexpired Stars grant. Open access does not count."""
        if user_id is None:
            return False
        return self.is_admin(user_id) or user_id in self.user_ids or self.timed_expires(user_id) is not None

    def users(self) -> list[int]:
        return sorted(self.user_ids)

    async def add(self, user_id: int) -> bool:
        async with self.lock:
            if user_id in self.user_ids or user_id in self.admin_ids:
                return False
            self.user_ids.add(user_id)
            self._save()
            return True

    async def remove(self, user_id: int) -> bool:
        async with self.lock:
            changed = user_id in self.user_ids or user_id in self.timed
            if user_id not in self.user_ids and user_id not in self.timed:
                return False
            self.user_ids.discard(user_id)
            self.timed.pop(user_id, None)
            if changed:
                self._save()
            return True

    async def grant_days(self, user_id: int, days: int) -> int:
        """Extend a Stars authorization. Returns the new expiry unix time."""
        async with self.lock:
            now = int(time.time())
            base = max(now, int(self.timed.get(user_id) or 0))
            expires = base + int(days) * 86400
            self.timed[user_id] = expires
            self._save()
            return expires

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(
            json.dumps(
                {"users": sorted(self.user_ids), "timed": {str(uid): exp for uid, exp in sorted(self.timed.items())}},
                ensure_ascii=False,
                indent=2,
            ) + "\n",
            encoding="utf-8",
        )
        temporary.replace(self.path)


class GroupAccess:
    """Groups where granted users may request thumbnails."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.chat_ids = self._load()
        self.lock = asyncio.Lock()

    def _load(self) -> set[int]:
        if not self.path.exists():
            return set()
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            chats = payload.get("chats", [])
            return {int(chat_id) for chat_id in chats}
        except (OSError, ValueError, TypeError, AttributeError) as exc:
            raise RuntimeError(f"Cannot read group list: {self.path}") from exc

    def is_authorized(self, chat_id: int | None) -> bool:
        return chat_id is not None and int(chat_id) in self.chat_ids

    def chats(self) -> list[int]:
        return sorted(self.chat_ids)

    async def add(self, chat_id: int) -> bool:
        async with self.lock:
            if chat_id in self.chat_ids:
                return False
            self.chat_ids.add(int(chat_id))
            self._save()
            return True

    async def remove(self, chat_id: int) -> bool:
        async with self.lock:
            if chat_id not in self.chat_ids:
                return False
            self.chat_ids.remove(int(chat_id))
            self._save()
            return True

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(
            json.dumps({"chats": sorted(self.chat_ids)}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary.replace(self.path)
