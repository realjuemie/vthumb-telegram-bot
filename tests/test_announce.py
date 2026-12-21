import tempfile
import unittest
from pathlib import Path

from app.announce import Audience, announce_body, collect_recipients, private_sender_id


class AnnounceTests(unittest.TestCase):
    def test_body_keeps_markdown_and_newlines(self) -> None:
        raw = "/announce **标题**\n第二行 [链接](https://example.com)"
        self.assertEqual(announce_body(raw), "**标题**\n第二行 [链接](https://example.com)")
        self.assertEqual(announce_body("/announce"), "")

    def test_native_quote_survives_the_command_prefix(self) -> None:
        from telethon.tl.types import MessageEntityBlockquote

        raw = "/announce 开头\n稍后会补偿🎁\n结尾"
        quote = "稍后会补偿🎁"
        quote_at = raw.index(quote)
        entity = MessageEntityBlockquote(
            offset=len(raw[:quote_at].encode("utf-16-le")) // 2,
            length=len(quote.encode("utf-16-le")) // 2,
        )
        message = type("M", (), {"raw_text": raw, "message": raw, "entities": [entity]})()
        from app.announce import announce_from_message

        body, entities = announce_from_message(message)
        self.assertTrue(body.startswith("开头"))
        self.assertNotIn("/announce", body)
        self.assertEqual(len(entities), 1)
        self.assertEqual(entities[0].length, entity.length)
        self.assertEqual(
            body.encode("utf-16-le")[entities[0].offset * 2:(entities[0].offset + entities[0].length) * 2].decode("utf-16-le"),
            quote,
        )

    def test_audience_remembers_users(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "audience.json"
            audience = Audience(path)
            audience.note(7)
            audience.note(7)
            audience.add_many([8, "bad", 0])
            reloaded = Audience(path)
            self.assertEqual(reloaded.ids(), [7, 8])
            audience.replace([9, "bad", 0])
            self.assertEqual(Audience(path).ids(), [9])
            audience.discard(9)
            self.assertEqual(Audience(path).ids(), [])

    def test_group_senders_are_not_recorded(self) -> None:
        self.assertIsNone(private_sender_id(False, 7))
        self.assertEqual(private_sender_id(True, 7), 7)
        self.assertIsNone(private_sender_id(True, 0))

    def test_recipients_skip_publisher(self) -> None:
        self.assertEqual(collect_recipients([1, 2, 2], [3]), [1, 2, 3])


if __name__ == "__main__":
    unittest.main()
