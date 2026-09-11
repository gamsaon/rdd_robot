#!/usr/bin/env python3
"""Exercise the existing ROS and pseudo-serial mocks inside one container."""

import json
import math
import os
from pathlib import Path
import select
import signal
import subprocess
import time
import tty

import rosgraph
import rospy
import tf
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu, LaserScan


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def stop(process):
    if process.poll() is None:
        os.killpg(process.pid, signal.SIGINT)
        try:
            process.wait(timeout=8)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=5)


def main():
    processes = []
    log_files = []
    serial_fd = None
    try:
        for name, command in (
            ("roscore", ["roscore"]),
            ("navigation", ["roslaunch", "bot_mock", "mock_navigation.launch"]),
        ):
            if name == "navigation":
                deadline = time.monotonic() + 20
                while time.monotonic() < deadline:
                    try:
                        rosgraph.Master("/rdd_mock_smoke").getPid()
                        break
                    except OSError:
                        time.sleep(0.1)
                else:
                    raise RuntimeError("roscore did not become ready")
            log_path = Path("/tmp") / ("rdd-" + name + ".log")
            log_file = log_path.open("w")
            log_files.append((log_path, log_file))
            processes.append(subprocess.Popen(
                command, stdout=log_file, stderr=subprocess.STDOUT,
                start_new_session=True,
            ))

        rospy.init_node("rdd_mock_smoke", anonymous=True, disable_signals=True)
        scan = rospy.wait_for_message("/scan", LaserScan, timeout=15)
        odom = rospy.wait_for_message("/odom", Odometry, timeout=15)
        imu = rospy.wait_for_message("/imu/data", Imu, timeout=15)
        require(scan.header.frame_id == "laser_frame", "unexpected scan frame")
        require(len(scan.ranges) == 361, "unexpected laser sample count")
        require(all(math.isclose(x, 6.0) for x in scan.ranges), "unexpected mock ranges")
        require(odom.header.frame_id == "odom", "unexpected odometry frame")
        require(odom.child_frame_id == "base_footprint", "unexpected odometry child")
        require(imu.header.frame_id == "imu_link", "unexpected IMU frame")
        require(math.isclose(imu.linear_acceleration.z, 9.80665), "unexpected mock gravity")

        listener = tf.TransformListener()
        listener.waitForTransform("odom", "laser_frame", rospy.Time(0), rospy.Duration(10))
        position, _ = listener.lookupTransform("odom", "laser_frame", rospy.Time(0))
        require(all(math.isclose(a, b) for a, b in zip(position, (0.2, 0.0, 0.2))),
                "unexpected odom-to-laser transform")
        listener.waitForTransform("odom", "imu_link", rospy.Time(0), rospy.Duration(10))

        serial_process = subprocess.Popen(
            ["rosrun", "bot_mock", "mock_serial_msb.py"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            start_new_session=True,
        )
        processes.append(serial_process)
        ready, _, _ = select.select([serial_process.stdout], [], [], 10)
        require(bool(ready), "mock serial did not start")
        first_line = serial_process.stdout.readline().strip()
        require(first_line.startswith("Mock MSB serial ready on /dev/pts/"), first_line)
        serial_fd = os.open(first_line.rsplit(" ", 1)[-1], os.O_RDWR | os.O_NOCTTY)
        tty.setraw(serial_fd)
        os.write(serial_fd, bytes([3]))
        reply = b""
        deadline = time.monotonic() + 5
        while len(reply) < 2 and time.monotonic() < deadline:
            ready, _, _ = select.select([serial_fd], [], [], 0.5)
            if ready:
                reply += os.read(serial_fd, 2 - len(reply))
        require(reply == bytes([3, 0]), "unexpected mock MSB reply: {!r}".format(reply))

        print(json.dumps({
            "result": "PASS", "ros_distro": os.environ["ROS_DISTRO"],
            "uid": os.getuid(), "gid": os.getgid(),
            "topics": ["/scan", "/odom", "/imu/data"],
            "laser_samples": len(scan.ranges),
            "tf": ["odom -> laser_frame", "odom -> imu_link"],
            "mock_serial_reply": list(reply),
        }, sort_keys=True))
    except BaseException:
        for path, handle in log_files:
            handle.flush()
            print("Log: {}\n{}".format(path, path.read_text()[-8000:]), flush=True)
        raise
    finally:
        if serial_fd is not None:
            os.close(serial_fd)
        rospy.signal_shutdown("mock test complete")
        for process in reversed(processes):
            stop(process)
        for _, handle in log_files:
            handle.close()


if __name__ == "__main__":
    main()
