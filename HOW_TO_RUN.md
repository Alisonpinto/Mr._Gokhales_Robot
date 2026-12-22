# Mr. Gokhale's Robot — 6-DOF Robotic Arm (ROS 2 + Gazebo + RViz2)

A 6-DOF robotic arm simulated in **Gazebo Sim (Ignition)** and **RViz2** with a synchronized parallel-linkage gripper. Moving **`joint_6`** drives all 5 passive claw linkage joints together in real time via `ros_gz_bridge` and `gripper_mimic_bridge.py`.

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

## 0. One-Time Workspace Build

Run this after cloning the repo or editing files inside `src/robotic_arm_description/`:

```bash
cd ~/robotic_arm_ws
colcon build --symlink-install
source ~/robotic_arm_ws/install/setup.bash
```

---

## Part 1: Launch Gazebo Sim + Synced Gripper (5 Terminals)

Open **5 separate terminals** (or tabs) and run them in order.

### Terminal 1 — Start Gazebo Sim
```bash
export GZ_SIM_RESOURCE_PATH=$HOME/robotic_arm_ws/install/robotic_arm_description/share
gz sim ~/robotic_arm_ws/src/robotic_arm_description/worlds/arm_world.sdf
```

### Terminal 2 — Generate URDF & Start `robot_state_publisher`
```bash
source ~/robotic_arm_ws/install/setup.bash
xacro ~/robotic_arm_ws/src/robotic_arm_description/urdf/robotic_arm.urdf.xacro > /tmp/robotic_arm.urdf

python3 -c '
import yaml
with open("/tmp/robotic_arm.urdf") as f:
    urdf = f.read()
with open("/tmp/rsp_params.yaml", "w") as f:
    yaml.dump({"robot_state_publisher": {"ros__parameters": {"robot_description": urdf}}}, f)
'

ros2 run robot_state_publisher robot_state_publisher --ros-args --params-file /tmp/rsp_params.yaml
```

### Terminal 3 — Spawn the Robotic Arm into Gazebo
```bash
source ~/robotic_arm_ws/install/setup.bash
ros2 run ros_gz_sim create \
  -world arm_world \
  -file /tmp/robotic_arm.urdf \
  -name robotic_arm \
  -x 0.2 -y 0.0 -z 1.025
```

> **In Gazebo:** Click the orange **Play** button (top-right). Then open **⋮ (3 dots) → Joint position controller** to see all 11 joint sliders.

### Terminal 4 — Start `ros_gz_bridge`
Bridges `/joint_states` (Gazebo → ROS 2) and the 5 passive gripper `cmd_pos` topics (ROS 2 → Gazebo).
```bash
source ~/robotic_arm_ws/install/setup.bash
ros2 run ros_gz_bridge parameter_bridge \
  --ros-args -p config_file:=$HOME/robotic_arm_ws/src/robotic_arm_description/config/gripper_bridge.yaml
```

### Terminal 5 — Start the Gripper Mimic Script
Subscribes to `/joint_states`, reads `joint_6`, and mirrors it to all 5 passive claw joints.
```bash
source ~/robotic_arm_ws/install/setup.bash
python3 ~/robotic_arm_ws/src/robotic_arm_description/scripts/gripper_mimic_bridge.py
```

### How to Control the Arm & Claw
* Drag **`joint_1` – `joint_5`** sliders to move the arm.
* Drag **only the `joint_6`** slider to open and close the gripper.
* Do **not** drag the 5 passive sliders below `joint_6` (`left_finger_joint`, `left_grip_link_joint`, `right_gear_joint`, `right_finger_joint`, `right_grip_link_joint`)—they are driven automatically by `gripper_mimic_bridge.py`.

---

## Part 2: Launch RViz2 (Open in a Separate Terminal)

### Option A: RViz2 Synced Live with Gazebo (Recommended)
Keep **Terminals 1–5** running from Part 1, then open **Terminal 6**:

```bash
source ~/robotic_arm_ws/install/setup.bash
rviz2
```

Inside RViz2:
1. Set **Fixed Frame** (top-left under *Global Options*) to `world` (or `base_link`).
2. Click **Add** → **RobotModel** → set **Description Topic** to `/robot_description`.
3. Click **Add** → **TF** (optional, to see joint frames/axes).

