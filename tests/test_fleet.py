import asyncio
import unittest

from app.fleet import LEASE_SEC, STALE_SEC, Fleet


class FleetTests(unittest.TestCase):
    def test_idle_worker_can_be_reserved_once(self) -> None:
        async def check() -> None:
            fleet = Fleet("secret")
            self.assertFalse(fleet.allowed("nope"))
            self.assertTrue(fleet.allowed("secret"))
            self.assertIsNone(await fleet.try_reserve())
            await fleet.beat("副服务器", 1)
            self.assertEqual(await fleet.try_reserve(), "副服务器")
            self.assertIsNone(await fleet.try_reserve())
            await fleet.release("副服务器")
            self.assertEqual(await fleet.try_reserve(), "副服务器")

        asyncio.run(check())

    def test_silent_worker_is_offline(self) -> None:
        async def check() -> None:
            fleet = Fleet("secret")
            await fleet.beat("副服务器", 1)
            fleet._workers["副服务器"]["seen"] -= STALE_SEC + 5
            self.assertIsNone(await fleet.try_reserve())
            lines = await fleet.status_lines(False)
            self.assertIn("主节点 在线 · 空闲", "\n".join(lines))
            self.assertIn("副节点 1 离线", "\n".join(lines))

        asyncio.run(check())

    def test_a_live_job_is_not_stolen_after_a_short_pause(self) -> None:
        async def check() -> None:
            fleet = Fleet("secret")
            await fleet.beat("副服务器", 1)
            name = await fleet.try_reserve()
            self.assertIsNotNone(name)
            task = asyncio.create_task(fleet.handoff(name, {"chat_id": 1}))
            await asyncio.sleep(0.05)
            fleet._workers["副服务器"]["seen"] -= STALE_SEC + 5
            await fleet.sweep()
            self.assertFalse(task.done())
            fleet._workers["副服务器"]["seen"] -= LEASE_SEC
            await fleet.sweep()
            self.assertIsNone(await task)

        asyncio.run(check())


class QueueDispatchTests(unittest.TestCase):
    def test_a_freed_worker_takes_the_next_waiter(self) -> None:
        async def check() -> None:
            import app.bot as bot
            from app.bot import JobQueue

            class Fake:
                def __init__(self) -> None:
                    self.free = True

                async def try_reserve(self):
                    if not self.free:
                        return None
                    self.free = False
                    return "w"

                async def release(self, name: str) -> None:
                    self.free = True

            fake = Fake()
            bot._fleet = fake
            queue = JobQueue(1)
            queue.batch_quiet = 3600
            client = object()
            first = await queue.join(client, 1, 1, "a.mp4")
            second = await queue.join(client, 1, 2, "b.mp4")
            self.assertEqual(first.runner, "local")
            self.assertEqual(second.runner, "w")
            third = asyncio.create_task(queue.join(client, 1, 3, "c.mp4"))
            await asyncio.sleep(0.05)
            self.assertFalse(third.done())
            await queue.leave(first)
            got = await asyncio.wait_for(third, 1)
            self.assertEqual(got.runner, "local")
            fourth = asyncio.create_task(queue.join(client, 1, 4, "d.mp4"))
            await asyncio.sleep(0.05)
            self.assertFalse(fourth.done())
            await queue.leave(second)
            got4 = await asyncio.wait_for(fourth, 1)
            self.assertEqual(got4.runner, "w")
            await queue.leave(got)
            await queue.leave(got4)
            bot._fleet = None

        asyncio.run(check())


if __name__ == "__main__":
    unittest.main()
