# ROS 2 Jazzy research adapter

Bounded synthetic multi-agent obstacle-world scenario. Returns exploration metrics, not robot commands.

Transport: std_msgs/msg/String JSON envelopes on /swarm_rescue/request and /swarm_rescue/result, default reliable QoS depth 10. Run from repository root in a sourced Jazzy environment:

```bash
python3 tools/ros_smoke.py
```

The smoke client launches the adapter. The fixture in examples/ros_request.json is wrapped as {"id":"unique","payload":...}; response has id, ok, result or error. This batch interface is a research prototype, not a standard ROS action/service, controller, native simulation, or real sensor validation. The workflow tests actual DDS transport if successful. Production integration requires typed messages, deadlines, authentication/isolation and independent safety checks.

Reference: https://docs.ros.org/en/jazzy/Tutorials/Beginner-Client-Libraries/Writing-A-Simple-Py-Publisher-And-Subscriber.html
