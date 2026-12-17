import unittest
from swarm_rescue.frontier import components,explore
class TestAdvanced(unittest.TestCase):
    def test_components(self):
        self.assertEqual(components([(0,0),(1,0),(5,5)],[True,True,True],2),[[0,1],[2]])
    def test_no_communication(self):
        self.assertEqual(explore(0,20,dropout=1,policy="independent"),explore(0,20,dropout=1,policy="coordinated"))
    def test_vertex_safety(self):
        for seed in range(5):
            self.assertTrue(explore(seed,40)["collision_free"])
