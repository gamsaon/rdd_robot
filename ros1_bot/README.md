# RDD Robot ROS1 Stack

ROS Noetic stack for the RDD delivery/autonomous mobile robot.

## Quick Start On A New PC

1. Install Ubuntu 20.04 and ROS Noetic desktop.
2. Clone this repository.
3. Create a ROS workspace and copy or symlink `ros1_bot` into `catkin_ws/src/bot`.
4. Install dependencies:

   ```bash
   sudo apt update
   sudo apt install python3-rosdep python3-serial python3-psutil ros-noetic-navigation ros-noetic-map-server ros-noetic-move-base ros-noetic-robot-localization ros-noetic-serial ros-noetic-tf ros-noetic-tf2-ros ros-noetic-xacro ros-noetic-robot-state-publisher
   sudo rosdep init || true
   rosdep update
   rosdep install --from-paths ~/catkin_ws/src --ignore-src -r -y
   ```

5. Build with isolated mode because this workspace includes Cartographer/non-catkin code:

   ```bash
   cd ~/catkin_ws
   catkin_make_isolated
   ```

6. Source the workspace:

   ```bash
   source /opt/ros/noetic/setup.bash
   source ~/catkin_ws/devel_isolated/setup.bash
   ```

7. On the robot PC, install udev rules from `pc_runtime_assets/udev/99-rdd-robot.rules`.
8. Run the robot:

   ```bash
   bash ~/bot.sh
   ```

## Main Runtime Flow

`bot.sh` launches `bot_bringup/launch/start.launch`, which starts `bot_core.py`.
`bot_core.py` always starts `roboton.launch.xml` for hardware, odometry, TF, IMU, LiDAR, and state publishing. It then starts either navigation or SLAM depending on `/bot_mode`.

Common mode commands:

```bash
rostopic pub --once /bot_mode std_msgs/String "data: 'NAV'"
rostopic pub --once /bot_mode std_msgs/String "data: 'SLAM'"
rostopic pub --once /bot_mode std_msgs/String "data: 'RESET'"
```

Emergency goal cancel and stop:

```bash
rostopic pub --once /move_base/cancel actionlib_msgs/GoalID "{}"
rostopic pub --once /cmd_vel geometry_msgs/Twist "linear:
  x: 0.0
  y: 0.0
  z: 0.0
angular:
  x: 0.0
  y: 0.0
  z: 0.0"
```

## Hardware Notes

- Motor RS485: `/dev/RS485_MD`, 57600 baud in `md_robot_node`.
- Industrial Arduino/MSB RS232: `/dev/RS232_MSB_Comm`, 115200 baud.
- IMU: `/dev/USB_IMU`, publishes `/imu/data`.
- YDLiDAR: `/dev/USB_Lidar`, 230400 baud, publishes `/scan`.

IMU fusion is present but optional. Default navigation uses wheel odometry directly. To test EKF fusion, launch odometry with `use_ekf:=true`.

## Offline Development

Use `bot_mock` for development without the robot hardware:

```bash
roslaunch bot_mock mock_navigation.launch
```

See `docs/OFFLINE_DEVELOPMENT.md` for mock sensors, fake server, fake Arduino/MSB, and rosbag workflow.
