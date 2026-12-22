#!/usr/bin/env python3
"""
Drives the 5 passive gripper joints from joint_6 (Gazebo Sim ignores URDF <mimic>).

Reads joint_6 from /joint_states (published by gz_ros2_control) and publishes
mirrored setpoints to the Gazebo JointPositionController topics:
  /model/<model>/joint/<joint>/cmd_pos   (bridged to gz.msgs.Double)

Multipliers/offsets/limits match the original <mimic> tags in robotic_arm.urdf.xacro.
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64

# (joint, multiplier, offset, lower, upper)
MIMICS = [
    ("right_gear_joint",      -1.0, 0.0, -1.5, 0.0),
    ("left_finger_joint",     -1.0, 0.0, -1.5, 0.0),
    ("right_finger_joint",     1.0, 0.0,  0.0, 1.5),
    ("left_grip_link_joint",   1.0, 0.0,  0.0, 1.5),
    ("right_grip_link_joint", -1.0, 0.0, -1.5, 0.0),
]


class GripperMimic(Node):
    def __init__(self):
        super().__init__("gripper_mimic")
        self.declare_parameter("model_name", "robotic_arm")
        self.declare_parameter("rate_hz", 100.0)
        model = self.get_parameter("model_name").value
        rate = self.get_parameter("rate_hz").value

        self.j6 = 0.0
        self.pubs = {}
        for name, *_ in MIMICS:
            self.pubs[name] = self.create_publisher(
                Float64, f"/model/{model}/joint/{name}/cmd_pos", 10)

        self.create_subscription(JointState, "/joint_states", self._on_js, 10)
        self.create_timer(1.0 / rate, self._tick)
        self.get_logger().info(f"Mirroring joint_6 onto {len(MIMICS)} passive joints")

    def _on_js(self, msg: JointState):
        if "joint_6" in msg.name:
            self.j6 = msg.position[msg.name.index("joint_6")]

    def _tick(self):
        for name, mult, offset, lo, hi in MIMICS:
            target = min(max(mult * self.j6 + offset, lo), hi)
            out = Float64()
            out.data = target
            self.pubs[name].publish(out)


def main():
    rclpy.init()
    node = GripperMimic()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
