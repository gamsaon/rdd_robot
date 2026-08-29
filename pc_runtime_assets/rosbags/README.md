# Rosbag Samples

Real robot rosbag samples live here when they are small enough to commit.

Committed sample:

- `rdd_nav_sample_20260829_153527.bag`: 19.5 second navigation/sensor sample recorded on the robot PC.

Recommended recording command on the robot:

```bash
rosbag record -O rdd_nav_sample.bag /scan /odom /tf /tf_static /imu/data /cmd_vel /map /amcl_pose
```

Large bags should stay out of Git or be uploaded to external storage.
