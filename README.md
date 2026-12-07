# RDD · ROS Noetic 작업 환경

RDD에서 제가 맡은 소프트웨어는 RS-485 I/O였습니다. 센서 상태를 요청하고 모터에 명령을 보내는 패킷을 정한 뒤, Python으로 상하차 동작 순서를 만들었습니다. 센서·모터가 따로 응답하는 걸 확인하고 팀원의 자율주행 코드와 연결했습니다. 통합 중에는 센서와 차체의 좌표계(TF)를 같이 대조해 맞췄습니다.

여기는 팀이 로봇 PC에서 쓴 ROS Noetic 작업 환경입니다. 장비 없이 메시지와 응답 흐름을 확인하려면 [bot_mock](ros1_bot/bot_mock)과 [NOETIC_MOCK.md](docs/NOETIC_MOCK.md)부터 보면 됩니다.

- [RDD_ros1](https://github.com/gamsaon/RDD_ros1)에서 초기 ROS 1 패키지와 설치 기록을 볼 수 있습니다.
- [RDD_ros2](https://github.com/gamsaon/RDD_ros2)에는 ROS 2 모델과 Gazebo 주행 설정이 있습니다.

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
