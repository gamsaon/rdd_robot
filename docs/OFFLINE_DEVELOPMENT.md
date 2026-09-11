# Offline Development

This repository includes enough runtime assets to develop without the physical robot.

For Ubuntu 22.04, start with [NOETIC_MOCK.md](NOETIC_MOCK.md). It provides a
container for the mock package with no host device access or external networking.

## Useful Assets

- ROS1 source: `ros1_bot/`
- Bringup script snapshot: `pc_runtime_assets/bot.sh`
- RViz config: `pc_runtime_assets/rdd_slam_map.rviz`
- Current map: `pc_runtime_assets/ROS_DB/map/`
- Udev rules: `pc_runtime_assets/udev/99-rdd-robot.rules`

## Mock Navigation Inputs

Start fake `/scan`, `/odom`, `/imu/data`, and TF:

```bash
roslaunch bot_mock mock_navigation.launch
```

This is useful for testing UI, topic connections, launch files, and non-hardware logic.

## Fake Arduino/MSB

Run:

```bash
rosrun bot_mock mock_serial_msb.py
```

It creates a pseudo serial port and prints its path, for example:

```text
Mock MSB serial ready on /dev/pts/5
```

On a development PC you can point code at that path, or temporarily create the same device name used by the robot:

```bash
sudo ln -sf /dev/pts/5 /dev/RS232_MSB_Comm
```

The mock accepts one state byte and responds with two bytes:

```text
[same_state][0]
```

## Fake Delivery Server Client

`rddBot.py` acts as a TCP server. Use this helper as a fake external server/client:

```bash
rosrun bot_mock fake_delivery_server.py --host 192.168.10.40 --port 40000
```

For localhost tests, change `tcpInfo.serverIP` in `rddBot.py` or run the helper against the address used by the robot process.

## Rosbag Workflow

Record on the real robot:

```bash
mkdir -p ~/bags
rosbag record -O ~/bags/rdd_nav_sample.bag /scan /odom /tf /tf_static /imu/data /cmd_vel /map /amcl_pose
```

Play on a development PC:

```bash
rosbag play --clock ~/bags/rdd_nav_sample.bag
```

Set simulated time when replaying:

```bash
rosparam set use_sim_time true
```

No real rosbag is committed yet because ROS master was not running when this handoff package was prepared.
