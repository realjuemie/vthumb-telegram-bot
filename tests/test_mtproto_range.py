import asyncio
import unittest

from app.mtproto_range import (
    FetchBudgetExceeded,
    InvalidRange,
    MTProtoRangeServer,
    MediaRegistration,
    parse_byte_range,
)


class FakeTelegramClient:
    def __init__(self) -> None:
        self.calls = 0

    def iter_download(self, _media, *, offset, chunk_size, file_size, **_kwargs):
        self.calls += 1

        async def chunks():
            await asyncio.sleep(0.01)
            yield bytes([offset // chunk_size]) * min(chunk_size, file_size - offset)

        return chunks()


class ByteRangeTests(unittest.TestCase):
    def test_open_ended_range(self) -> None:
        self.assertEqual(parse_byte_range("bytes=512-", 1024), (512, 1023, True))

    def test_suffix_range(self) -> None:
        self.assertEqual(parse_byte_range("bytes=-100", 1024), (924, 1023, True))

    def test_outside_range_is_rejected(self) -> None:
        with self.assertRaises(InvalidRange):
            parse_byte_range("bytes=1024-", 1024)

    def test_open_ended_range_is_capped(self) -> None:
        from app.mtproto_range import cap_open_ended

        start, end, partial = parse_byte_range("bytes=0-", 50_000_000)
        capped_start, capped_end, capped = cap_open_ended("bytes=0-", start, end)
        self.assertTrue(capped)
        self.assertEqual(capped_start, 0)
        self.assertLess(capped_end, end)
        self.assertTrue(partial)

    def test_a_large_front_header_is_not_cut_at_eight_megabytes(self) -> None:
        from app.mtproto_range import HEADER_READ_CAP, OPEN_ENDED_CAP, cap_open_ended

        start, end, _partial = parse_byte_range("bytes=0-", 800_000_000)
        header_end = 18_350_080
        _capped_start, capped_end, capped = cap_open_ended("bytes=0-", start, end, header_end)
        self.assertTrue(capped)
        self.assertEqual(capped_end - start + 1, header_end)
        self.assertGreater(capped_end - start + 1, OPEN_ENDED_CAP)
        self.assertLessEqual(capped_end - start + 1, HEADER_READ_CAP)


class ChunkCacheTests(unittest.IsolatedAsyncioTestCase):
    async def test_native_media_registration(self) -> None:
        media = object()
        server = MTProtoRangeServer(FakeTelegramClient(), chunk_size=8, cache_bytes=16)

        key, url = server.register(media, 24, "test.mp4", budget=8)

        self.assertIs(server.registrations[key].media, media)
        self.assertTrue(url.endswith(key))
        server.unregister(key)

    async def test_chunk_is_reused_from_cache(self) -> None:
        client = FakeTelegramClient()
        server = MTProtoRangeServer(client, chunk_size=8, cache_bytes=16)
        registration = MediaRegistration(object(), 24, "test.mp4", budget=16)

        first = await server._get_chunk("source", registration, 0)
        second = await server._get_chunk("source", registration, 0)

        self.assertEqual(first, second)
        self.assertEqual(client.calls, 1)
        self.assertEqual(registration.fetched, 8)
        self.assertEqual(registration.cache_hits, 1)

    async def test_concurrent_requests_share_one_download(self) -> None:
        client = FakeTelegramClient()
        server = MTProtoRangeServer(client, chunk_size=8, cache_bytes=16)
        registration = MediaRegistration(object(), 24, "test.mp4", budget=8)

        first, second = await asyncio.gather(
            server._get_chunk("source", registration, 0),
            server._get_chunk("source", registration, 0),
        )

        self.assertEqual(first, second)
        self.assertEqual(client.calls, 1)
        self.assertEqual(registration.fetched, 8)
        self.assertEqual(registration.cache_hits, 1)

    async def test_budget_stops_additional_downloads(self) -> None:
        client = FakeTelegramClient()
        server = MTProtoRangeServer(client, chunk_size=8, cache_bytes=16)
        registration = MediaRegistration(object(), 24, "test.mp4", budget=8)

        await server._get_chunk("source", registration, 0)
        with self.assertRaises(FetchBudgetExceeded):
            await server._get_chunk("source", registration, 1)
        self.assertEqual(client.calls, 1)

    async def test_budget_expands_until_hard_limit(self) -> None:
        client = FakeTelegramClient()
        server = MTProtoRangeServer(client, chunk_size=8, cache_bytes=16)
        registration = MediaRegistration(
            object(),
            24,
            "test.mp4",
            budget=8,
            hard_budget=16,
            budget_growth=8,
        )

        await server._get_chunk("source", registration, 0)
        await server._get_chunk("source", registration, 1)

        self.assertEqual(registration.budget, 16)
        with self.assertRaises(FetchBudgetExceeded):
            await server._get_chunk("source", registration, 2)
        self.assertEqual(client.calls, 2)

    async def test_evicted_chunk_is_reused_from_disk(self) -> None:
        client = FakeTelegramClient()
        server = MTProtoRangeServer(client, chunk_size=8, cache_bytes=8)
        key, _ = server.register(object(), 24, "test.mp4", budget=16)
        registration = server.registrations[key]
        cache_dir = registration.cache_dir

        first = await server._get_chunk(key, registration, 0)
        await server._get_chunk(key, registration, 1)
        repeated = await server._get_chunk(key, registration, 0)

        self.assertEqual(first, repeated)
        self.assertEqual(client.calls, 2)
        self.assertEqual(registration.fetched, 16)
        self.assertEqual(registration.disk_hits, 1)
        server.unregister(key)
        self.assertIsNotNone(cache_dir)
        self.assertFalse(cache_dir.exists())

    async def test_a_dropped_connection_is_retried(self) -> None:
        from app import mtproto_range

        class DropOnce(FakeTelegramClient):
            def iter_download(self, _media, *, offset, chunk_size, file_size, **_kwargs):
                self.calls += 1
                failed = self.calls == 1

                async def chunks():
                    if failed:
                        raise ConnectionError("dropped")
                    yield bytes([offset // chunk_size]) * min(chunk_size, file_size - offset)

                return chunks()

        previous = mtproto_range.CHUNK_RETRY_PAUSE
        mtproto_range.CHUNK_RETRY_PAUSE = 0.0
        try:
            client = DropOnce()
            server = MTProtoRangeServer(client, chunk_size=8, cache_bytes=16)
            registration = MediaRegistration(object(), 24, "test.mp4", budget=16)
            chunk = await server._get_chunk("source", registration, 0)
        finally:
            mtproto_range.CHUNK_RETRY_PAUSE = previous

        self.assertEqual(chunk, bytes([0]) * 8)
        self.assertEqual(client.calls, 2)
        self.assertEqual(registration.fetched, 8)

    async def test_a_dead_connection_does_not_stick_the_index_scan(self) -> None:
        from app import mtproto_range

        class AlwaysDown(FakeTelegramClient):
            def iter_download(self, _media, *, offset, chunk_size, file_size, **_kwargs):
                self.calls += 1

                async def chunks():
                    raise ConnectionError("down")
                    yield b""

                return chunks()

        previous = mtproto_range.CHUNK_RETRY_PAUSE
        mtproto_range.CHUNK_RETRY_PAUSE = 0.0
        try:
            client = AlwaysDown()
            server = MTProtoRangeServer(client, chunk_size=8, cache_bytes=16)
            registration = MediaRegistration(object(), 24, "test.mp4", budget=16)
            with self.assertRaises(ConnectionError):
                await server._ensure_layout("source", registration)
        finally:
            mtproto_range.CHUNK_RETRY_PAUSE = previous

        self.assertFalse(registration.layout_checked)
        self.assertEqual(client.calls, mtproto_range.CHUNK_READ_ATTEMPTS)
        self.assertIsNone(registration.failure)

    async def test_one_failed_chunk_does_not_block_the_next(self) -> None:
        from app import mtproto_range

        class FailChunkZero(FakeTelegramClient):
            def iter_download(self, _media, *, offset, chunk_size, file_size, **_kwargs):
                self.calls += 1

                async def chunks():
                    if offset == 0:
                        raise ConnectionError("down")
                    yield bytes([offset // chunk_size]) * min(chunk_size, file_size - offset)

                return chunks()

        previous = mtproto_range.CHUNK_RETRY_PAUSE
        mtproto_range.CHUNK_RETRY_PAUSE = 0.0
        try:
            client = FailChunkZero()
            server = MTProtoRangeServer(client, chunk_size=8, cache_bytes=16)
            registration = MediaRegistration(object(), 24, "test.mp4", budget=16)
            with self.assertRaises(ConnectionError):
                await server._get_chunk("source", registration, 0)
            nxt = await server._get_chunk("source", registration, 1)
        finally:
            mtproto_range.CHUNK_RETRY_PAUSE = previous

        self.assertIsNone(registration.failure)
        self.assertEqual(nxt, bytes([1]) * 8)


if __name__ == "__main__":
    unittest.main()
