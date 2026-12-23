#!/bin/bash
set -eo pipefail
cd /ward/lab
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=71 ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST GZ_PARTITION=aric_sim GZ_IP=127.0.0.1
export LIBGL_ALWAYS_SOFTWARE=1 EGL_PLATFORM=surfaceless XDG_RUNTIME_DIR=/tmp/aric-graphics
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
mkdir -pm 700 "$XDG_RUNTIME_DIR" /tmp/ward
P=/opt/ros/jazzy/lib
cfg=/ward/lab/ros/nav.yaml
children=()
declare -A component
function start_component(){
    name=$1
    shift
    "$@" >"/tmp/ward/$name.log" 2>&1 &
    children+=("$!")
    component[$!]=$name
}
function finish_lab(){
    kill -TERM "${children[@]}" 2>/dev/null || true
    wait || true
}
trap finish_lab EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
start_component lift python3 elevator.py
start_component gazebo gz sim -r -s -v 3 --headless-rendering ros/ward.sdf
start_component bridge "$P/ros_gz_bridge/parameter_bridge" \
  '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock' '/truth@nav_msgs/msg/Odometry[gz.msgs.Odometry' \
  '/drive@geometry_msgs/msg/Twist]gz.msgs.Twist' '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan' \
  '/scan_low@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan' '/scan_down@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan'
start_component operator python3 mission.py --ros-args -p use_sim_time:=true
start_component map "$P/nav2_map_server/map_server" --ros-args --params-file "$cfg"
start_component planner "$P/nav2_planner/planner_server" --ros-args --params-file "$cfg"
start_component control "$P/nav2_controller/controller_server" --ros-args --params-file "$cfg"
start_component lifecycle "$P/nav2_lifecycle_manager/lifecycle_manager" --ros-args -r __node:=lifecycle_manager_navigation --params-file "$cfg"
status=0
wait -n -p exited || status=$?
# Preserve the failure context across a new launch. Never auto-resume a job.
{
    echo "Lab component ${component[$exited]} exited with status $status at $(date -u)"
    tail -n 15 /tmp/ward/{operator,control,planner,bridge,gazebo,lifecycle,map,lift}.log
} > /tmp/last-lab-exit.log 2>&1
echo "The simulation stopped. Review bash lab/run.sh failure before restarting." >&2
exit 1
