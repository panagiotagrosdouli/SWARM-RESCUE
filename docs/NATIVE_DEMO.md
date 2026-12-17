# Native Gazebo + RViz2 commissioning

Three separate Gazebo differential-drive robots follow the first six exploration ticks of the existing cooperative planner, sequentially to limit physical collision risk. Known grid, abstract communication schedule, no UAV or full mission success claim.

ROS 2 Jazzy, Gazebo Harmonic, live bridge, odometry and ground-truth pose, RViz2 markers and measured trajectories, actual desktop screen recording and ROS bag. Run `xvfb-run -a -s '-screen 0 1600x900x24' bash gazebo/run.sh`. Capture is verified separately from mission acceptance. [Workflow](https://github.com/panagiotagrosdouli/SWARM-RESCUE/actions/workflows/native-demo.yml). Not physical robot validation.
