import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"gazebo"))
from acceptance import evaluate_waypoints
class TestWaypointAcceptance(unittest.TestCase):
    def row(self,truth,fresh=True):return {"goal":[1,0],"truth":truth,"fresh":fresh}
    def test_good(self):self.assertTrue(evaluate_waypoints([self.row([.9,0])])["passed"])
    def test_odom_success_not_enough(self):self.assertFalse(evaluate_waypoints([self.row([1,.81])])["passed"])
    def test_missing_and_stale(self):
        for rows in ([],[self.row(None)],[self.row([1,0],False)]):
            self.assertFalse(evaluate_waypoints(rows)["passed"])
    def test_every_waypoint(self):self.assertFalse(evaluate_waypoints([self.row([1,0]),self.row([1,.5])])["passed"])
