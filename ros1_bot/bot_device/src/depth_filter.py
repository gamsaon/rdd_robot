#!/usr/bin/env python3
"""
"""
from __future__ import print_function
import cv2
import numpy as np
import rospy
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
from skimage import morphology


class SubThenFilter:
    def __init__(self):
        self.cam_prefix = rospy.get_param("~cam_prefix",'cam_1')
        self.sub = rospy.Subscriber("%s/depth/image_rect_raw"%self.cam_prefix, Image, self.image_callback, queue_size=1)
        self.pub = rospy.Publisher("%s/depth_filtered"%self.cam_prefix, Image, queue_size=1)
        self.bridge = CvBridge()
        self.median_blur_size = 5
        self.use_filter = True


    def image_callback(self, data):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(data,"passthrough")
        except CvBridgeError as e:
            print(e)

        cv_image = np.nan_to_num(cv_image)
        if self.use_filter:
            #cv_image = cv2.medianBlur(cv_image, self.median_blur_size)
	    cv_image = morphology.remove_small_objects(cv_image, min_size=15, connectivity=2)

        try:
            msg = self.bridge.cv2_to_imgmsg(cv_image, "passthrough")
            data.data = msg.data
            self.pub.publish(data)
        except CvBridgeError as e:
            print(e)


if __name__ == "__main__":
    rospy.init_node("depth_filter", anonymous=True)
    sf = SubThenFilter()
    try:
        rospy.spin()
    except KeyboardInterrupt:
        print("shutting down")
cv2.destroyAllWindows()
