# RDD 실내 배송로봇

<img src="https://raw.githubusercontent.com/gamsaon/gamsaon/main/media/rdd_robot.png" alt="완성한 실내 배송로봇" width="300"> <img src="https://raw.githubusercontent.com/gamsaon/gamsaon/main/media/rdd_unload.png" alt="상자를 바닥으로 내리는 시연" width="245">

상자를 싣고 움직인 뒤 바닥에 내려놓는 로봇을 만들었습니다. 저는 차체와 컨베이어·볼스크루 리프트부터 설계했고, 모터와 배터리 선정, 가공 발주, 조립, 배선과 시험까지 맡았습니다. RS-485 I/O 패킷과 동작 순서를 Python으로 만들었고, 자율주행을 맡은 팀원과 TF를 맞춰 적재·출발·하차·복귀를 시연했습니다.

<img src="https://raw.githubusercontent.com/gamsaon/gamsaon/main/media/rdd_lift_cad.png" alt="컨베이어와 연결하는 볼스크루 리프트 설계" width="520">

이 저장소에는 당시 로봇 PC에서 쓴 ROS Noetic 환경과 장비 없이 써 볼 수 있는 모의 노드가 들어 있습니다. RDD를 처음 보는 분은 여기서 시작하면 됩니다.

- [RDD_ros1](https://github.com/gamsaon/RDD_ros1)에서 초기 ROS 1 패키지와 설치 기록을 볼 수 있습니다.
- [RDD_ros2](https://github.com/gamsaon/RDD_ros2)에는 ROS 2로 만든 모델과 Gazebo 시뮬레이션이 들어 있습니다.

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
