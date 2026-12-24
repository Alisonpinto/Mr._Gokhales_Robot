# Mr. Gokhale's Robot — 6-DOF Robotic Arm (ROS 2 + Gazebo + RViz2)

A 6-DOF robotic arm simulated in **Gazebo Sim** and **RViz2** with a synchronized parallel-linkage gripper. Moving **`joint_6`** drives all 5 passive claw linkage joints together in real time via `ros_gz_bridge` and `gripper_mimic_bridge.py`.

---

## Project Structure

* `src/robotic_arm_description/` — ROS 2 package containing URDF/XACRO, Gazebo worlds, meshes, RViz config, `gripper_bridge.yaml`, `gripper_mimic_bridge.py`, and launch files
* `screenshots/` — Development journey screenshots
* `.gitignore` — Excludes `build/`, `install/`, `log/`, `__pycache__/`, and `*.pyc`

---

## Dev Journey Screenshots

Drop your screenshots into `screenshots/` and reference them like this:

![Synced gripper opening in Gazebo](screenshots/gripper_working.png)

---

## 1. Dependencies

Ensure your ROS 2 environment (`$ROS_DISTRO`, e.g. `lyrical`) is installed along with the following packages:

* `ros-$ROS_DISTRO-ros-gz-sim`
* `ros-$ROS_DISTRO-ros-gz-bridge`
* `ros-$ROS_DISTRO-robot-state-publisher`
* `ros-$ROS_DISTRO-xacro`
* `ros-$ROS_DISTRO-rviz2`
* `ros-$ROS_DISTRO-joint-state-publisher-gui` *(for standalone RViz2 mode)*

You can also install package dependencies via `rosdep`:

```bash
cd ~/robotic_arm_ws
rosdep install --from-paths src --ignore-src -r -y
```

---

## 2. Build & Source the Workspace

Run this after cloning the repo or editing files inside `src/robotic_arm_description/`:

```bash
cd ~/robotic_arm_ws
colcon build --packages-select robotic_arm_description
source ~/robotic_arm_ws/install/setup.bash
```

---

## 3. One-Command Gazebo Simulation

Launch Gazebo Sim (`worlds/arm_world.sdf`), `robot_state_publisher`, robot spawning at `(0.2, 0.0, 1.025)`, `ros_gz_bridge`, and `gripper_mimic_bridge.py` in a single terminal:

```bash
ros2 launch robotic_arm_description sim.launch.py
```

### Optional: Launch with RViz2

To start RViz2 alongside Gazebo Sim (using `rviz/robotic_arm.rviz` and `use_sim_time:=true`):

```bash
ros2 launch robotic_arm_description sim.launch.py use_rviz:=true
```

---

## 4. Joint Sliders & Gripper Operation

1. In Gazebo, if the simulation is paused, click the orange **Play** button.
2. Open **⋮ (3 dots) → Joint position controller** to view all 11 joint sliders.
3. **Arm control**: Drag **`joint_1` – `joint_5`** sliders to move the arm.
4. **Gripper control**: Drag **only the `joint_6`** slider to open and close the gripper.
   * Do **not** drag the 5 passive sliders (`right_gear_joint`, `left_finger_joint`, `right_finger_joint`, `left_grip_link_joint`, `right_grip_link_joint`)—they are driven automatically by `gripper_mimic_bridge.py`.

---

## 5. Standalone RViz2 (No Gazebo)

To preview the URDF model in RViz2 with `joint_state_publisher_gui` sliders without running Gazebo:

```bash
ros2 launch robotic_arm_description display.launch.py
```

---

## 6. Clean Shutdown

Press **`Ctrl+C`** in the terminal running `ros2 launch`. `sim.launch.py` is configured with `on_exit_shutdown:=true` so Gazebo, `robot_state_publisher`, `ros_gz_bridge`, `gripper_mimic_bridge.py`, and optional `rviz2` shut down cleanly together.

---

## 7. Troubleshooting

* **Verify `/joint_states` is publishing** (check that `joint_6` updates when moving the slider):
  ```bash
  ros2 topic echo /joint_states
  ```
* **Verify passive gripper command topics**:
  ```bash
  ros2 topic list | grep /model/robotic_arm/joint/
  ```
* **Check running ROS 2 nodes**:
  ```bash
  ros2 node list
  ```
* **Rebuild after editing launch, world, or script files**:
  ```bash
  cd ~/robotic_arm_ws && colcon build --packages-select robotic_arm_description && source install/setup.bash
  ```

---

> [!IMPORTANT]
> **Quick Launch (Gazebo + RViz2 + Joint State Publisher GUI):**
> ```bash
> # Terminal 1
> source ~/robotic_arm_ws/install/setup.bash
> ros2 launch robotic_arm_description sim.launch.py use_rviz:=true
>
> # Terminal 2
> source ~/robotic_arm_ws/install/setup.bash
> ros2 run joint_state_publisher_gui joint_state_publisher_gui
> ```
