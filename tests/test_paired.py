import unittest
from swarm_rescue.paired import interval,quantile,analyze
from swarm_rescue.obstacles import benchmark
class TestPaired(unittest.TestCase):
    def test_constant(self):
        self.assertEqual(interval([2,2,2],100)["ci95"],[2,2])
    def test_reproducibility(self):
        self.assertEqual(interval([-1,0,2],100),interval([-1,0,2],100))
    def test_end_to_end(self):
        r=analyze(benchmark(2,100),100)
        self.assertTrue(r["groups"])
        for g in r["groups"].values():
            for m in g.values():self.assertEqual(m["n"],2)
