FROM ros:noetic-ros-base-focal@sha256:72b8bc59035dc0a5b8e07aae28c16caa84192971d72d207c72ed734fb1d5e97d

RUN apt-get update && apt-get install -y --no-install-recommends \
    ros-noetic-geometry-msgs \
    ros-noetic-nav-msgs \
    ros-noetic-rospy \
    ros-noetic-sensor-msgs \
    ros-noetic-std-msgs \
    ros-noetic-tf \
    && rm -rf /var/lib/apt/lists/*

COPY entrypoint.sh /usr/local/bin/rdd-mock-entrypoint
COPY smoke_test.py /usr/local/lib/rdd_mock_smoke_test.py
RUN chmod 0755 /usr/local/bin/rdd-mock-entrypoint

ENV ROS_MASTER_URI=http://127.0.0.1:11311 \
    ROS_IP=127.0.0.1 \
    ROS_HOME=/tmp/rdd-ros \
    PYTHONDONTWRITEBYTECODE=1

ENTRYPOINT ["/usr/local/bin/rdd-mock-entrypoint"]
CMD ["test"]
