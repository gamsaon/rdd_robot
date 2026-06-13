import rospy
from sensor_msgs.msg import LaserScan
import math

class LaserScanFilter():
    def __init__(self):
        self.sub = rospy.Subscriber('/scan', LaserScan, self.scan_cb)
        self.pub = rospy.Publisher('/filtered_scan', LaserScan, queue_size=10)

    def scan_cb(self, msg):
        filtered_ranges = []
        filtered_angles = []
        
        # randian
        min_angle_range1 = -3.14  # -180
        # max_angle_range1 = -1.74  # -100
        # min_angle_range2 = 1.74    # 100
        max_angle_range1 = -1.5708 # -90
        min_angle_range2 = 1.5708   # 90

        max_angle_range2 = 3.14    # 180

        for i, angle in enumerate(msg.angle_min + msg.angle_increment * i for i in range(len(msg.ranges))):
            if (min_angle_range1 <= angle <= max_angle_range1) or (min_angle_range2 <= angle <= max_angle_range2):
                filtered_ranges.append(msg.ranges[i])
                filtered_angles.append(angle)

        filtered_scan = LaserScan()
        filtered_scan.header = msg.header
        filtered_scan.angle_min = min_angle_range1
        filtered_scan.angle_max = max_angle_range2
        filtered_scan.angle_increment = msg.angle_increment
        filtered_scan.time_increment = msg.time_increment
        filtered_scan.range_min = msg.range_min
        filtered_scan.range_max = msg.range_max
        filtered_scan.ranges = filtered_ranges
        filtered_scan.intensities = []

        self.pub.publish(filtered_scan)

if __name__=="__main__":
    rospy.init_node('laser_scan_filter')
    lsf = LaserScanFilter()
    rospy.spin()
