# RDD Robot Workspace

Portable repository for the RDD autonomous delivery robot.

## Contents

- `ros1_bot/`: ROS Noetic robot stack used on the robot PC.
- `ros1_bot/bot_mock/`: Mock nodes for development without robot hardware.
- `pc_runtime_assets/`: Runtime files copied from the robot PC, including `bot.sh`, RViz config, map files, udev rules, and rosbag notes.
- `docs/`: Setup, dependency, server protocol, offline development, and handoff notes.
- `Doro_mobile_packet/` and `dobby_*`: Older ROS2/Doro-related workspace files kept for reference.

## Start Here On Another Laptop

On Ubuntu 22.04, use the isolated [Noetic mock environment](docs/NOETIC_MOCK.md)
to build and test `bot_mock` without robot hardware or a host Noetic installation.

Read these in order:

1. `docs/HANDOFF.md`
2. `ros1_bot/README.md`
3. `docs/ROSDEP_DEPENDENCIES.md`
4. `docs/OFFLINE_DEVELOPMENT.md`
5. `docs/SERVER_PROTOCOL.md`

## Current Notes

- Default navigation uses wheel odometry directly.
- IMU EKF fusion exists but is optional because the first live test caused DWA planning failure.
- Current map and RViz config are saved under `pc_runtime_assets/`.
