cmake_minimum_required(VERSION 3.0.2)
project(bot_localization)

find_package(catkin REQUIRED
    rospy
    sensor_msgs
)

catkin_package(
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

install(DIRECTORY launch
    DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)

catkin_install_python(PROGRAMS 
	${SRC_DIR}
 	DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)