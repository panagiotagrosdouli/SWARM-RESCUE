#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
source /opt/ros/jazzy/setup.bash
source gazebo/process.sh
export PYTHONPATH="$PWD:${PYTHONPATH:-}" ROS_DOMAIN_ID=75 GZ_PARTITION="native-demo-$$"
export LIBGL_ALWAYS_SOFTWARE=1 QT_X11_NO_MITSHM=1 XDG_RUNTIME_DIR="$(mktemp -d)"
chmod 700 "$XDG_RUNTIME_DIR"
out="$PWD/results/native";mkdir -p "$out"
pids=();recorder="";bag=""
stop(){ bounded_stop "$recorder" recorder || true; bounded_stop "$bag" bag || true; for p in "${pids[@]}"; do kill -TERM "$p" 2>/dev/null || true; done; }
trap stop EXIT
launch(){ local name="$1";shift;"$@" >"$out/$name.log" 2>&1 & pids+=("$!"); }
launch openbox openbox
for i in $(seq 1 15);do wmctrl -m >"$out/window_manager.txt" 2>&1 && break; sleep 1;done
wmctrl -m || { cat "$out/openbox.log";exit 1; }
python3 gazebo/prepare_world.py "$out/world.sdf"
launch gazebo gz sim -r "$out/world.sdf"
n=$(python3 -c 'import json;print(json.load(open("gazebo/demo_config.json"))["robots"])')
args=('/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock')
topics=(/clock /demo/markers /demo/status)
for ((i=0;i<n;i++)); do
 args+=("/bot$i/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist" "/bot$i/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry" "/model/bot$i/pose@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V")
 topics+=("/bot$i/cmd_vel" "/bot$i/odom" "/model/bot$i/pose" "/bot$i/path")
done
launch bridge ros2 run ros_gz_bridge parameter_bridge "${args[@]}"
launch rviz rviz2 -d gazebo/demo.rviz
gzwin="";rvwin=""
for i in $(seq 1 70);do
 wmctrl -lp >"$out/windows.txt" 2>/dev/null || true
 rvwin="$(awk 'tolower($0) ~ /rviz/ {print $1;exit}' "$out/windows.txt")"
 gzwin="$(awk 'tolower($0) !~ /rviz/ && tolower($0) ~ /gazebo sim|gz sim/ {print $1;exit}' "$out/windows.txt")"
 [[ -n "$gzwin" && -n "$rvwin" && "$gzwin" != "$rvwin" ]] && break
 sleep 1
done
[[ -n "$gzwin" && -n "$rvwin" && "$gzwin" != "$rvwin" ]] || { cat "$out/windows.txt";for log in gazebo rviz bridge openbox;do tail -30 "$out/$log.log";done;exit 1; }
for w in "$gzwin" "$rvwin";do wmctrl -i -r "$w" -b remove,maximized_vert,maximized_horz || true;done
wmctrl -i -r "$gzwin" -e 0,0,0,790,850
wmctrl -i -r "$rvwin" -e 0,800,0,790,850
interruptible ffmpeg -nostdin -hide_banner -loglevel warning -y -f x11grab -framerate 10 -video_size 1600x900 -i "$DISPLAY" -c:v libx264 -preset ultrafast -crf 25 -threads 2 -pix_fmt yuv420p "$out/capture.mkv" >"$out/ffmpeg.log" 2>&1 & recorder=$!
interruptible ros2 bag record -o "$out/bag" "${topics[@]}" >"$out/bag.log" 2>&1 & bag=$!
timeout 260 python3 gazebo/mission.py
sleep 2
stop;trap - EXIT
ffmpeg -v error -y -i "$out/capture.mkv" -c copy -movflags +faststart "$out/mission.mp4"
ffmpeg -v error -i "$out/mission.mp4" -f null -
ffprobe -v error -show_streams -show_format -of json "$out/mission.mp4" >"$out/video_metadata.json"
ffmpeg -v error -y -ss 3 -i "$out/mission.mp4" -frames:v 1 -threads 1 "$out/preview.png"
ros2 bag info "$out/bag" >"$out/bag_info.txt"
python3 - "$out" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);m=json.loads((p/"mission.json").read_text())
assert m["trace"] and all(n>10 for n in m["odom_counts"]) and all(n>10 for n in m["truth_counts"]),m.get("error")
print("Native telemetry verified; mission outcome:",m["passed"])
PY
(cd "$out";sha256sum mission.mp4 mission.json preview.png video_metadata.json bag_info.txt > SHA256SUMS)
