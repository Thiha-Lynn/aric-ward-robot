#!/bin/bash
# Isolated one-container ROS/Gazebo lab. Keep the source tree read-only.
set -euo pipefail
cd "$(dirname "$0")/.."
name=aric-ward-live
url=http://127.0.0.1:8770
action=${1:-start}
if ! docker info --format '{{.ServerVersion}}' >/dev/null 2>&1; then
    echo "Start Docker Desktop or Docker Engine, then run this script again." >&2
    exit 1
fi
if docker container inspect "$name" >/dev/null 2>&1; then
    mount=$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/ward"}}{{.Source}}{{end}}{{end}}' "$name")
    if [[ "$mount" != "$PWD" ]]; then
        echo "A lab already exists at $mount. Use its copy of lab/run.sh." >&2
        exit 1
    fi
elif [[ "$action" == start || "$action" == restart ]]; then
    docker run -d --init --name "$name" -p 127.0.0.1:8770:8770 -v "$PWD:/ward:ro" -w /ward ubuntu:24.04 sleep infinity
else
    echo "No lab container exists."
    exit 0
fi
case $action in
    stop) docker stop "$name"; exit 0 ;;
    restart) docker restart -t 3 "$name" >/dev/null ;;
    logs) docker exec "$name" bash -c 'tail -n 10 /tmp/startup.log /tmp/ward/*.log'; exit 0 ;;
    failure) docker exec "$name" bash -c 'if test -f /tmp/last-lab-exit.log; then cat /tmp/last-lab-exit.log; else echo "No component exit has been captured."; fi'; exit 0 ;;
    start) if [[ $(docker inspect -f '{{.State.Running}}' "$name") != true ]]; then docker start "$name" >/dev/null; fi ;;
    *) echo "Usage: bash lab/run.sh [start|stop|restart|logs|failure]" >&2; exit 2 ;;
esac
if ! docker exec "$name" test -x /opt/ros/jazzy/lib/nav2_controller/controller_server; then
    docker exec "$name" bash /ward/lab/install.sh
fi
if ! docker exec "$name" curl -sf --max-time 2 http://127.0.0.1:8770/api/state >/dev/null; then
    docker exec -d "$name" bash -c 'bash /ward/lab/ros/launch.sh >/tmp/startup.log 2>&1'
fi
for ((i=0;i<90;i++)); do
    if curl -fs --max-time 2 "$url/api/state" | grep -qv '"phase": "boot"'; then
        echo "ARIC is running at $url/"
        exit 0
    fi
    sleep 1
done
echo "Startup timed out. Inspect with bash lab/run.sh logs" >&2
exit 1
