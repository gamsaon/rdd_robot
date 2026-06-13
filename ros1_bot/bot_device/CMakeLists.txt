cmake_minimum_required(VERSION 3.0.2)
project(bot_device)

find_package(catkin REQUIRED COMPONENTS
  nav_msgs
  roscpp
  rospy
  std_msgs
  tf
  bot_msgs
  # md
)

generate_messages(
  DEPENDENCIES
  bot_msgs
  # md
)

catkin_package(
#  INCLUDE_DIRS include
#  LIBRARIES bot_device
  CATKIN_DEPENDS nav_msgs roscpp rospy std_msgs tf bot_msgs
  # CATKIN_DEPENDS nav_msgs roscpp rospy std_msgs tf bot_msgs md
#  DEPENDS system_lib
)

include_directories(
# include
  ${catkin_INCLUDE_DIRS}
)

file(GLOB SRC_DIR
	"src/*.py"
)

install(PROGRAMS
    DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

catkin_install_python(PROGRAMS 
	${SRC_DIR}
 	DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)