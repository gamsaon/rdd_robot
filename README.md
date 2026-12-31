# RDD 실내 배송로봇 · ROS Noetic

<p align="center">
  <img src="docs/media/card_rdd_detail.png" width="680" alt="RDD 실물의 전면 컨베이어와 볼스크루·경사 받침판으로 구성된 하차 기구 CAD"><br>
  <em>컨베이어로 상자를 받아 리프트를 내리면, 경사 받침판을 따라 상자가 바닥으로 내려갑니다.</em>
</p>

RING DING DONG(RDD)은 상자를 싣고 목적지까지 이동해 바닥에 내려놓는 실내 배송로봇입니다. 이 저장소에는 팀이 로봇 PC에서 사용한 ROS Noetic 코드와 장비 없이 통신 흐름을 확인할 수 있는 모의 노드가 있습니다.

저는 차체와 상하차 기구, 전장을 설계하고 조립했습니다. 센서와 모터를 하나씩 시험한 뒤 I/O 보드와 주고받을 패킷을 정하고 Python으로 상하차 순서를 제어했습니다. 주행을 맡은 팀원과는 [URDF](ros1_bot/bot_description/urdf/robot.urdf)의 좌표계(TF)를 실제 센서 장착 위치와 대조했습니다. 팀 시연에서는 상자 한 개를 싣고 출발해 목적지에서 하차한 뒤 출발점으로 복귀했습니다.

## 구동 드라이버와 I/O 보드

바퀴를 움직이는 명령과 상하차 상태를 주고받는 신호는 서로 다른 직렬 포트를 씁니다.

| PC 연결 대상 | 통신 방식 | 장치 경로 | 코드에서 확인할 부분 |
| --- | --- | --- | --- |
| 주행 모터 드라이버 | RS-485 · 57600 baud | `/dev/RS485_MD` | [포트 설정](ros1_bot/md/src/md_robot_node/com.cpp#L29-L37) · [통신 속도](ros1_bot/md/src/md_robot_node/main.cpp#L462) |
| MSB I/O 보드 | RS-232 · 115200 baud | `/dev/RS232_MSB_Comm` | [직렬 포트와 상태 코드](ros1_bot/bot_device/src/rs232_goal_test.py#L30-L46) · [송수신 함수](ros1_bot/bot_device/src/rs232_goal_test.py#L66-L90) |

실물 보드의 I/O는 **입력 7점, 출력 11점**으로 정했습니다. 입력은 비상정지 버튼 1점, 상하차부의 상자 감지 4점, 리프트 상·하단 감지 2점입니다. 출력은 컨베이어 릴레이 1점, 리프트 3점, 스피커 4점, 상태등 3점입니다.

PC는 상차·이동·하차처럼 필요한 상태를 1바이트로 보냅니다. [보드 응답을 읽는 코드](ros1_bot/bot_device/src/rddBot.py#L198-L221)는 첫 바이트를 상태, 두 번째 바이트를 오류로 해석합니다.

## 장비 없이 확인할 수 있는 범위

[모의 MSB 노드](ros1_bot/bot_mock/scripts/mock_serial_msb.py#L22-L44)는 가상 직렬 포트에서 받은 상태를 그대로 돌려주고 오류를 0으로 둡니다. 예를 들어 상차 명령 `[3]`에 대한 응답은 `[3, 0]`입니다. 이 예제로 확인하는 범위는 패킷 형식과 송수신 순서입니다. 상자가 실제로 실렸는지는 실물의 센서 입력으로 확인했습니다.

Ubuntu 22.04에서는 [Noetic 모의 환경 안내](docs/NOETIC_MOCK.md)에 따라 Docker 안에서 [bot_mock](ros1_bot/bot_mock)만 빌드해 센서 토픽과 TF, 모의 MSB 응답을 확인할 수 있습니다. 실물 장치를 기동하는 `bot.sh`와 `start.launch`는 이 절차에서 사용하지 않습니다.

## 작업 환경과 관련 자료

- [로봇 PC 구성](docs/HANDOFF.md) · [ROS 1 패키지](ros1_bot/README.md) · [의존성](docs/ROSDEP_DEPENDENCIES.md)
- [오프라인 개발](docs/OFFLINE_DEVELOPMENT.md) · [서버와 보드의 통신 규약](docs/SERVER_PROTOCOL.md)
- [실행 설정](pc_runtime_assets/)에는 실행 스크립트, 지도, RViz 설정, 장치 이름 규칙과 rosbag 기록이 있습니다. 기본 주행 설정은 휠 오도메트리를 사용합니다. IMU 융합은 초기 실물 시험에서 DWA 경로 계획에 실패해 선택 사항으로 두었습니다.
- [RDD_ros1](https://github.com/gamsaon/RDD_ros1)은 초기 ROS 1 패키지와 설치 기록, [RDD_ros2](https://github.com/gamsaon/RDD_ros2)는 ROS 2 모델과 Gazebo 주행 설정을 담고 있습니다. 이 저장소의 `Doro_mobile_packet`과 `dobby_*`는 이전 ROS 2 작업을 참고하기 위해 남겼습니다.
