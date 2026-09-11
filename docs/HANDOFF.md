# Handoff Summary

This file captures the working context from the robot PC session so another laptop can continue.

## ksn development environment — 2026-09-12

The repository was cloned to `/home/system/projects/robotics/rdd_robot` with its
HTTPS GitHub origin preserved. A Noetic/Focal Docker environment now builds only
`ros1_bot/bot_mock`; see `docs/NOETIC_MOCK.md` and `tools/noetic_mock.sh`.
The image build completed on Docker 28.1.1 / x86_64. Script syntax checks passed.
Runtime verification and the in-container catkin build are still pending.
The runner mounts mock source read-only, uses the
host UID/GID and container-local networking, and exposes no host devices.
The actual robot stack and its launch behavior were not changed.

## Repository

- GitHub remote: `git@github.com:gamsaon/rdd_robot.git`
- Main local repo: `/home/sokim/dobby`
- Active robot workspace on PC: `/home/sokim/catkin_ws/src/bot`
- ROS1 mirror in repo: `/home/sokim/dobby/ros1_bot`

## Current Robot State Learned

- ROS distro: Noetic on Ubuntu 20.04.
- Main run command: `bash ~/bot.sh`.
- `bot.sh` launches `bot_bringup/launch/start.launch`.
- `bot_core.py` starts hardware first, then NAV by default.
- Map files were saved under `/home/sokim/ROS_DB/map/` and copied into `pc_runtime_assets/ROS_DB/map/`.

## Devices Observed

- `/dev/RS232_MSB_Comm -> ttyUSB0`
- `/dev/RS232_MSB_Download -> ttyUSB1`
- `/dev/RS485_MD -> ttyUSB2`
- `/dev/RS485_None -> ttyUSB3`
- `/dev/USB_IMU -> ttyUSB4`
- `/dev/USB_Lidar -> ttyUSB5`
- `/dev/ydlidar -> ttyUSB5`

## Sensor And Navigation Notes

- `/scan` came from YDLiDAR at about 9.65 Hz.
- `/odom` originally came from `odom_pub` and was consumed by `move_base`.
- `/imu/data` came from `mi_driver_node`.
- IMU EKF fusion was added but made optional because navigation failed with EKF enabled.
- Default odometry is back to the original wheel odometry behavior.
- EKF can be tested with `use_ekf:=true` in `bot_localization/launch/odometry.launch.xml`.

## Motor Tuning

Motor response ramp settings were changed:

- `slow_start`: 300 -> 450
- `slow_down`: 250 -> 400

Motor serial baud is fixed in code at 57600.

## Server And Arduino/MSB

- Server/delivery code: `ros1_bot/bot_device/src/rddBot.py`
- Test code: `ros1_bot/bot_device/src/rs232_goal_test.py`
- RS232 port: `/dev/RS232_MSB_Comm`
- Baudrate: 115200
- Manual ready command returned `[1, 0]`, meaning ready and no error.

## ZED Camera Check

- USB showed device `2b03:f582`.
- `/dev/video*` did not appear.
- ZED SDK and `zed_wrapper` were not installed.
- NVIDIA GPU/CUDA were not present; only Intel graphics was observed.
- ZED SDK/depth features likely need NVIDIA/CUDA or a different host.

## Conversation Data

The full raw chat transcript is not exported by this environment. This handoff file is the portable summary for continuing on another laptop.
