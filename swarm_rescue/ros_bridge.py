import json,math
def integer(value,lo,hi):
    if type(value) is not int or not lo<=value<=hi: raise ValueError("integer outside supported range")
    return value
def number(value):
    if type(value) not in (int,float) or not math.isfinite(value): raise ValueError("finite number required")
    return float(value)
from .obstacles import trial
def evaluate(payload):
    seed=integer(payload["seed"],0,1000000000)
    steps=integer(payload["steps"],1,200)
    size=integer(payload["size"],2,20)
    agents=integer(payload["agents"],1,size)
    dropout=number(payload["dropout"])
    return trial(seed,steps,size,agents,dropout,payload["policy"],include_trace=payload.get("trace") is True)

def respond(raw):
    ident=None
    try:
        if len(raw)>250000: raise ValueError("request too large")
        request=json.loads(raw);ident=request["id"]
        if not isinstance(ident,str) or not 1<=len(ident)<=128: raise ValueError("invalid request id")
        return json.dumps({"id":ident,"ok":True,"result":evaluate(request["payload"])},allow_nan=False)
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,AttributeError) as exc:
        return json.dumps({"id":ident,"ok":False,"error":str(exc)[:200]})
def main():
    import rclpy
    from std_msgs.msg import String
    rclpy.init()
    node=rclpy.create_node("swarm_rescue_research_adapter")
    pub=node.create_publisher(String,"/swarm_rescue/result",10)
    def callback(msg):
        out=String();out.data=respond(msg.data);pub.publish(out)
    sub=node.create_subscription(String,"/swarm_rescue/request",callback,10)
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally:
        node.destroy_node()
        if rclpy.ok():rclpy.shutdown()
if __name__=="__main__":main()
