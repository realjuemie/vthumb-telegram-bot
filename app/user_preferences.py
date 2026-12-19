import asyncio
import json
import os
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .i18n import DEFAULT_LANG, LANGS, normalize_lang


@dataclass(frozen=True)
class ThumbnailPreset:
    count: int
    cols: int
    rows: int

    @property
    def label(self) -> str:
        return f"{self.count}帧 {self.cols}x{self.rows}"


PRESETS = (
    ThumbnailPreset(16, 4, 4),
    ThumbnailPreset(20, 5, 4),
    ThumbnailPreset(25, 5, 5),
    ThumbnailPreset(30, 5, 6),
)
PRESETS_BY_KEY = {(preset.count, preset.cols): preset for preset in PRESETS}
DEFAULT_PRESET = PRESETS[0]
DELIVERY_MEDIA = "media"
DELIVERY_FILE = "file"
DELIVERY_MODES = {DELIVERY_MEDIA, DELIVERY_FILE}
DEFAULT_DELIVERY = DELIVERY_MEDIA
PACK_MERGED = "merged"
PACK_SEPARATE = "separate"
PACK_MODES = {PACK_MERGED, PACK_SEPARATE}
DEFAULT_PACK = PACK_MERGED
THEME_POTPLAYER = "potplayer"
THEME_BLACK_BG = "black_bg"
THEME_WHITE_BG = "white_bg"
THEME_PURE_IMAGE = "pure_image"
THEME_MINIMAL_BLACK = "minimal_black"
THEME_MINIMAL_WHITE = "minimal_white"
THEMES = (
    THEME_POTPLAYER,
    THEME_BLACK_BG,
    THEME_WHITE_BG,
    THEME_PURE_IMAGE,
    THEME_MINIMAL_BLACK,
    THEME_MINIMAL_WHITE,
)
THEME_LABELS = {
    THEME_POTPLAYER: "PotPlayer 风格",
    THEME_BLACK_BG: "黑底白字",
    THEME_WHITE_BG: "白底黑字",
    THEME_PURE_IMAGE: "纯图无信息",
    THEME_MINIMAL_BLACK: "极简模式：黑",
    THEME_MINIMAL_WHITE: "极简模式：白",
}
DEFAULT_THEME = THEME_POTPLAYER


