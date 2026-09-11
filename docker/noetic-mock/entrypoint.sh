#!/usr/bin/env bash
set -eo pipefail

source /opt/ros/noetic/setup.bash
mkdir -p /tmp/rdd_mock_ws/src "${ROS_HOME}"
ln -s /source/bot_mock /tmp/rdd_mock_ws/src/bot_mock
catkin_make -C /tmp/rdd_mock_ws -DPYTHON_EXECUTABLE=/usr/bin/python3
source /tmp/rdd_mock_ws/devel/setup.bash
cd /tmp/rdd_mock_ws

case "${1:-test}" in
  test) exec python3 /usr/local/lib/rdd_mock_smoke_test.py ;;
  mock) exec roslaunch bot_mock mock_navigation.launch ;;
  shell) exec bash --noprofile --norc ;;
  *) echo 'Usage: test | mock | shell' >&2; exit 2 ;;
esac
