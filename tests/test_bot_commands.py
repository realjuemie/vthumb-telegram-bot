import asyncio
import unittest

from app.bot import (
    BOT_COMMANDS,
    USER_COMMANDS,
    ADMIN_COMMANDS,
    JobQueue,
    account_info_text,
    command_name,
    command_mention,
    mentions_bot,
    command_user_id,
    menu_action,
    menu_rows,
    private_menu_action,
    delivery_from_callback,
    format_forward_notice,
    format_progress,
    format_queue_status,
    format_user_label,
    setting_from_callback,
    short_filename,
    _merge_classify,
    pack_offer_prompt,
    _quote_ids,
)


class BotCommandTests(unittest.TestCase):
    def test_info_shows_guest_remaining_and_grant(self) -> None:
        sender = type("U", (), {"username": "ada", "first_name": "Ada", "last_name": None})()
        guest = account_info_text(
            sender, 7, granted=False, is_admin=False, used=3, limit=10, checkin=2, gift=5, checked_in=True,
        )
        self.assertIn("✅ 游客", guest)
        self.assertIn("每日免费保底：7/10", guest)
        self.assertIn("每日签到：2（今天已签到）", guest)
        self.assertIn("系统赠送：5", guest)
        self.assertIn("赞助次数：0", guest)
        self.assertIn("@ada", guest)
        self.assertNotIn("储存次数", guest)
        admin = account_info_text(sender, 1, granted=True, is_admin=True, used=9, limit=10)
        self.assertIn("✅ 管理员", admin)
        self.assertIn("使用次数：不限", admin)
        self.assertNotIn("每日免费保底：", admin)
        allowed = account_info_text(sender, 2, granted=True, is_admin=False, used=1, limit=10)
        self.assertIn("✅ 授权用户", allowed)
        self.assertIn("使用次数：不限", allowed)
        self.assertEqual(command_name("/status"), "status")
        from app.bot import Button, _button_style, inline_keyboard_payload
        rows = [[
            Button.inline("16x4", data=b"setting:16:4"),
            Button.inline("文件发送", data=b"delivery:file"),
            Button.inline("赞助支付：关", data=b"stargate:toggle"),
        ]]
        payload = inline_keyboard_payload(rows)
        styles = [item.get("style") for item in payload["inline_keyboard"][0]]
        self.assertEqual(styles, [None, None, None])
        self.assertEqual(_button_style(b"theme:potplayer", "PotPlayer"), None)

    def test_extracts_addressed_command(self) -> None:
        self.assertEqual(command_name("/help@killfatsbot extra"), "help")
        self.assertEqual(command_mention("/help@killfatsbot extra"), "killfatsbot")
        self.assertIsNone(command_mention("/help extra"))

    def test_mentions_bot_matches_at_username_not_a_prefix(self) -> None:
        hit = type("M", (), {"raw_text": "生成一下 @vthumbot", "mentioned": False, "entities": None})()
        miss = type("M", (), {"raw_text": "@otherbot 看这个", "mentioned": False, "entities": None})()
        prefix = type("M", (), {"raw_text": "@vthumbot_fan", "mentioned": False, "entities": None})()
        self.assertTrue(mentions_bot(hit, "Vthumbot"))
        self.assertFalse(mentions_bot(miss, "vthumbot"))
        self.assertFalse(mentions_bot(prefix, "vthumbot"))
        flagged = type("M", (), {"raw_text": "hi", "mentioned": True, "entities": None})()
        self.assertTrue(mentions_bot(flagged, "vthumbot"))

    def test_menu_commands_are_unique_and_lowercase(self) -> None:
        names = [name for name, _ in BOT_COMMANDS]
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(all(name.isascii() and name.islower() for name in names))
        self.assertNotIn("forward", names)
        user_names = [name for name, _ in USER_COMMANDS]
        admin_names = {name for name, _ in ADMIN_COMMANDS}
        self.assertTrue(admin_names.isdisjoint(user_names))
        self.assertIn("ad", user_names)
        self.assertIn("add", admin_names)
        hidden = [label for row in menu_rows(False, ads_enabled=False) for label in row]
        shown = [label for row in menu_rows(False, ads_enabled=True) for label in row]
        self.assertNotIn("看广告", hidden)
        self.assertIn("看广告", shown)

    def test_reply_menu_maps_labels_and_hides_admin_rows(self) -> None:
        self.assertEqual(menu_action("  使用说明  "), "/help")
        self.assertEqual(menu_action("Help"), "/help")
        self.assertEqual(menu_action("Settings"), "/setting")
        self.assertEqual(menu_action("Cancel merge"), "/merge cancel")
        self.assertEqual(menu_action("Add credits"), "/bonus")
        self.assertEqual(menu_action("取消合并"), "/merge cancel")
        self.assertEqual(menu_action("发布公告"), "/announce")
        self.assertIsNone(menu_action("/help"))
        self.assertIsNone(menu_action("转发"))
        guest = [label for row in menu_rows(False) for label in row]
        admin = [label for row in menu_rows(True) for label in row]
        self.assertIn("我的信息", guest)
        self.assertNotIn("授权名单", guest)
        self.assertNotIn("发布公告", guest)
        self.assertNotIn("游客开关", guest)
        self.assertNotIn("加次数", guest)
        self.assertIn("授权名单", admin)
        self.assertIn("游客开关", admin)
        self.assertIn("加次数", admin)
        self.assertNotIn("转发", "".join(admin))
        video = type("M", (), {"is_private": True, "media": object(), "document": None, "raw_text": "使用说明"})()
        self.assertIsNone(private_menu_action(video))
        group = type("M", (), {"is_private": False, "is_group": True, "media": None, "document": None, "raw_text": "使用说明"})()
        self.assertIsNone(private_menu_action(group))
        tap = type("M", (), {"is_private": True, "media": None, "document": None, "raw_text": "每日签到"})()
        self.assertEqual(private_menu_action(tap), "/checkin")
        ad = type("M", (), {"is_private": True, "media": None, "document": None, "raw_text": "看广告"})()
        self.assertEqual(private_menu_action(ad), "/ad")
        self.assertNotIn("看广告", guest)

    def test_guest_bonus_targets_skip_granted_users(self) -> None:
        import tempfile
        from pathlib import Path

        from app.access_control import AccessControl
        from app.bot import GuestGate, bonus_amount, bonus_range, bonus_target, plain_bonus_amount, ungranted_user_ids
        from app.task_log import TaskLog

        self.assertEqual(bonus_amount("/bonus 20"), 20)
        self.assertIsNone(bonus_amount("/bonus 0"))
        self.assertIsNone(bonus_amount("/bonus"))
        self.assertEqual(plain_bonus_amount("15"), 15)
        self.assertIsNone(plain_bonus_amount("十五"))
        self.assertEqual(bonus_range("1 5"), (1, 5))
        self.assertEqual(bonus_range("1-5"), (1, 5))
        self.assertIsNone(bonus_range("5 1"))
        self.assertEqual(bonus_target("123456789 20"), (123456789, 20))
        self.assertIsNone(bonus_target("abc 20"))
        with tempfile.TemporaryDirectory() as directory:
            access = AccessControl(Path(directory) / "access.json", frozenset({1}), open_access=True)
            access.user_ids.add(2)
            log = TaskLog(Path(directory) / "task_log.json")
            log.quota["2"] = {"stored": 1}
            log.quota["9"] = {"stored": 0}
            prefs = type("P", (), {"values": {9: object(), 1: object()}, "delivery_modes": {}, "theme_modes": {}})()
            self.assertEqual(ungranted_user_ids(access, log, prefs), [9])
            from app.bot import bonus_user_ids
            self.assertEqual(bonus_user_ids(access, log, prefs), [1, 2, 9])
            gate = GuestGate(Path(directory) / "guest.json")
            self.assertTrue(gate.enabled)
            gate.enabled = False
            gate._save()
            self.assertFalse(GuestGate(Path(directory) / "guest.json").enabled)

    def test_blind_box_opens_once_and_then_expires(self) -> None:
        import tempfile
        from pathlib import Path

        import app.bot as bot
        from app.bot import BlindBoxStore, format_box_until
        from app.i18n import t

        async def check() -> None:
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "blind_boxes.json"
                store = BlindBoxStore(path)
                box_id, expires = await store.create(1, 5, 24, now=1_700_000_000)
                self.assertEqual(expires, 1_700_000_000 + 24 * 3600)
                self.assertIn(":", format_box_until(expires))
                original = bot.random.randint
                bot.random.randint = lambda low, high: 3
                try:
                    opened = await store.claim(box_id, 9, now=1_700_000_100)
                finally:
                    bot.random.randint = original
                self.assertEqual(opened, ("ok", 3))
                self.assertEqual(await store.claim(box_id, 9, now=1_700_000_200), ("again", 3))
                self.assertEqual((await store.claim(box_id, 8, now=expires))[0], "expired")
                self.assertEqual((await store.claim(box_id, 8, now=expires + 5))[0], "expired_again")
                self.assertEqual((await store.claim("missing", 1, now=1))[0], "missing")
                reloaded = BlindBoxStore(path)
                self.assertEqual(await reloaded.claim(box_id, 9, now=1_700_000_300), ("again", 3))
                self.assertEqual(await store.pending_reports(expires - 1), [])
                due = await store.pending_reports(expires)
                self.assertEqual(due[0]["people"], 1)
                self.assertEqual(due[0]["total"], 3)
                await store.mark_reported(box_id)
                self.assertEqual(await store.pending_reports(expires + 5), [])
                self.assertEqual((await store.claim(box_id, 9, now=expires + 5))[0], "expired_again")
                self.assertEqual((await store.claim(box_id, 4, now=expires - 10))[0], "expired")

        asyncio.run(check())
        notice = t("zh", "bonus.box_notice", hours=48, until="2026-12-21 18:00")
        self.assertIn("您收到一个次数盲盒🎁", notice)
        self.assertNotIn("免费", notice)
        self.assertNotIn("allowance", t("en", "bonus.box_notice", hours=48, until="2026-12-21 18:00").lower())
        self.assertIn("48", notice)
        self.assertIn("2026-12-21 18:00", notice)
        self.assertIn("3", t("en", "bonus.box_opened", amount=3))
        self.assertIn("expired", t("en", "bonus.box_expired").lower())

    def test_a_new_supergroup_is_still_a_group(self) -> None:
        from app.bot import _message_is_group

        class Supergroup:
            is_group = None

            async def get_chat(self):
                return type("Chat", (), {"megagroup": True})()

        class Channel:
            is_group = None

            async def get_chat(self):
                return type("Channel", (), {"megagroup": False})()

        class Basic:
            is_group = True

        asyncio.run(self._check_groups(Supergroup, Channel, Basic, _message_is_group))

    async def _check_groups(self, Supergroup, Channel, Basic, _message_is_group) -> None:
        self.assertTrue(await _message_is_group(Supergroup()))
        self.assertTrue(await _message_is_group(Basic()))
        self.assertFalse(await _message_is_group(Channel()))

    def test_extracts_add_user_id(self) -> None:
        self.assertEqual(command_user_id("/add 123456789"), 123456789)

    def test_rejects_invalid_user_id(self) -> None:
        self.assertIsNone(command_user_id("/add not-a-number"))

    def test_frame_progress_contains_count_and_percent(self) -> None:
        text = format_progress("frames", 4, 16)
        self.assertIn("4/16", text)
        self.assertIn("25%", text)
        self.assertIn("▰", text)
        self.assertIn("▱", text)

    def test_progress_node_follows_language(self) -> None:
        from app.bot import node_label

        chinese = format_progress("frames", 1, 4, "zh", node=node_label("local", "zh"))
        english = format_progress("frames", 1, 4, "en", node=node_label("local", "en"))
        self.assertIn("主节点", chinese)
        self.assertIn("正在截取画面", chinese)
        self.assertIn("Main node", english)
        self.assertIn("Extracting frames", english)
        self.assertNotIn("主节点", english)
        self.assertEqual(node_label("worker", "en"), "Worker 1")
        self.assertEqual(node_label("worker", "zh"), "副节点 1")

    def test_upload_progress_reaches_one_hundred_percent(self) -> None:
        self.assertIn("100%", format_progress("upload", 1024, 1024))

    def test_pack_progress_mentions_file_send_and_bytes(self) -> None:
        text = format_progress("pack", 5 * 1024 * 1024, 10 * 1024 * 1024)
        self.assertIn("文件形式", text)
        self.assertIn("5.0MB", text)
        self.assertIn("10.0MB", text)
        self.assertIn("50%", text)

    def test_pack_media_progress_does_not_say_file(self) -> None:
        text = format_progress("pack_media", 1, 2)
        self.assertNotIn("文件形式", text)
        self.assertIn("媒体", text)

    def test_setting_callback_resolves_preset(self) -> None:
        preset = setting_from_callback(b"setting:20:5")
        self.assertIsNotNone(preset)
        self.assertEqual((preset.count, preset.cols, preset.rows), (20, 5, 4))

    def test_setting_callback_rejects_unknown_preset(self) -> None:
        self.assertIsNone(setting_from_callback(b"setting:24:6"))

    def test_delivery_callback_accepts_media_and_file(self) -> None:
        self.assertEqual(delivery_from_callback(b"delivery:media"), "media")
        self.assertEqual(delivery_from_callback(b"delivery:file"), "file")

    def test_delivery_callback_rejects_unknown_mode(self) -> None:
        self.assertIsNone(delivery_from_callback(b"delivery:other"))

    def test_queue_status_shows_ahead_count(self) -> None:
        text = format_queue_status(2, "clip.mp4")
        self.assertIn("2", text)
        self.assertIn("clip.mp4", text)
        self.assertIn("队列", text)

    def test_queue_status_ready_when_ahead_zero(self) -> None:
        self.assertEqual(format_queue_status(0, "a.mp4"), "轮到你了，开始处理。")

    def test_short_filename_truncates(self) -> None:
        long_name = "a" * 90 + ".mp4"
        self.assertTrue(short_filename(long_name).endswith("..."))
        self.assertLessEqual(len(short_filename(long_name)), 80)


