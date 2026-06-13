#!/usr/bin/env python3

import rospy
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool
from geometry_msgs.msg import Twist

class LidarSafety():
    def __init__(self):
        rospy.logwarn("Lidar Safety Initialized")

        self.pubs = {}
        self.pubs['lidar_safety'] = rospy.Publisher('/lidar_safety', Bool, queue_size=1)

        self.subs = []
        self.subs.append(rospy.Subscriber('/scan', LaserScan, self.scan_cb))

    def __del__(self):
        for pub in self.pubs.values():
            pub.unregister()
        for sub in self.subs:
            sub.unregister()

    def scan_cb(self, data):
        for distance in data.ranges:
            if distance <= 0.05:  # [m]
                self.pubs['lidar_safety'].publish(True)
                rospy.loginfo("[Lidar Safety] Some obstacles detected within 5cm. Robot will be stopped")
                return
        self.pubs['lidar_safety'].publish(False)

if __name__ == '__main__':
    try:
        rospy.init_node("lidar_safety")
        lidar_safety = LidarSafety()
        rospy.spin()
    except Exception as e:
        rospy.logwarn("[Lidar Safety] %s"%e)