class UserPreferences:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.values, self.delivery_modes, self.theme_modes, self.languages, self.watermark_off, self.pack_modes = self._load()
        self.lock = asyncio.Lock()

    def _load(self) -> tuple[dict[int, ThumbnailPreset], dict[int, str], dict[int, str], dict[int, str], set[int], dict[int, str]]:
        if not self.path.exists():
            return {}, {}, {}, {}, set(), {}
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            values: dict[int, ThumbnailPreset] = {}
            delivery_modes: dict[int, str] = {}
            theme_modes: dict[int, str] = {}
            languages: dict[int, str] = {}
            watermark_off: set[int] = set()
            pack_modes: dict[int, str] = {}
            for user_id, item in payload.get("preferences", {}).items():
                uid = int(user_id)
                preset = PRESETS_BY_KEY.get((int(item["count"]), int(item["cols"])))
                if preset:
                    values[uid] = preset
                delivery = item.get("delivery", DEFAULT_DELIVERY)
                if delivery in DELIVERY_MODES:
                    delivery_modes[uid] = delivery
                theme = item.get("theme", DEFAULT_THEME)
                if theme in THEMES:
                    theme_modes[uid] = theme
                raw_lang = item.get("lang")
                if isinstance(raw_lang, str) and raw_lang.strip():
                    code = raw_lang.strip().lower().replace("_", "-")
                    if code in LANGS or code.startswith("en") or code.startswith("zh"):
                        languages[uid] = normalize_lang(code)
                if item.get("watermark_off") is True:
                    watermark_off.add(uid)
                pack = item.get("pack", DEFAULT_PACK)
                if pack in PACK_MODES:
                    pack_modes[uid] = pack
            return values, delivery_modes, theme_modes, languages, watermark_off, pack_modes
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            raise RuntimeError(f"Cannot read user preferences: {self.path}") from exc

    def get(self, user_id: int | None) -> ThumbnailPreset:
        if user_id is None:
            return DEFAULT_PRESET
        return self.values.get(user_id, DEFAULT_PRESET)

    def get_delivery(self, user_id: int | None) -> str:
        if user_id is None:
            return DEFAULT_DELIVERY
        return self.delivery_modes.get(user_id, DEFAULT_DELIVERY)

    def get_theme(self, user_id: int | None) -> str:
        if user_id is None:
            return DEFAULT_THEME
        return self.theme_modes.get(user_id, DEFAULT_THEME)

    def get_lang(self, user_id: int | None) -> str:
        if user_id is None:
            return DEFAULT_LANG
        return self.languages.get(user_id, DEFAULT_LANG)

    def has_chosen_lang(self, user_id: int | None) -> bool:
        """Existing records count as Chinese already chosen. A blank user has not."""
        if user_id is None:
            return False
        if user_id in self.languages:
            return True
        return user_id in self.values or user_id in self.delivery_modes or user_id in self.theme_modes or user_id in self.watermark_off or user_id in self.pack_modes

    def known_user_ids(self) -> set[int]:
        return set(self.values) | set(self.delivery_modes) | set(self.theme_modes) | set(self.languages) | set(self.watermark_off) | set(self.pack_modes)

    async def set(self, user_id: int, count: int, cols: int) -> ThumbnailPreset:
        preset = PRESETS_BY_KEY.get((count, cols))
        if not preset:
            raise ValueError("Unsupported thumbnail preset.")
        async with self.lock:
            self.values[user_id] = preset
            self._save()
        return preset

    async def set_delivery(self, user_id: int, delivery: str) -> str:
        if delivery not in DELIVERY_MODES:
            raise ValueError("Unsupported delivery mode.")
        async with self.lock:
            self.delivery_modes[user_id] = delivery
            self._save()
        return delivery

    def get_pack(self, user_id: int | None) -> str:
        if user_id is None:
            return DEFAULT_PACK
        return self.pack_modes.get(user_id, DEFAULT_PACK)

    async def set_pack(self, user_id: int, pack: str) -> str:
        if pack not in PACK_MODES:
            raise ValueError("Unsupported pack mode.")
        async with self.lock:
            self.pack_modes[user_id] = pack
            self._save()
        return pack

    async def set_theme(self, user_id: int, theme: str) -> str:
        if theme not in THEMES:
            raise ValueError("Unsupported theme.")
        async with self.lock:
            self.theme_modes[user_id] = theme
            self._save()
        return theme

    async def set_lang(self, user_id: int, lang: str) -> str:
        chosen = normalize_lang(lang)
        if chosen not in LANGS:
            raise ValueError("Unsupported language.")
        async with self.lock:
            self.languages[user_id] = chosen
            self._save()
        return chosen

    def watermark_hidden(self, user_id: int | None) -> bool:
        return user_id is not None and user_id in self.watermark_off

    async def set_watermark_hidden(self, user_id: int, hidden: bool) -> bool:
        async with self.lock:
            if hidden:
                self.watermark_off.add(user_id)
            else:
                self.watermark_off.discard(user_id)
            self._save()
        return hidden

    async def adopt_existing(self, user_ids) -> int:
        """Mark people who already used the bot as Chinese, so they are not prompted."""
        added = 0
        async with self.lock:
            for user_id in user_ids:
                try:
                    uid = int(user_id)
                except (TypeError, ValueError):
                    continue
                if uid <= 0 or self.has_chosen_lang(uid):
                    continue
                self.languages[uid] = DEFAULT_LANG
                added += 1
            if added:
                self._save()
        return added

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        user_ids = sorted(set(self.values) | set(self.delivery_modes) | set(self.theme_modes) | set(self.languages) | set(self.watermark_off) | set(self.pack_modes))
        payload = {"preferences": {}}
        for user_id in user_ids:
            preset = self.get(user_id)
            payload["preferences"][str(user_id)] = {
                "count": preset.count,
                "cols": preset.cols,
                "delivery": self.get_delivery(user_id),
                "theme": self.get_theme(user_id),
                "lang": self.get_lang(user_id),
                "watermark_off": user_id in self.watermark_off,
                "pack": self.get_pack(user_id),
            }
        # Atomically write via a tempfile *owned by the current user*.
        # `self.path.with_suffix('.tmp')` would not work when the bind-
        # mounted data dir was created by the container bootstrap (root)
        #         and the bot process runs as non-root -- the stale .tmp file
        #         would be owned by root and `write_text` / `replace()` would
        #         raise PermissionError, silently breaking every preference change.
        tmp_fd, tmp_path = tempfile.mkstemp(
            dir=self.path.parent,
            prefix=".preferences.",
            suffix=".tmp",
        )
        try:
            with os.fdopen(tmp_fd, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
                f.write("\n")
            os.replace(tmp_path, self.path)
        except BaseException:
            try:
                os.unlink(tmp_path)
            except OSError:
                pass
            raise
