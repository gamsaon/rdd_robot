# Rosbag Samples

Place real robot rosbag samples here.

Recommended recording command on the robot:

```bash
rosbag record -O rdd_nav_sample.bag /scan /odom /tf /tf_static /imu/data /cmd_vel /map /amcl_pose
```

No bag is committed yet because ROS master was not running when the repository was prepared.
