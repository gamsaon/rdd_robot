#!/usr/bin/env python3

import math

import rospy
import tf
from geometry_msgs.msg import Quaternion, TransformStamped
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu, LaserScan


def make_quaternion(yaw):
    quat = tf.transformations.quaternion_from_euler(0.0, 0.0, yaw)
    return Quaternion(*quat)


def main():
    rospy.init_node("mock_navigation_inputs")

    scan_pub = rospy.Publisher("/scan", LaserScan, queue_size=1)
    odom_pub = rospy.Publisher("/odom", Odometry, queue_size=1)
    imu_pub = rospy.Publisher("/imu/data", Imu, queue_size=1)
    broadcaster = tf.TransformBroadcaster()

    rate = rospy.Rate(30)
    yaw = 0.0

    while not rospy.is_shutdown():
        now = rospy.Time.now()

        scan = LaserScan()
        scan.header.stamp = now
        scan.header.frame_id = "laser_frame"
        scan.angle_min = -math.pi
        scan.angle_max = math.pi
        scan.angle_increment = math.radians(1.0)
        scan.time_increment = 0.0
        scan.scan_time = 1.0 / 10.0
        scan.range_min = 0.12
        scan.range_max = 12.0
        count = int((scan.angle_max - scan.angle_min) / scan.angle_increment) + 1
        scan.ranges = [6.0] * count

        odom = Odometry()
        odom.header.stamp = now
        odom.header.frame_id = "odom"
        odom.child_frame_id = "base_footprint"
        odom.pose.pose.orientation = make_quaternion(yaw)
        odom.pose.covariance[0] = 0.05
        odom.pose.covariance[7] = 0.05
        odom.pose.covariance[35] = 0.1

        imu = Imu()
        imu.header.stamp = now
        imu.header.frame_id = "imu_link"
        imu.orientation = make_quaternion(yaw)
        imu.angular_velocity.z = 0.0
        imu.linear_acceleration.z = 9.80665

        scan_pub.publish(scan)
        odom_pub.publish(odom)
        imu_pub.publish(imu)

        broadcaster.sendTransform((0.0, 0.0, 0.0), tf.transformations.quaternion_from_euler(0.0, 0.0, yaw), now, "base_footprint", "odom")
        broadcaster.sendTransform((0.20, 0.0, 0.20), tf.transformations.quaternion_from_euler(0.0, 0.0, 0.0), now, "laser_frame", "base_footprint")
        broadcaster.sendTransform((0.10, 0.0, 0.05), tf.transformations.quaternion_from_euler(0.0, 0.0, 0.0), now, "imu_link", "base_footprint")

        rate.sleep()


if __name__ == "__main__":
    main()
