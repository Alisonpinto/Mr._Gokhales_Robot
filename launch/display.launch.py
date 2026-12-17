"""Show the robotic arm in RViz2 with a slider window for every joint.

    ros2 launch robotic_arm_description display.launch.py
    ros2 launch robotic_arm_description display.launch.py gui:=false   # no slider window

Starts:
  1. robot_state_publisher      - reads the URDF (expanded from the xacro) and publishes TF for every link
  2. joint_state_publisher_gui  - slider window that publishes /joint_states
                                  (mimic joints of the gripper follow joint_6 automatically)
  3. rviz2                      - with rviz/robotic_arm.rviz (fixed frame: base_link)
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare("robotic_arm_description")

    model_arg = DeclareLaunchArgument(
        "model",
        default_value=PathJoinSubstitution([pkg_share, "urdf", "robotic_arm.urdf.xacro"]),
        description="Absolute path to the robot xacro / URDF file",
    )
    gui_arg = DeclareLaunchArgument(
        "gui", default_value="true", description="Start joint_state_publisher_gui (sliders)"
    )
    rviz_arg = DeclareLaunchArgument(
        "rviz_config",
        default_value=PathJoinSubstitution([pkg_share, "rviz", "robotic_arm.rviz"]),
        description="Absolute path to the RViz2 config file",
    )

    # xacro -> URDF string (the space after 'xacro' matters)
    robot_description = ParameterValue(
        Command(["xacro ", LaunchConfiguration("model")]), value_type=str
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[{"robot_description": robot_description}],
    )

    joint_state_publisher_gui = Node(
        package="joint_state_publisher_gui",
        executable="joint_state_publisher_gui",
        output="screen",
        condition=IfCondition(LaunchConfiguration("gui")),
    )

    joint_state_publisher = Node(
        package="joint_state_publisher",
        executable="joint_state_publisher",
        output="screen",
        condition=UnlessCondition(LaunchConfiguration("gui")),
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        output="screen",
        arguments=["-d", LaunchConfiguration("rviz_config")],
    )

    return LaunchDescription([
        model_arg,
        gui_arg,
        rviz_arg,
        robot_state_publisher,
        joint_state_publisher_gui,
        joint_state_publisher,
        rviz,
    ])