Moving the sliders in Gazebo will update the arm live in RViz2 via `/joint_states`.

### Option B: RViz2 Standalone (No Gazebo)
Use this if you only want to inspect the URDF and test joints without Gazebo physics.

**Terminal 1 — `robot_state_publisher`:**
```bash
source ~/robotic_arm_ws/install/setup.bash
xacro ~/robotic_arm_ws/src/robotic_arm_description/urdf/robotic_arm.urdf.xacro > /tmp/robotic_arm.urdf

python3 -c '
import yaml
with open("/tmp/robotic_arm.urdf") as f:
    urdf = f.read()
with open("/tmp/rsp_params.yaml", "w") as f:
    yaml.dump({"robot_state_publisher": {"ros__parameters": {"robot_description": urdf}}}, f)
'

ros2 run robot_state_publisher robot_state_publisher --ros-args --params-file /tmp/rsp_params.yaml
```

**Terminal 2 — Joint State Publisher GUI:**
```bash
source ~/robotic_arm_ws/install/setup.bash
ros2 run joint_state_publisher_gui joint_state_publisher_gui
```

**Terminal 3 — RViz2:**
```bash
source ~/robotic_arm_ws/install/setup.bash
rviz2
```

Inside RViz2, set **Fixed Frame** to `world` (or `base_link`) and add **RobotModel** with **Description Topic** set to `/robot_description`.

---

## Verification & Debugging Commands

Run any of these in an extra terminal if something isn't moving:

* **Check Gazebo `joint_state` topic exists:**
  ```bash
  gz topic -l | grep joint_state
  ```
* **Check Gazebo `cmd_pos` topics:**
  ```bash
  gz topic -l | grep cmd_pos
  ```
* **Check if ROS 2 is receiving live `/joint_states`:**
  ```bash
  ros2 topic echo /joint_states --once
  ```
* **Check `gripper_mimic_bridge.py` output on a passive joint:**
  ```bash
  gz topic -e -t /model/robotic_arm/joint/right_gear_joint/0/cmd_pos -n 3
  ```
* **Manually test moving `joint_1` from the terminal:**
  ```bash
  gz topic -t "/model/robotic_arm/joint/joint_1/0/cmd_pos" -m gz.msgs.Double -p "data: 0.7"
  ```

---

## What We Fixed During Development

1. **Empty Joint Position Controller panel in Gazebo**
   * **Cause:** Gazebo had no `JointStatePublisher` system plugin loaded on the model, so the controller GUI didn't display any joints.
   * **Fix:** Added `ignition-gazebo-joint-state-publisher-system` (`ignition::gazebo::systems::JointStatePublisher`) inside the `<gazebo>` block of `src/robotic_arm_description/urdf/robotic_arm.urdf.xacro`.

2. **Gripper not mirroring (`joint_6` moved alone, claw stayed crooked)**
   * **Cause:** `ros2 topic echo /joint_states --once` returned nothing because Gazebo was publishing joint states only on its internal topic `/world/arm_world/model/robotic_arm/joint_state`. Because `gripper_mimic_bridge.py` listens to ROS 2 `/joint_states`, it received zero updates and never sent mirrored commands to the 5 passive joints.
   * **Fix:** Added a `GZ_TO_ROS` bridge entry in `src/robotic_arm_description/config/gripper_bridge.yaml`:
     ```yaml
     - ros_topic_name: "/joint_states"
       gz_topic_name: "/world/arm_world/model/robotic_arm/joint_state"
       ros_type_name: "sensor_msgs/msg/JointState"
       gz_type_name: "gz.msgs.Model"
       direction: GZ_TO_ROS
     ```
   * **Result:** All 5 passive joints (`left_finger_joint`, `left_grip_link_joint`, `right_gear_joint`, `right_finger_joint`, `right_grip_link_joint`) now mirror `joint_6` symmetrically in real time.

3. **GitHub push only uploaded a symlink / submodule pointer**
   * **Cause:** `src/robotic_arm_description` was originally a symlink (`mode 120000`) pointing to a folder that contained its own nested `.git` directory (`mode 160000`).
   * **Fix:** Replaced the symlink with the real directory, removed the nested `src/robotic_arm_description/.git` folder, ignored `build/`, `install/`, `log/`, `__pycache__/`, and `*.pyc` in `.gitignore`, and pushed the full package to `main`.
