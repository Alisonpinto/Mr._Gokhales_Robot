"""Launch the robotic arm in Gazebo Sim with ROS 2 control enabled."""

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    RegisterEventHandler,
)
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare("robotic_arm_description")

    model_arg = DeclareLaunchArgument(
        "model",
        default_value=PathJoinSubstitution(
            [pkg_share, "urdf", "robotic_arm.urdf.xacro"]
        ),
        description="Absolute path to the robot Xacro file",
    )
    world_arg = DeclareLaunchArgument(
        "world",
        default_value=PathJoinSubstitution(
            [pkg_share, "gazebo", "worlds", "robotic_arm_world.sdf"]
        ),
        description="Absolute path to the Gazebo world file",
    )
    world_name_arg = DeclareLaunchArgument(
        "world_name",
        default_value="robotic_arm_world",
        description="Gazebo world name used when spawning the robot",
    )

    robot_description = ParameterValue(
        Command(["xacro ", LaunchConfiguration("model")]), value_type=str
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution(
                [FindPackageShare("ros_gz_sim"), "launch", "gz_sim.launch.py"]
            )
        ),
        launch_arguments={
            "gz_args": ['"', LaunchConfiguration("world"), '" -r'],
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

    clock_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="clock_bridge",
        arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock"],
        output="screen",
    )

    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        parameters=[
            {
                "world": LaunchConfiguration("world_name"),
                "topic": "/robot_description",
                "name": "robotic_arm",
                "allow_renaming": False,
            }
        ],
    )

    joint_state_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager",
            "/controller_manager",
            "--controller-manager-timeout",
            "120",
        ],
        output="screen",
    )
    arm_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "arm_controller",
            "--controller-manager",
            "/controller_manager",
            "--controller-manager-timeout",
            "120",
            "--param-file",
            PathJoinSubstitution(
                [pkg_share, "gazebo", "config", "robot_controllers.yaml"]
            ),
        ],
        output="screen",
    )

    start_controllers_after_spawn = RegisterEventHandler(
        OnProcessExit(
            target_action=spawn_robot,
            on_exit=[joint_state_spawner, arm_controller_spawner],
        )
    )

    return LaunchDescription(
        [
            model_arg,
            world_arg,
            world_name_arg,
            gazebo,
            robot_state_publisher,
            clock_bridge,
            start_controllers_after_spawn,
            spawn_robot,
        ]
    )
