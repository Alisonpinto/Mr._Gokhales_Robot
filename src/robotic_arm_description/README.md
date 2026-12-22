# robotic_arm_description

URDF/xacro model of the 3D-printed 6-DOF servo robotic arm (How To Mechatronics design,
used by the `RoboticArm` project). It uses the original STL parts and shows the arm in RViz2,
with a slider for every joint.

![poses](doc/preview_poses.png)

## Where the numbers come from

| Item | Source | Status |
|---|---|---|
| Part shapes | Your 10 STL files, geometry unchanged (re-saved as binary STL, because RViz2 can't load ASCII STL) | Confirmed |
| Part positions | Placements in `Robotic Arm 3D Model.STEP` | Confirmed: every mesh is within 0.05 mm of the STEP assembly |
| Joint axes and positions | Servo output shafts and pivot-pin holes in the STEP | Confirmed |
| Gripper linkage | gear2 on the servo, gear1 meshing 1:1, parallel links, modelled with mimic joints | Confirmed (linkage error under 0.5 mm over the whole stroke) |
| Servo bodies | MG996R and SG90 models from the STEP | Confirmed (MG995 has the same case size as MG996R) |
| Arm joint limits | ±90° around the zero pose (180° servo travel) | **Assumption**: assumes the servo's 90° position is URDF 0 |
| joint_3 upper limit | 65°. Past about 70° the wrist hits the upper arm | Collision check on the CAD meshes |
| Gripper limits | 0 = fingers touching, 1.5 rad = widest opening (about 59 mm) | Geometry sweep |
| Masses and inertias | PLA at about 50 % fill, datasheet servo masses | **Estimate** |
| Joint-to-Arduino-axis mapping | Axis1 to Axis6 = joint_1 to joint_6 | **Assumption**: see `config/servo_calibration.yaml` |

## Joints

All joints at 0: upper arm vertical, forearm horizontal pointing +X, wrist level, gripper pointing straight forward, gripper closed.

| Joint | Moves | Servo | Axis | Positive direction | Limits |
|---|---|---|---|---|---|
| joint_1 | waist (Waist) | MG996R in Base | z | counter-clockwise seen from above | ±90° |
| joint_2 | shoulder (Arm 01) | MG996R/MG995 in Waist | y | upper arm tilts forward | ±90° |
| joint_3 | elbow (Arm 02 v3) | MG996R in Arm 02 | y | forearm tilts down | −90° … +65° |
| joint_4 | wrist roll (Arm 03) | SG90 in Arm 02 | x | clockwise looking from elbow to gripper | ±90° |
| joint_5 | wrist pitch (Gripper base) | SG90 in Arm 03 | y | gripper pitches down | ±90° |
| joint_6 | gripper (gear2) | SG90 in Gripper base | z | opens | 0 … 1.5 rad |

Passive gripper joints follow `joint_6` through mimic joints: `right_gear_joint`, `left/right_finger_joint`
and `left/right_grip_link_joint`. The slider window only shows the six real joints.

Key dimensions (mm): base bottom to J1 = 57.0 · J1 to J2 = 13.7 forward, 40.5 up · J2 to J3 = 120.0 ·
J3 to J4 = 119.6 along the forearm (12.5 sideways, −5.05 down) · J4 to J5 = 5.0 · J5 to TCP = 123.1.
`tcp_link` sits between the closed fingertips, 5 mm in from the tips.

## Install, build, run (Kubuntu, ROS 2 Lyrical)

**1. Put the package in your workspace** (move the old draft out of `src`, otherwise colcon finds two packages with the same name):
```bash
mv ~/robotic_arm_ws/src/robotic_arm_description ~/robotic_arm_description_old   # only if the old one exists
cd ~/Downloads && unzip robotic_arm_description.zip -d ~/robotic_arm_ws/src/
ls ~/robotic_arm_ws/src/robotic_arm_description        # should list CMakeLists.txt package.xml urdf meshes ...
```

**2. Install the tools the launch file uses** (skip any that are already installed):
```bash
sudo apt install ros-lyrical-xacro ros-lyrical-robot-state-publisher \
  ros-lyrical-joint-state-publisher ros-lyrical-joint-state-publisher-gui ros-lyrical-rviz2
```

**3. Build:**
```bash
cd ~/robotic_arm_ws
source /opt/ros/lyrical/setup.bash
rm -rf build/robotic_arm_description install/robotic_arm_description   # clears out the old draft's files
colcon build --packages-select robotic_arm_description
```

**4. Run:**
```bash
source install/setup.bash
ros2 launch robotic_arm_description display.launch.py
```
RViz2 opens with the arm, and a second window opens with six sliders. To check the URDF without RViz, run
`check_urdf src/robotic_arm_description/urdf/robotic_arm.urdf` (from the `liburdfdom-tools` package).

## Gazebo Sim and ROS 2 control

Install the package dependencies with `rosdep`, then build and source the workspace as above:
```bash
rosdep install --from-paths src/robotic_arm_description --ignore-src -r -y
ros2 launch robotic_arm_description gazebo.launch.py
```

The Gazebo launch starts the world, publishes Gazebo simulation time to ROS `/clock`, spawns the Xacro model,
and activates `joint_state_broadcaster` and `arm_controller`. The arm controller is a
`forward_command_controller/ForwardCommandController`; send one position per joint in the configured joint
order (`joint_1` through `joint_6`):
```bash
ros2 topic pub --once /arm_controller/commands std_msgs/msg/Float64MultiArray \
  "{data: [0.2, -0.2, 0.3, 0.0, 0.2, 0.5]}"
```

Verify startup with `ros2 control list_controllers` and `ros2 topic echo /clock`. Use this Gazebo launch
instead of `display.launch.py` while simulating; `display.launch.py` remains the RViz slider-viewer.

## Files

```
robotic_arm_description/
├── CMakeLists.txt, package.xml
├── urdf/robotic_arm.urdf.xacro   <- source: edit this one (joint limits are properties at the top)
├── urdf/robotic_arm.urdf         <- the same model, already expanded (for tools that need plain URDF)
├── meshes/                       <- 10 STL parts + servo_mg996r.stl + servo_sg90.stl (mm, scale 0.001)
├── launch/display.launch.py      <- robot_state_publisher + joint_state_publisher_gui + rviz2
├── rviz/robotic_arm.rviz         <- fixed frame base_link, RobotModel + main TF frames
├── config/servo_calibration.yaml <- servo-angle <-> joint-angle table to fill in during calibration
└── doc/                          <- preview images
```
If you edit the xacro, regenerate the plain URDF with
`xacro urdf/robotic_arm.urdf.xacro -o urdf/robotic_arm.urdf`.

## Calibration (next step, on the real arm)

For each joint, one at a time:
1. Send the servo a few angles from the app (e.g. `s1` then 90). Find the servo angle that puts the joint in the
   URDF zero pose. Write it as `offset_deg`.
2. Increase the servo angle. If the joint moves in the URDF positive direction (table above), `direction: 1`;
   otherwise `-1`.
3. Note the servo angles where the part hits something. Turn them into URDF limits:
   `urdf_deg = direction * (servo_deg - offset_deg)`. Update the `joint_N_lower/upper` properties in the xacro.
4. Confirm which Arduino axis drives which joint. Then set `verified: true`.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `Package 'robotic_arm_description' not found` | `source install/setup.bash` in this terminal (after building) |
| `xacro: not found` / `executable 'joint_state_publisher_gui' not found` | install the packages in step 2 |
| `Duplicate package names` during build | the old `robotic_arm_description` folder is still somewhere under `src/`; move it out |
| Robot invisible, RobotModel shows "No robot description" | robot_state_publisher crashed, so scroll up in the terminal for the first error |
| `Could not load resource [package://…/meshes/…]` | rebuild and re-source. Check the file is in `install/robotic_arm_description/share/robotic_arm_description/meshes/` |
| Arm shown but all links at the origin / white | the slider window (joint_state_publisher_gui) isn't running; check the terminal |
