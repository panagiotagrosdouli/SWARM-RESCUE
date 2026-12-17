import json,time,subprocess,sys
from pathlib import Path
import rclpy
from std_msgs.msg import String
def main():
    rclpy.init()
    node=rclpy.create_node("swarm_rescue_smoke_client")
    responses={}
    def receive(msg):
        response=json.loads(msg.data);responses[response["id"]]=response
    sub=node.create_subscription(String,"/swarm_rescue/result",receive,10)
    pub=node.create_publisher(String,"/swarm_rescue/request",10)
    proc=subprocess.Popen([sys.executable,"-m","swarm_rescue.ros_bridge"])
    try:
        deadline=time.monotonic()+30
        while (pub.get_subscription_count()<1 or sub.get_publisher_count()<1) and time.monotonic()<deadline:
            rclpy.spin_once(node,timeout_sec=.1)
            if proc.poll() is not None: raise RuntimeError("adapter exited")
        assert pub.get_subscription_count() and sub.get_publisher_count(),"DDS discovery failed"
        payload=json.loads(Path("examples/ros_request.json").read_text())
        for ident,body in [("valid",payload),("invalid",{})]:
            msg=String();msg.data=json.dumps({"id":ident,"payload":body});pub.publish(msg)
            deadline=time.monotonic()+15
            while ident not in responses and time.monotonic()<deadline:
                rclpy.spin_once(node,timeout_sec=.1)
            assert ident in responses,"response timeout"
        assert responses["valid"]["ok"] and not responses["invalid"]["ok"],responses
        result=responses["valid"]["result"]
        assert 0<=result["coverage"]<=1
        assert result["collision_events"]==0
        out=Path("results/ros-smoke.json");out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps({"scope":"ROS 2 DDS round-trip with synthetic fixture","responses":responses},indent=2)+"\n")
        print(out.read_text())
    finally:
        proc.terminate()
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()
        node.destroy_node();rclpy.shutdown()
if __name__=="__main__":main()
