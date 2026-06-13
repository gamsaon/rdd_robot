cmake_minimum_required(VERSION 3.0.2)
project(bot_task)

find_package(catkin REQUIRED COMPONENTS
  actionlib
  actionlib_msgs
  geometry_msgs
  message_generation
  roscpp
  rospy
  std_msgs
)
# file(GLOB SRC_DIR
# 	# "scripts/*.py"
# )

# file(GLOB ACTS_DIR
# 	# "actions/*.py"
# )

# catkin_python_setup()

# generate_messages(
#   DEPENDENCIES
#   geometry_msgs
#   actionlib
#   actionlib_msgs
# )

catkin_package(
  # CATKIN_DEPENDS roscpp rospy std_msgs
)

include_directories(
# include
  ${catkin_INCLUDE_DIRS}
)

# install(DIRECTORY action actions launch msg scripts srv config
#    DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
#    USE_SOURCE_PERMISSIONS
# )

# install(PROGRAMS
#    DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
# )


# catkin_install_python(PROGRAMS 
#   ${SRC_DIR}
#   ${ACTS_DIR}  
#   DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
# )
