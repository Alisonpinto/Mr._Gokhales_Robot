cmake_minimum_required(VERSION 3.8)
project(robotic_arm_description)

find_package(ament_cmake REQUIRED)

# Nothing to compile: just install the robot description files so that
# package://robotic_arm_description/... paths and the launch file can find them.
# Install robot description and simulation files
install(
  DIRECTORY urdf meshes launch rviz config gazebo 
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
