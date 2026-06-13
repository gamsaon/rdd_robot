# cmake_minimum_required(VERSION 2.8.3)
# project(md)

# ## Compile as C++11, supported in ROS Kinetic and newer
# add_compile_options(-std=c++11)

# ## Find catkin macros and libraries
# ## if COMPONENTS list like find_package(catkin REQUIRED COMPONENTS xyz)
# ## is used, also find other catkin packages
# find_package(catkin REQUIRED COMPONENTS
#   serial
#   message_generation
#   rosconsole
#   roscpp
#   sensor_msgs
#   std_msgs
#   geometry_msgs
#   tf
#   nav_msgs
#   rospy
# )

# ## Generate messages in the 'msg' folder
#  add_message_files(
#    FILES
#    md_robot_msg1.msg
#    md_robot_msg2.msg
#  )


# ## Generate added messages and services with any dependencies listed here
#  generate_messages(
#   DEPENDENCIES
#   sensor_msgs
#   std_msgs
#   geometry_msgs
# )


# catkin_package(
# #  INCLUDE_DIRS include
# #  LIBRARIES md
# #  CATKIN_DEPENDS serial rosconsole roscpp sensor_msgs std_msgs geometry_msgs tf
#  CATKIN_DEPENDS message_runtime serial rosconsole roscpp sensor_msgs std_msgs geometry_msgs tf
#  )

# ###########
# ## Build ##
# ###########

# ## Specify additional locations of header files
# ## Your package locations should be listed before other locations
# include_directories(
#  include
#  ${catkin_INCLUDE_DIRS}
# )

# ## Declare a C++ library
#  add_executable(md_robot_node src/md_robot_node/main.cpp src/md_robot_node/com.cpp src/md_robot_node/robot.cpp)
#  add_dependencies(md_robot_node ${${PROJECT_NAME}_EXPORTED_TARGETS} ${catkin_EXPORTED_TARGETS})
#  target_link_libraries(md_robot_node
#    ${catkin_LIBRARIES}
#  ) 

# install(TARGETS md_robot_node
#   ARCHIVE DESTINATION ${CATKIN_PACKAGE_LIB_DESTINATION}
#   LIBRARY DESTINATION ${CATKIN_PACKAGE_LIB_DESTINATION}
#   RUNTIME DESTINATION ${CATKIN_GLOBAL_BIN_DESTINATION}
# )

# install(DIRECTORY include/${PROJECT_NAME}
#   DESTINATION ${CATKIN_PACKAGE_INCLUDE_DESTINATION}
#   FILES_MATCHING PATTERN "*.h"
# )

# install(DIRECTORY launch
#   DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
# )

cmake_minimum_required(VERSION 2.8.3)
project(md)

add_compile_options(-std=c++11)

find_package(catkin REQUIRED COMPONENTS
  roscpp
  rospy
  std_msgs
  serial
  message_generation
  rosconsole
  sensor_msgs
  geometry_msgs
  tf
  nav_msgs
)

add_message_files(
  FILES
  md_robot_msg1.msg
  md_robot_msg2.msg
  Pose.msg
)

generate_messages(
  DEPENDENCIES
  std_msgs
  sensor_msgs
  geometry_msgs
)

catkin_package(
  CATKIN_DEPENDS message_runtime roscpp rospy std_msgs serial rosconsole sensor_msgs geometry_msgs tf
)

include_directories(
  include
  ${catkin_INCLUDE_DIRS}
)

add_executable(md_robot_node src/md_robot_node/main.cpp src/md_robot_node/com.cpp src/md_robot_node/robot.cpp)

add_dependencies(md_robot_node ${${PROJECT_NAME}_EXPORTED_TARGETS} ${catkin_EXPORTED_TARGETS})

target_link_libraries(md_robot_node
  ${catkin_LIBRARIES}
)

install(TARGETS md_robot_node
  ARCHIVE DESTINATION ${CATKIN_PACKAGE_LIB_DESTINATION}
  LIBRARY DESTINATION ${CATKIN_PACKAGE_LIB_DESTINATION}
  RUNTIME DESTINATION ${CATKIN_GLOBAL_BIN_DESTINATION}
)

install(DIRECTORY include/${PROJECT_NAME}
  DESTINATION ${CATKIN_PACKAGE_INCLUDE_DESTINATION}
  FILES_MATCHING PATTERN "*.h"
)

install(DIRECTORY launch
  DESTINATION ${CATKIN_PACKAGE_SHARE_DESTINATION}
)
