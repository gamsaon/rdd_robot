# Ubuntu 22.04에서 RDD mock 개발

현재 RDD 로봇 코드는 `ros1_bot/`의 ROS Noetic / Ubuntu 20.04용 코드입니다.
이 노트북의 ROS 2 Humble 환경과 분리하여 공식 `ros:noetic-ros-base-focal`
이미지 안에서 `bot_mock`만 빌드합니다. Docker가 설치되어 있고 현재 사용자가
Docker 명령을 실행할 수 있어야 합니다.

저장소 루트에서 처음 한 번 이미지를 준비합니다.

```bash
bash tools/noetic_mock.sh build
```

현재 소스를 빌드하고 센서 토픽·TF·가짜 MSB 응답을 검사합니다.

```bash
bash tools/noetic_mock.sh test
```

센서 mock을 계속 실행하려면 `bash tools/noetic_mock.sh mock`을 사용하고,
종료할 때 `Ctrl+C`를 누릅니다. 준비된 셸은 `bash tools/noetic_mock.sh shell`로
열 수 있습니다. 셸 안에서는 `roscore`, `roslaunch bot_mock mock_navigation.launch`,
`rostopic` 등 Noetic 도구를 사용할 수 있습니다.

호스트에서 `ros1_bot/bot_mock` 파일을 편집하고 `test`를 다시 실행하면 됩니다.
소스는 읽기 전용으로 연결하고 호스트의 UID/GID로 실행합니다. 빌드 결과와
로그는 컨테이너의 임시 폴더에 생성되어 종료 시 사라집니다. 호스트 소스에
root 소유 파일이 만들어지지 않습니다. 이미지 의존성이나 검증 스크립트를
수정했을 때만 `build`를 다시 실행합니다.

## 준비 상태 — 2026-09-12

- 이 노트북의 Docker 28.1.1 / x86_64에서 이미지 빌드를 완료했습니다.
- 베이스 이미지 digest는 Dockerfile에 고정되어 있습니다.
- 셸 스크립트와 Python 검증 스크립트의 구문 검사를 통과했습니다.
- `test`는 아직 실행하지 않았습니다.
  따라서 컨테이너 안의 catkin 빌드, 센서 토픽·TF·가짜 직렬 통신은 미검증입니다.

## 실행 범위

컨테이너는 외부 네트워크, 호스트 장치, Docker 소켓에 연결하지 않습니다.
`roscore`와 센서 mock은 같은 컨테이너의 루프백으로 통신합니다. 터미널을
두 개 따로 실행하면 서로 다른 컨테이너이므로 ROS master를 공유하지 않습니다.
호스트 RViz 연결이나 실제 로봇 실행은 이 환경의 범위에 포함되지 않습니다.

전체 `ros1_bot` 빌드에는 추가 navigation·Cartographer 의존성과 외부
`ydlidar_sdk`가 필요합니다. `bot.sh`와 `bot_bringup/start.launch`는 하드웨어를
시작하므로 이 mock 환경에서는 실행하지 않습니다. `RDD_ros1` 저장소의
동일한 `bot_*` 패키지를 이 작업공간에 함께 추가하지 않습니다.

Noetic의 공식 지원 기간은 2025년 5월에 끝났습니다. 이 컨테이너는 기존 코드
개발을 위한 재현 환경입니다. [ROS 지원 플랫폼](https://raw.githubusercontent.com/ros-infrastructure/rep/master/rep-0003.rst),
[공식 Noetic 이미지 정의](https://github.com/osrf/docker_images/blob/master/ros/noetic/ubuntu/focal/ros-base/Dockerfile)
