cmake_minimum_required(VERSION 3.8)
project(robotic_arm_description)

find_package(ament_cmake REQUIRED)

# Nothing to compile: just install the robot description files so that
# package://robotic_arm_description/... paths and the launch file can find them.
install(
  DIRECTORY urdf meshes launch rviz config
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
