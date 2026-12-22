# Mr. Gokhale's Robot — 6-DOF Robotic Arm (ROS 2 + Gazebo + RViz2)

![ROS 2](https://img.shields.io/badge/ROS%202-Humble%20%7C%20Iron-22314E?style=for-the-badge&logo=ros&logoColor=white)
![Gazebo Sim](https://img.shields.io/badge/Gazebo%20Sim-Ignition-F58113?style=for-the-badge&logo=gazebo&logoColor=white)
![RViz2](https://img.shields.io/badge/RViz2-Visualization-7C5CFF?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)

A custom **6-DOF robotic arm** with a **synchronized parallel-linkage gripper** brought to life in **Gazebo Sim (Ignition)** and **RViz2**. Move one slider (`joint_6`) and all **5 passive claw linkage joints** mirror it in real time via a custom `ros_gz_bridge` pipeline and Python mimic node (`gripper_mimic_bridge.py`).

---

## Highlights & Engineering Flex

* **Full 6-DOF + 5-Passive-Joint Parallel Gripper** — 11 active joints controlled cleanly inside Gazebo Sim with custom URDF/XACRO physics and collision geometry.
* **Real-Time Mimic Architecture** — `joint_6` broadcasts state over Gazebo's internal topic, bridged into ROS 2 `/joint_states`, read by `gripper_mimic_bridge.py`, and mirrored back across `left_finger_joint`, `left_grip_link_joint`, `right_gear_joint`, `right_finger_joint`, and `right_grip_link_joint`.
* **Live Dual-Sim Ready** — Works seamlessly in both **Gazebo Sim** (physics + cubes) and **RViz2** (synced live via `/joint_states` or standalone).
* **Debugged from the Ground Up** — Resolved missing `JointStatePublisher` system plugins, unbridged `/world/arm_world/model/robotic_arm/joint_state` topics, and nested symlink/submodule Git issues to deliver a clean, reproducible ROS 2 workspace.

---

## Dev Journey Screenshots

| Milestone | Preview |
| :--- | :--- |
| **Gazebo Joint Controller Restored (All 11 Sliders)** | <img src="screenshots/gz_with_11controller.png" alt="All 11 Gazebo joint controller sliders" width="480"> |
| **Parallel-Linkage Gripper in Gazebo** | <img src="screenshots/broken_gz_claw.png" alt="Robotic arm and gripper in Gazebo" width="480"> |
| **Gazebo Arm Overview** | <img src="screenshots/zoom_view.png" alt="Gazebo overview of the robotic arm" width="480"> |
| **RViz2 Live Sync** | <img src="screenshots/rviz2.png" alt="Robotic arm in RViz2" width="480"> |

---

## How to Run

Want to launch Gazebo Sim and RViz2 terminal-by-terminal with every command included?

**[Read the Complete Setup & Run Guide → HOW_TO_RUN.md](HOW_TO_RUN.md)**

---

## Repository Structure

* `src/robotic_arm_description/` — ROS 2 package (URDF/XACRO, meshes, Gazebo worlds, RViz config, `gripper_bridge.yaml`, `gripper_mimic_bridge.py`, launch files)
* `screenshots/` — Development journey screenshots
* `HOW_TO_RUN.md` — Complete terminal-by-terminal guide for Gazebo Sim & RViz2
* `.gitignore` — Excludes `build/`, `install/`, `log/`, `__pycache__/`, and `*.pyc`
