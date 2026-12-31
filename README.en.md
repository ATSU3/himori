# HIMORI (灯守)

<p align="center"><img src="docs/images/front.jpg" width="48%" alt="Render of HIMORI"> <img src="docs/images/lit.jpg" width="48%" alt="Render of HIMORI with its lantern lit"></p>

A paper-lantern mobile robot with motifs from Kanazawa, Japan. It puts the motors, boards, LiDAR and battery of a TurtleBot3 Burger inside a 3D-printed stack of *jubako* boxes. [日本語](README.md)

> [!WARNING]
> **Work in progress.** Only some parts have been test-printed, and no complete robot has been assembled yet. The pictures above are renders.

## Print it
1. **Print [`00_fit_test.stl`](hardware/stl/0_fit_test/00_fit_test.stl) first.** Push the peg into the three holes, marked with one dot (tight), two (medium) and three (loose).
2. **The published parts match the one-dot hole.** If a looser hole fits better, the other parts will be too tight. Tune your printer before going on.
3. Use 0.2 mm layers, 4 walls and 15% infill. Add supports only to `08_drawer_pull` and `17_joint_camera_arm`, and a brim to the two columns.

The [parts list](hardware/README.md) has pictures, quantities and sizes. Files in `hardware/3mf/` are Bambu Studio projects for the A1 mini. Re-slice them for any other printer.

## Simulate it (ROS 2 Jazzy)
```bash
mkdir -p ~/himori_ws/src && cd ~/himori_ws/src
git clone https://github.com/ATSU3/himori.git
sudo apt install ros-jazzy-xacro ros-jazzy-ros-gz ros-jazzy-navigation2 ros-jazzy-nav2-bringup ros-jazzy-slam-toolbox
cd .. && source /opt/ros/jazzy/setup.bash && colcon build --symlink-install && source install/setup.bash
ros2 launch himori_bringup gazebo.launch.py
```
The model is in [`himori.urdf.xacro`](ros2/himori_description/urdf/himori.urdf.xacro). A plain [`himori.urdf`](ros2/himori_description/urdf/himori.urdf) is there too.

The full [documentation site](https://atsu3.github.io/himori/) is in Japanese and includes a 3D viewer.

## Bill of materials
HIMORI uses a TurtleBot3 Burger kit with a **Raspberry Pi 4**. See [`hardware/BOM.md`](hardware/BOM.md) (Japanese) or [`BOM.csv`](hardware/BOM.csv) for quantities and shop links.

## Remote control
The Home Assistant control panel lives in a separate repository, [himori-saihai](https://github.com/ATSU3/himori-saihai). HIMORI works without it.

## Wiring notes
Disconnect the battery first. Lengths are estimates from CAD, and the LED wiring has not been tested on hardware yet.

- **LED:** cut a 5 V SK6812 strip (e.g. M5Stack A093) to 10 LEDs on the connector side. Use a Grove 4-pin to female jumper cable: 5V to pin 2, GND to pin 9, data to pin 19 (GPIO10). Trace the wires from the strip's printed labels, not by colour. ([diagram](docs/images/guide/led_connect.svg), [pins](docs/images/guide/led_pins.svg))
- **Camera cable:** the route is about 33 cm, so use a 50 cm, 15-pin to 15-pin FFC. The usual 15 cm cable is too short. ([diagram](docs/images/guide/camera_cable.svg))
- **Camera hole:** before fitting the camera, cut a 46 × 20 mm opening in the front of the lantern, between two ribs. Do not cut the ribs. ([diagram](docs/images/guide/lantern_hole.svg))
- **LiDAR USB board:** strap it, insulated, to the shelf behind the Raspberry Pi. ([diagram](docs/images/guide/lidar_board.svg))

## Safety
Use LED lighting only: the lantern is made of paper. The LiDAR sits about 42 cm above the floor and cannot see low obstacles.

## License
Hardware, docs and robot meshes: [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt). Software and URDF: [Apache-2.0](LICENSES/Apache-2.0.txt). The licenses do not cover the name "HIMORI 灯守" as a product name; please name derivatives differently.

TurtleBot3 is a product of ROBOTIS. This project is not affiliated with ROBOTIS.
