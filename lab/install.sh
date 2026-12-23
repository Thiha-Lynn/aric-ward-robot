#!/bin/bash
# Run only inside the Ubuntu Noble lab container, never on a robot.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y --no-install-recommends ca-certificates curl gnupg
curl -fsSL --retry 4 https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu noble main" >/etc/apt/sources.list.d/ros2.list
apt-get -o Acquire::Retries=4 update
apt-get -o Acquire::Retries=4 install -y --no-install-recommends \
  ros-jazzy-ros-gz-sim ros-jazzy-ros-gz-bridge ros-jazzy-navigation2 \
  ros-jazzy-nav2-bringup ros-jazzy-ros2topic ros-jazzy-ros2node ros-jazzy-ros2action \
  ros-jazzy-ros2service ros-jazzy-ros2launch ros-jazzy-tf2-ros-py \
  libgl1-mesa-dri libegl1 python3-numpy
apt-get clean
