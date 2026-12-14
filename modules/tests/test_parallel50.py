import asyncio, os, sys, time, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from parallel50 import (ParallelScheduler, BudgetLedger, BudgetExceeded, route_task,
                        batch, EmptySpinGuard, capacity_plan,
                        thread_pool_map)

def io_tasks(n, dup=0):
    return [{"id": i, "payload": {"x": i % (n - dup) if dup else i}}
            for i in range(n)]

async def fake_io(task, route):
    await asyncio.sleep(0.02)
    return task["payload"]["x"] * 2

class Parallel50Test(unittest.TestCase):
    def test_50x_inflight_throughput(self):
        s = asyncio.run(ParallelScheduler(max_inflight=1).run(
            io_tasks(100), fake_io))["metrics"]
        p = asyncio.run(ParallelScheduler(max_inflight=50).run(
            io_tasks(100), fake_io))["metrics"]
        self.assertEqual(p["peak_inflight"], 50)
        self.assertGreater(p["throughput_per_s"],
                           20 * s["throughput_per_s"])

    def test_backpressure_defers_overflow(self):
        out = asyncio.run(ParallelScheduler(
            max_inflight=5, queue_max=10).run(io_tasks(25), fake_io))
        self.assertEqual(len(out["deferred_ids"]), 15)
        self.assertEqual(out["metrics"]["done"], 10)

    def test_inflight_dedupe_removes_work(self):
        out = asyncio.run(ParallelScheduler(max_inflight=50).run(
            io_tasks(100, dup=50), fake_io))
        self.assertGreaterEqual(out["metrics"]["deduped"], 40)

    def test_budget_hard_cap(self):
        led = BudgetLedger(cap_usd=10.0)
        led.charge("api", 9.99)
        with self.assertRaises(BudgetExceeded):
            led.charge("api", 0.02)
        self.assertEqual(led.report()["spent_usd"], 9.99)

    def test_batch_guard_capacity(self):
        self.assertEqual([len(b) for b in batch(list(range(120)), 50)],
                         [50, 50, 20])
        g = EmptySpinGuard()
        self.assertTrue(g.observe(1)["continue"])
        self.assertTrue(g.observe(0)["continue"])
        self.assertFalse(g.observe(0)["continue"])
        plan = capacity_plan(cores=4)
        self.assertEqual(plan["target_inflight"], 50)
        self.assertEqual(plan["cpu_capacity_x_cap"], 4)
        self.assertIsNone(plan["claim"])

    def test_thread_pool_blocking_io(self):
        def slow(x):
            time.sleep(0.02); return x
        out = thread_pool_map(slow, list(range(50)), workers=50)
        self.assertLess(out["elapsed_s"], 0.5)
        self.assertEqual(len(out["results"]), 50)

if __name__ == "__main__":
    unittest.main()

class Parallel50IntegrityTest(unittest.TestCase):
    def test_budget_nan_never_disables_cap(self):
        for bad in (float("nan"), float("inf"), -1, True, "10"):
            with self.assertRaises(ValueError):
                BudgetLedger(cap_usd=bad)
            with self.assertRaises(ValueError):
                BudgetLedger(10).charge("api", bad)
        led = BudgetLedger(10)
        with self.assertRaises(ValueError):
            led.charge(" ", 1.0)
        self.assertEqual(led.report()["spent_usd"], 0.0)

    def test_flag_strings_never_charge_paid(self):
        led = BudgetLedger(10)
        with self.assertRaises(ValueError):
            route_task({"needs_api": "no"}, led)
        self.assertEqual(led.report()["spent_usd"], 0.0)
        self.assertEqual(route_task({"needs_judge": 1}, led), "free")
        self.assertEqual(route_task({}, led), "local")

    def test_batch_and_cache_shapes(self):
        with self.assertRaises(ValueError):
            batch([1, 2, 3], -1)
        with self.assertRaises(ValueError):
            batch("abc", 2)
        from parallel50 import DedupeCache
        with self.assertRaises(ValueError):
            DedupeCache(max_entries=0)
        c = DedupeCache()
        c.put({"x": 1}, None)
        self.assertIn({"x": 1}, c)
        self.assertIsNone(c.get({"x": 1}))
        self.assertEqual(c.stats()["hits"], 1)
        with self.assertRaises(ValueError):
            c.put({"x": float("nan")}, 1)

    def test_scheduler_shapes(self):
        for kw in ({"max_inflight": 0}, {"queue_max": -1},
                   {"timeout_s": float("nan")}, {"retries": -1},
                   {"retries": True}):
            with self.assertRaises(ValueError):
                ParallelScheduler(**kw)
        with self.assertRaises(ValueError):
            ParallelScheduler().metrics(-1, 10)
        with self.assertRaises(ValueError):
            capacity_plan(serial_inflight=-1, target_x=-50, cores=0)
        with self.assertRaises(ValueError):
            EmptySpinGuard(max_stagnant=0)
        with self.assertRaises(ValueError):
            EmptySpinGuard().observe(True)

    def test_failed_original_not_deduped_success(self):
        async def fail(task, route):
            raise RuntimeError("x")
        out = asyncio.run(ParallelScheduler().run(
            [{"id": 1, "payload": {"x": 1}},
             {"id": 2, "payload": {"x": 1}}], fail))
        self.assertEqual(out["results"][1]["error"], "RuntimeError")
        self.assertTrue(out["results"][1]["deduped"])
        self.assertEqual(out["metrics"]["done"], 0)

    def test_budget_exceeded_is_per_task_error(self):
        async def ok(task, route):
            return None
        s = ParallelScheduler(ledger=BudgetLedger(cap_usd=0.001))
        out = asyncio.run(s.run(
            [{"id": 1, "payload": {"x": 1}, "needs_api": True,
              "est_usd": 1.0},
             {"id": 2, "payload": {"x": 2}}], ok))
        self.assertEqual(out["results"][0]["error"], "BudgetExceeded")
        self.assertEqual(out["metrics"]["done"], 1)
        self.assertEqual(out["metrics"]["failed"], 1)
        again = asyncio.run(s.run([{"id": 3, "payload": {"x": 2}}], ok))
        self.assertTrue(again["results"][0]["deduped"])  # cached None

    def test_run_task_shapes(self):
        async def ok(task, route):
            return 1
        for tasks in ([{"id": 1}], [{"id": 1, "payload": {}},
                                     {"id": 1, "payload": {"y": 1}}],
                      [{"id": 1, "payload": {}, "priority": float("nan")}],
                      [{"id": 1, "payload": {"x": float("inf")}}]):
            with self.assertRaises(ValueError):
                asyncio.run(ParallelScheduler().run(tasks, ok))
