import json,unittest
from pathlib import Path
from swarm_rescue.ros_bridge import respond
class TestROSBridge(unittest.TestCase):
    def test_valid(self):
        payload=json.loads(Path("examples/ros_request.json").read_text())
        r=json.loads(respond(json.dumps({"id":"test","payload":payload})))
        self.assertTrue(r["ok"],r);self.assertEqual(r["id"],"test")
    def test_invalid(self):
        for raw in ("not JSON",'{"id":"test","payload":{}}'):
            self.assertFalse(json.loads(respond(raw))["ok"])
