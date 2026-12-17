import unittest
from swarm_rescue import explore, trial
class TestAlgorithm(unittest.TestCase):
    def test_disconnected(self):
        self.assertEqual(explore(dropout=1,share=True),explore(dropout=1,share=False))
    def test_coverage_bounds(self):
        self.assertTrue(0<=explore()["coverage"]<=1)
    def test_determinism(self):
        self.assertEqual(trial(7),trial(7))
