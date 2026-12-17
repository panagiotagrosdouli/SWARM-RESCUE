import unittest
from swarm_rescue.external_eval import parse_map
from swarm_rescue.obstacles import trial
class TestExternal(unittest.TestCase):
    def test_map(self):
        size,free,total=parse_map(b"type octile\nheight 3\nwidth 3\nmap\n...\n.@.\n...\n")
        self.assertEqual((size,len(free),total),(3,8,8))
        r=trial(0,20,size,2,.4,"gossip",free,[(0,0),(2,2)])
        self.assertEqual(r["collision_events"],0)
