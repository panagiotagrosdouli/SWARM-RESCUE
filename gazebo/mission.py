"""Native Gazebo closed-loop commissioning; RViz markers show received ROS telemetry."""
import json,math,time,os
from pathlib import Path
from acceptance import evaluate_waypoints
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import Twist,Point
from nav_msgs.msg import Odometry,Path as RosPath
from geometry_msgs.msg import PoseStamped
from tf2_msgs.msg import TFMessage
from visualization_msgs.msg import Marker,MarkerArray
from std_msgs.msg import String
C=json.loads(Path("gazebo/demo_config.json").read_text())
N=C["robots"];START=C["starts"];MODE=C["mode"];PKG=C["package"]
SCALE=.65

def wrap(a):return math.atan2(math.sin(a),math.cos(a))
class Demo(Node):
    def __init__(self):
        super().__init__(PKG+"_native_mission")
        self.pose={};self.truth={};self.count=[0]*N;self.gt_count=[0]*N;self.odom_at={};self.truth_at={};self.commands=[];self.waypoints=[];self.trace=[];self.hist=[[] for _ in range(N)]
        self.pubs=[];self.paths=[]
        for i in range(N):
            self.pubs.append(self.create_publisher(Twist,f"/bot{i}/cmd_vel",10))
            self.paths.append(self.create_publisher(RosPath,f"/bot{i}/path",10))
            self.create_subscription(Odometry,f"/bot{i}/odom",lambda m,i=i:self.odom(i,m),qos_profile_sensor_data)
            self.create_subscription(TFMessage,f"/model/bot{i}/pose",lambda m,i=i:self.gt(i,m),qos_profile_sensor_data)
        self.mark=self.create_publisher(MarkerArray,"/demo/markers",10)
        self.status=self.create_publisher(String,"/demo/status",10)
    def odom(self,i,m):
        p=m.pose.pose.position;q=m.pose.pose.orientation
        self.pose[i]=(p.x+START[i][0],p.y+START[i][1],math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z)))
        self.count[i]+=1;self.odom_at[i]=time.monotonic()
    def gt(self,i,m):
        for t in m.transforms:
            if t.child_frame_id.split("::")[-1].split("/")[-1]==f"bot{i}":
                p=t.transform.translation;self.truth[i]=(p.x,p.y);self.gt_count[i]+=1;self.truth_at[i]=time.monotonic()
    def cmd(self,i,v=0.,w=0.):
        m=Twist();m.linear.x=float(v);m.angular.z=float(w);self.pubs[i].publish(m)
    def update(self,label,goals):
        stamp=self.get_clock().now().to_msg();markers=MarkerArray()
        for i,p in self.truth.items():
            self.hist[i].append(p)
            for k,xy in enumerate((p,goals.get(i,p))):
                m=Marker();m.header.frame_id="world";m.header.stamp=stamp;m.ns="robot" if k==0 else "goal";m.id=i;m.type=Marker.CUBE if k==0 else Marker.SPHERE;m.action=Marker.ADD
                m.pose.position.x=float(xy[0]);m.pose.position.y=float(xy[1]);m.pose.position.z=.15;m.pose.orientation.w=1.
                m.scale.x=m.scale.y=.25 if k==0 else .15;m.scale.z=.12
                m.color.r=.15 if k==0 else 1.;m.color.g=.8;m.color.b=.95 if k==0 else .1;m.color.a=1.;markers.markers.append(m)
            path=RosPath();path.header.frame_id="world";path.header.stamp=stamp
            for x,y in self.hist[i][::3]:
                pmsg=PoseStamped();pmsg.header=path.header;pmsg.pose.position.x=x;pmsg.pose.position.y=y;pmsg.pose.orientation.w=1.;path.poses.append(pmsg)
            self.paths[i].publish(path)
        m=Marker();m.header.frame_id="world";m.header.stamp=stamp;m.ns="status";m.id=0;m.type=Marker.TEXT_VIEW_FACING;m.action=Marker.ADD;m.pose.position.x=.5;m.pose.position.y=-.7;m.pose.position.z=.5;m.pose.orientation.w=1.;m.scale.z=.18;m.color.r=m.color.g=m.color.b=m.color.a=1.;m.text=label;markers.markers.append(m);self.mark.publish(markers)
        s=String();s.data=label;self.status.publish(s)
        self.trace.append({"time":time.monotonic(),"label":label,"truth":dict(self.truth),"odom":dict(self.pose),"goals":goals})
    def drive(self,goals,label,limit=35):
        until=time.monotonic()+limit
        while time.monotonic()<until:
            rclpy.spin_once(self,timeout_sec=.03)
            done=True
            for i,g in goals.items():
                if time.monotonic()-self.odom_at.get(i,0)>.6:
                    self.cmd(i);done=False;continue
                x,y,yaw=self.pose[i];d=math.hypot(g[0]-x,g[1]-y);angle=wrap(math.atan2(g[1]-y,g[0]-x)-yaw)
                if d<.09:self.cmd(i);continue
                done=False;self.cmd(i,min(.22,d*.8)*max(0.,math.cos(angle)) if abs(angle)<.45 else 0.,max(-.8,min(.8,angle*1.6)))
            self.update(label,goals)
            if done:
                baseline={i:self.gt_count[i] for i in goals}
                until_settle=time.monotonic()+1.0
                while time.monotonic()<until_settle:
                    for i in goals:self.cmd(i)
                    rclpy.spin_once(self,timeout_sec=.03)
                    time.sleep(.02)
                for i,g in goals.items():
                    fresh=self.gt_count[i]>baseline[i] and time.monotonic()-self.truth_at.get(i,0)<.6
                    self.waypoints.append({"robot":i,"label":label,"goal":g,"truth":self.truth.get(i),"fresh":fresh})
                return True
            time.sleep(.04)
        return False

