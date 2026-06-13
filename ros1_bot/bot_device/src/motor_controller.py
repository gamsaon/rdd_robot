#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import LaserScan
from std_msgs.msg import *
from bot_msgs.msg import MotorState
from md.msg import md_robot_msg1
from geometry_msgs.msg import Twist

class MotorController():
    def __init__(self):
        # self.feed_vel = 0
        self.feed_vel = Twist()
        self.wheel_radius = 0.065    # [m]
        self.wheel_distance = 0.375  # [m]

        self.rpm = Int16MultiArray()

        self.pubs = {}
        self.pubs['feed_vel'] = rospy.Publisher('feed_vel', Twist, queue_size=1)
        self.pubs['rpm'] = rospy.Publisher('rpm', Int16MultiArray, queue_size=1)

        self.subs = []
        self.subs.append(rospy.Subscriber('md_robot_message1', md_robot_msg1, self.md_robot_cb))

    def __del__(self):
        for pub in self.pubs.values():
            pub.unregister()
        for sub in self.subs:
            sub.unregister()

    def rpm2rad(self, rpm_vel):
        return rpm_vel*0.1047197551

    def md_robot_cb(self, msg):
        """ motor1: Left wheel, motor2: Right wheel
        linear: R+L, angluar R-L"""
        # self.feed_vel.linear.x = 0.333333333*0.5*self.wheel_radius*self.rpm2rad(msg.motor2_rpm+msg.motor1_rpm)
        # self.feed_vel.angular.z = 0.1*self.wheel_radius*self.rpm2rad(msg.motor2_rpm-msg.motor1_rpm)/self.wheel_distance
        # self.pubs['feed_vel'].publish(self.feed_vel)

        self.rpm.data = [msg.motor2_rpm, msg.motor1_rpm]
        self.pubs['rpm'].publish(self.rpm)


if __name__ == '__main__':
    try:
        rospy.init_node("motor_controller")
        motor_controller = MotorController()
        rospy.spin()
    except Exception as e:
        rospy.logwarn("[Motor Controller] %s"%e)
    

