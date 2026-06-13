# cmake_minimum_required(VERSION 2.8.3)
cmake_minimum_required(VERSION 3.0.2)
project(odom_pub)

include(CheckIncludeFile)
include(CheckSymbolExists)

if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 11)
endif()

find_package(catkin REQUIRED COMPONENTS
    geometry_msgs
    nav_msgs 
    roscpp
    rospy
    sensor_msgs
    std_msgs
    tf 
    tf2_ros
    rosconsole
    cmake_modules
)

###################################
## catkin specific configuration ##
###################################
catkin_package(
    CATKIN_DEPENDS
      roscpp
      rosconsole
      cmake_modules
      tf
      geometry_msgs
      nav_msgs
      std_msgs
      sensor_msgs
      tf2_ros
      rospy
)


include_directories(
  ${catkin_INCLUDE_DIRS}
)

add_executable(odom_pub
  src/odom_pub.cpp
)

# Linking
target_link_libraries(odom_pub ${catkin_LIBRARIES} )

install(TARGETS odom_pub
  ARCHIVE DESTINATION ${CATKIN_PACKAGE_LIB_DESTINATION}
  LIBRARY DESTINATION ${CATKIN_PACKAGE_LIB_DESTINATION}
  RUNTIME DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
install(DIRECTORY launch
	DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)
