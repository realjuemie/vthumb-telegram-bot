"""Admin announcements: draft, native formatting, then publish."""
from __future__ import annotations

import copy
import json
from pathlib import Path


def private_sender_id(is_private: bool, sender_id: int | None) -> int | None:
    """Only private chats belong in the announcement list."""
    if not is_private or sender_id is None:
        return None
    try:
        value = int(sender_id)
    except (TypeError, ValueError):
        return None
    return value if value > 0 else None


def utf16_len(text: str) -> int:
    """Telegram entity offsets count UTF-16 code units, not Python characters."""
    return len(text.encode("utf-16-le")) // 2


def announce_body(raw: str | None) -> str:
    text = raw or ""
    parts = text.split(None, 1)
    if len(parts) < 2:
        return ""
    return parts[1].strip()


def slice_entities(raw: str, entities, start: int, end: int) -> list:
    """Keep entities that overlap raw[start:end], shifted to the start of that slice."""
    if not entities or start >= end:
        return []
    base = utf16_len(raw[:start])
    limit = utf16_len(raw[:end])
    kept = []
    for entity in entities:
        offset = int(getattr(entity, "offset", 0) or 0)
        length = int(getattr(entity, "length", 0) or 0)
        ent_end = offset + length
        if ent_end <= base or offset >= limit or length <= 0:
            continue
        new_off = max(offset, base) - base
        new_end = min(ent_end, limit) - base
        if new_end <= new_off:
            continue
        copied = copy.copy(entity)
        copied.offset = new_off
        copied.length = new_end - new_off
        kept.append(copied)
    return kept


def announce_from_message(message) -> tuple[str, list]:
    """Announcement text plus the admin's own Telegram formatting.

    Bold, italic, quote, link and the other buttons in the Telegram editor
    arrive as entities, not as markdown characters. Dropping them is why a
    quote bar disappears on republish.
    """
    raw = getattr(message, "raw_text", None) or getattr(message, "message", None) or ""
    entities = list(getattr(message, "entities", None) or [])
    stripped = raw.lstrip()
    parts = stripped.split(None, 1)
    command = parts[0].split("@", 1)[0].lower() if parts else ""
    if command.startswith("/") and command in {"/announce"}:
        if len(parts) < 2:
            return "", []
        token_at = raw.find(parts[0])
        after = token_at + len(parts[0])
        while after < len(raw) and raw[after].isspace():
            after += 1
        end = len(raw.rstrip())
        if after >= end:
            return "", []
        return raw[after:end], slice_entities(raw, entities, after, end)
    body = raw.strip()
    if not body:
        return "", []
    start = len(raw) - len(raw.lstrip())
    end = start + len(body)
    return body, slice_entities(raw, entities, start, end)


def collect_recipients(*groups) -> list[int]:
    found: set[int] = set()
    for group in groups:
        for item in group or []:
            try:
                user_id = int(item)
            except (TypeError, ValueError):
                continue
            if user_id > 0:
                found.add(user_id)
    return sorted(found)


class Audience:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.user_ids = self._load()

    def _load(self) -> set[int]:
        if not self.path.exists():
            return set()
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError):
            return set()
        users = payload.get("users") if isinstance(payload, dict) else None
        if not isinstance(users, list):
            return set()
        return {int(item) for item in users if str(item).isdigit() and int(item) > 0}

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(
            json.dumps({"users": sorted(self.user_ids)}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        temporary.replace(self.path)

    def note(self, user_id: int | None) -> None:
        if user_id is None or user_id <= 0 or user_id in self.user_ids:
            return
        self.user_ids.add(int(user_id))
        self._save()

    def add_many(self, user_ids) -> None:
        before = len(self.user_ids)
        for user_id in user_ids:
            try:
                value = int(user_id)
            except (TypeError, ValueError):
                continue
            if value > 0:
                self.user_ids.add(value)
        if len(self.user_ids) != before:
            self._save()

    def discard(self, user_id: int) -> None:
        if int(user_id) not in self.user_ids:
            return
        self.user_ids.discard(int(user_id))
        self._save()

    def replace(self, user_ids) -> None:
        found: set[int] = set()
        for user_id in user_ids or []:
            try:
                value = int(user_id)
            except (TypeError, ValueError):
                continue
            if value > 0:
                found.add(value)
        if found == self.user_ids:
            return
        self.user_ids = found
        self._save()

    def ids(self) -> list[int]:
        return sorted(self.user_ids)