def main():
    rclpy.init();n=Demo();result={"project":C["title"],"mode":MODE,"scope":C["scope"],"passed":False}
    try:
        until=time.monotonic()+45
        while time.monotonic()<until and (len(n.pose)<N or len(n.truth)<N or not all(p.get_subscription_count() for p in n.pubs)):
            rclpy.spin_once(n,timeout_sec=.1)
        if len(n.pose)<N or len(n.truth)<N:raise RuntimeError("native telemetry readiness failed")
        first=dict(n.truth);goal={}
        if MODE=="reflex":
            from robot_reflex.consensus import consensus
            samples=[];begin=time.monotonic();rejected=0
            while time.monotonic()-begin<23:
                rclpy.spin_once(n,timeout_sec=.04);t=time.monotonic()-begin;x=n.pose[0][0]
                fault=2<t<5;readings=[x+(3 if fault else 0),x+.02,x-.02];samples.append((.015,readings))
                estimate,bad=consensus(samples)[-1];rejected+=int(fault and 0 in bad)
                n.cmd(0,.24 if estimate<1.1 else 0.);n.update(f"Consensus {estimate:.2f} | rejected {bad}",{0:(1.1,0)})
                if estimate>=1.1 and t>5:break
                time.sleep(.04)
            result["fault_rejections"]=rejected;result["passed"]=rejected>5 and n.truth[0][0]-first[0][0]>.7
        else:
            from importlib import import_module
            evaluate=import_module(PKG+".ros_bridge").evaluate
            payload=C["payload"];reply=evaluate(payload);result["algorithm_reply"]=reply
            if MODE=="memory":
                target=reply["ranked_rooms"][0];goal={0:tuple(C["rooms"][target])};ok=n.drive(goal,"Memory target: "+target)
            elif MODE=="neural":
                ok=True
                for cell in reply["path"][1:]:
                    goal={0:tuple(SCALE*v for v in cell)}
                    if not n.drive(goal,"Command: "+payload["command"]):ok=False;break
            elif MODE=="swarm":
                ok=True
                for snap in reply["trace"][1:7]:
                    for i,cell in enumerate(snap["positions"]):
                        goal={i:tuple(SCALE*v for v in cell)}
                        if not n.drive(goal,f"Swarm tick {snap['tick']} | robot {i+1}"):ok=False;break
                    if not ok:break
            elif MODE=="abyss":
                ok=True
                for snap in reply["trace"][1:]:
                    goal={0:tuple(SCALE*v for v in snap["position"])}
                    if not n.drive(goal,f"Energy {snap['energy']} | {snap['phase']}"):ok=False;break
            result["passed"]=ok and any(math.dist(first[i],n.truth[i])>.15 for i in first) if MODE!="abyss" else ok and len(n.hist[0])>20 and math.dist(first[0],n.truth[0])<.25
        result["odometry_commissioning_passed"]=result["passed"]
        result["waypoint_acceptance"]=evaluate_waypoints(n.waypoints,limit=.23)
        result["passed"]=result["odometry_commissioning_passed"] and result["waypoint_acceptance"]["passed"]
        result["initial_truth"]=first;result["final_truth"]=dict(n.truth)
    except Exception as e:result["error"]=str(e)
    finally:
        for i in range(N):n.cmd(i)
        result["odom_counts"]=n.count;result["truth_counts"]=n.gt_count;result["trace"]=n.trace;result["waypoints"]=n.waypoints
        out=Path("results/native");out.mkdir(parents=True,exist_ok=True);(out/"mission.json").write_text(json.dumps(result,indent=2)+"\n")
        print(json.dumps({k:v for k,v in result.items() if k not in ("trace","algorithm_reply")}))
        n.destroy_node();rclpy.shutdown()
    # Failed mission remains recorded; workflow separately reports outcome.
if __name__=="__main__":main()
