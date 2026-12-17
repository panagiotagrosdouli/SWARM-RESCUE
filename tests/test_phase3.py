import unittest
from swarm_rescue.obstacles import world,trial,paths
class TestPhase3(unittest.TestCase):
    def test_connected_world(self):
        for seed in range(5):
            f=world(seed,8)
            self.assertEqual(set(paths((0,0),8,f,set())[1]),f)
    def test_no_links(self):
        self.assertEqual(trial(0,20,dropout=1,policy="independent"),trial(0,20,dropout=1,policy="coordinated"))
    def test_collision_free(self):
        for seed in range(5): self.assertEqual(trial(seed,30)["collision_events"],0)
