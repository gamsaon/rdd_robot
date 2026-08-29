# ROS Dependencies

Target platform:

- Ubuntu 20.04
- ROS Noetic
- Python 3

Recommended system packages:

```bash
sudo apt update
sudo apt install \
  build-essential cmake git python3-pip python3-serial python3-psutil python3-rosdep \
  ros-noetic-desktop-full \
  ros-noetic-navigation ros-noetic-map-server ros-noetic-move-base \
  ros-noetic-amcl ros-noetic-dwa-local-planner \
  ros-noetic-robot-localization ros-noetic-robot-pose-ekf \
  ros-noetic-serial ros-noetic-realtime-tools \
  ros-noetic-tf ros-noetic-tf2 ros-noetic-tf2-ros ros-noetic-tf2-geometry-msgs \
  ros-noetic-xacro ros-noetic-urdf ros-noetic-robot-state-publisher \
  ros-noetic-joint-state-publisher ros-noetic-rviz \
  ros-noetic-image-transport ros-noetic-image-view ros-noetic-depth-image-proc \
  ros-noetic-rosbridge-server
```

Then:

```bash
sudo rosdep init || true
rosdep update
rosdep install --from-paths ~/catkin_ws/src --ignore-src -r -y
```

This workspace contains Cartographer/non-catkin packages, so use:

```bash
catkin_make_isolated
```

not plain `catkin_make`.
