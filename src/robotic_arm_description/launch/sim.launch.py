"""Unified Gazebo Sim + ROS 2 launch file for robotic_arm_description."""

import os

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    IncludeLaunchDescription,
    RegisterEventHandler,
    SetEnvironmentVariable,
)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    Command,
    EnvironmentVariable,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare("robotic_arm_description")

    use_rviz_arg = DeclareLaunchArgument(
        "use_rviz",
        default_value="false",
        description="Whether to launch RViz2",
    )

    gz_resource_path = SetEnvironmentVariable(
        name="GZ_SIM_RESOURCE_PATH",
        value=[
            EnvironmentVariable("GZ_SIM_RESOURCE_PATH", default_value=""),
            os.pathsep,
            PathJoinSubstitution([pkg_share, ".."]),
        ],
    )

    robot_description = ParameterValue(
        Command(
            [
                "xacro ",
                PathJoinSubstitution([pkg_share, "urdf", "robotic_arm.urdf.xacro"]),
            ]
        ),
        value_type=str,
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare("ros_gz_sim"), "launch", "gz_sim.launch.py"]
            )
        ),
        launch_arguments={
            "gz_args": [
                '"',
                PathJoinSubstitution([pkg_share, "worlds", "arm_world.sdf"]),
                '" -r',
            ],
            "on_exit_shutdown": "true",
        }.items(),
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[
            {
                "robot_description": robot_description,
                "use_sim_time": True,
            }
        ],
    )

    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=[
            "-world",
            "arm_world",
            "-topic",
            "/robot_description",
            "-name",
            "robotic_arm",
            "-x",
            "0.2",
            "-y",
            "0.0",
            "-z",
            "1.025",
        ],
    )

    gripper_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="gripper_bridge",
        parameters=[
            {
                "config_file": PathJoinSubstitution(
                    [pkg_share, "config", "gripper_bridge.yaml"]
                ),
                "use_sim_time": True,
            }
        ],
        output="screen",
    )

    gripper_mimic_bridge = ExecuteProcess(
        cmd=[
            "python3",
            PathJoinSubstitution(
                [pkg_share, "scripts", "gripper_mimic_bridge.py"]
            ),
        ],
        output="screen",
    )

    rviz2 = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        arguments=[
            "-d",
            PathJoinSubstitution([pkg_share, "rviz", "robotic_arm.rviz"]),
        ],
        parameters=[{"use_sim_time": True}],
        condition=IfCondition(LaunchConfiguration("use_rviz")),
        output="screen",
    )

    start_after_spawn = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_robot,
            on_exit=[gripper_bridge, gripper_mimic_bridge, rviz2],
        )
    )

    return LaunchDescription(
        [
            use_rviz_arg,
            gz_resource_path,
            gazebo,
            robot_state_publisher,
            spawn_robot,
            start_after_spawn,
        ]
    )