class _DummyClient:
    def __init__(self) -> None:
        self.sends: list[str] = []
        self._n = 0

    async def send_message(self, chat_id, text, reply_to=None):
        self._n += 1
        self.sends.append(text)
        return type("Msg", (), {"id": self._n})()

    async def edit_message(self, chat_id, message_id, text):
        return None


class JobQueueTests(unittest.IsolatedAsyncioTestCase):
    async def test_fifo_order_and_queue_notice(self) -> None:
        queue = JobQueue(1)
        client = _DummyClient()
        started: list[str] = []

        async def job(name: str) -> None:
            await queue.join(client, 1, 1, name)
            started.append(name)
            await asyncio.sleep(0.05)
            await queue.leave()

        first = asyncio.create_task(job("one.mp4"))
        await asyncio.sleep(0.01)
        second = asyncio.create_task(job("two.mp4"))
        await asyncio.gather(first, second)
        self.assertEqual(started, ["one.mp4", "two.mp4"])
        self.assertFalse(any("two.mp4" in text for text in client.sends))

    def test_forward_command_parses(self) -> None:
        self.assertEqual(command_name("/forward on"), "forward")

    def test_user_label_prefers_username(self) -> None:
        sender = type("U", (), {"username": "alice", "first_name": "A"})()
        self.assertEqual(format_user_label(sender, 1), "@alice")

    def test_user_label_falls_back_to_id(self) -> None:
        self.assertEqual(format_user_label(None, 42), "42")

    def test_forward_notice_id_is_profile_link(self) -> None:
        text = format_forward_notice("@alice", 99, 2, quota={
            "unlimited": False,
            "remaining": 7,
            "limit": 10,
            "checkin": 2,
            "gift": 1,
            "sponsor": 0,
            "checked_in": True,
        })
        self.assertIn("tg://user?id=99", text)
        self.assertIn(">99</a>", text)
        self.assertIn("本次 2 个", text)
        self.assertIn("每日免费保底：7/10", text)
        self.assertIn("系统赠送：1", text)

    def test_merge_classifies_file_sent_video(self) -> None:
        file_info = type("F", (), {"name": "clip.mp4", "mime_type": "video/mp4", "size": 10})()
        document = type("D", (), {"mime_type": "video/mp4", "size": 10})()
        message = type(
            "M",
            (),
            {
                "video": None,
                "video_note": None,
                "animation": None,
                "photo": None,
                "document": document,
                "file": file_info,
            },
        )()
        self.assertEqual(_merge_classify(message), "file_video")

    def test_file_video_pack_prompt_is_file_merge_not_remux(self) -> None:
        text = pack_offer_prompt(True, 80, allow_remux=True)
        self.assertNotIn("无损封装", text)
        self.assertNotIn("可播放", text)
        self.assertIn("文件形式", text)

    def test_file_video_pack_prompt_hides_remux_for_non_admin(self) -> None:
        text = pack_offer_prompt(True, 80, allow_remux=False)
        self.assertNotIn("无损封装", text)
        self.assertIn("文件形式", text)

    def test_inline_video_pack_prompt_unchanged(self) -> None:
        self.assertIn("合并成一条消息", pack_offer_prompt(False, 80))

    def test_group_quote_ids_use_reply_header(self) -> None:
        header = type("H", (), {"reply_to_msg_id": 55, "reply_to_top_id": 9})()
        command = type("C", (), {"reply_to": header})()
        self.assertEqual(_quote_ids(command), (55, 9))
        self.assertEqual(_quote_ids(type("C", (), {"reply_to": None})()), (None, None))


