import asyncio, sys, unittest
sys.path.insert(0,'.')
from modules.vessel_friction import _wave, vessel_score

class VesselFrictionTest(unittest.TestCase):
    def test_wave_peak(self):
        r=asyncio.run(_wave(10,n=20,latency=0.001))
        self.assertLessEqual(r['peak'],10); self.assertEqual(r['done'],20)
    def test_score_caps_provider(self):
        m={"speedup_50_vs_1":48,"benchmark_cycle":{"elapsed_s":0.4},"cost_per_outcome_usd":0}
        self.assertEqual(vessel_score(m),86)

class VesselFrictionIntegrityTest(unittest.TestCase):
    BASE={"speedup_50_vs_1":48,"benchmark_cycle":{"elapsed_s":0.4},
          "cost_per_outcome_usd":0}
    def test_failed_measurement_never_raises_score(self):
        self.assertEqual(vessel_score(dict(self.BASE)),86)
        for bad in [float('nan'),float('inf'),-50,True,"48",None]:
            for key in ("speedup_50_vs_1","cost_per_outcome_usd"):
                with self.assertRaises(ValueError):
                    vessel_score({**self.BASE,key:bad})
            with self.assertRaises(ValueError):
                vessel_score({**self.BASE,
                              "benchmark_cycle":{"elapsed_s":bad}})
        with self.assertRaises(ValueError):
            vessel_score({**self.BASE,"benchmark_cycle":{}})
        with self.assertRaises(ValueError): vessel_score(None)
    def test_wave_shapes(self):
        for kw in [dict(inflight=0),dict(inflight=True),
                   dict(inflight=5,n=0),dict(inflight=5,n=-3),
                   dict(inflight=5,latency=-1),
                   dict(inflight=5,latency=float('nan')),
                   dict(inflight=5,rate_limit=float('nan')),
                   dict(inflight=5,rate_limit=0)]:
            with self.assertRaises(ValueError): asyncio.run(_wave(**kw))
        r=asyncio.run(_wave(5,n=5,latency=0.001,rate_limit=2))
        self.assertEqual(r['done'],5)
        self.assertEqual(r['rate_limit_simulated'],2)

if __name__=="__main__":
    unittest.main()