class GroupMentionTests(unittest.TestCase):
    def test_mention_enqueues_video_but_charges_the_sender(self) -> None:
        asyncio.run(self._mention_enqueues_video_but_charges_the_sender())

    async def _mention_enqueues_video_but_charges_the_sender(self) -> None:
        import tempfile
        from pathlib import Path

        from app.access_control import AccessControl, GroupAccess
        from app.bot import _bot_username_cache, _handle_group_mention
        from app.task_log import TaskLog
        from app.user_preferences import UserPreferences
        from tests.test_settings import make_settings

        import app.bot as bot_mod

        calls = []

        def enqueue(message, **kwargs):
            calls.append((message, kwargs))

        class Client:
            async def get_me(self):
                return type("U", (), {"username": "vthumbot"})()

            async def send_message(self, *args, **kwargs):
                raise AssertionError("should enqueue, not reply")

        file_info = type("F", (), {"name": "clip.mp4", "mime_type": "video/mp4", "size": 10})()
        document = type("D", (), {"mime_type": "video/mp4", "size": 10, "id": 42})()
        replied = type("R", (), {
            "id": 77,
            "sender_id": 555,
            "video": True,
            "document": document,
            "file": file_info,
            "chat_id": -100,
        })()

        class Mention:
            is_group = True
            is_private = False
            is_reply = True
            mentioned = True
            sender_id = 9
            sender = type("S", (), {"username": "guest", "first_name": "Guest", "last_name": None})()
            chat_id = -100
            id = 88
            raw_text = "@vthumbot"
            reply_to = None

            async def get_reply_message(self):
                return replied

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            access = AccessControl(root / "access.json", frozenset({1}), open_access=True)
            groups = GroupAccess(root / "groups.json")
            await groups.add(-100)
            log = TaskLog(root / "task_log.json")
            prefs = UserPreferences(root / "preferences.json")
            previous = bot_mod._bot_username_cache
            bot_mod._bot_username_cache = "vthumbot"
            try:
                consumed = await _handle_group_mention(
                    Client(),
                    access,
                    groups,
                    log,
                    Mention(),
                    enqueue,
                    prefs,
                    None,
                    make_settings(),
                )
            finally:
                bot_mod._bot_username_cache = previous
        self.assertTrue(consumed)
        self.assertEqual(len(calls), 1)
        queued, kwargs = calls[0]
        self.assertIs(queued, replied)
        self.assertEqual(kwargs["preference_user_id"], 9)
        self.assertEqual(kwargs["mention_user_id"], 9)
        self.assertNotEqual(kwargs["preference_user_id"], replied.sender_id)


if __name__ == "__main__":
    unittest.main()
