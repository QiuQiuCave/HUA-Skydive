# HUA Skydive

HUA Skydive adapts the G1 simulation from [Humanoid-Use Agent](https://github.com/QiuQiuCave/Humanoid-Use-Agent/tree/93c7ddc067ef01688b127334ba4257dff68fac1d) for direct browser control. The standalone package adds an operator console, a spectator camera, input handling and post-session review.

Copyright 2026 Ziyu Qiu (QiuQiuCave)

HUA's original software, documentation, Stable-1000 export and project-authored examples are available under the [Apache License, Version 2.0](LICENSE). The accompanying Unitree files retain their own license.

## Robot description

The Mode 15 Dex1-1 URDF and 37 referenced meshes under `g1_description/` come from [Unitree Robotics, unitree_ros at 42af0795](https://github.com/unitreerobotics/unitree_ros/tree/42af0795621533717003885bdcbe1c88266a1ce4/robots/g1_description). The [BSD 3-Clause copyright notice, conditions and disclaimer](g1_description/LICENSE.unitree_ros) accompany these files. HUA adds actuator, camera, finger-pad and scene definitions at runtime.

## Software and data

The development project evolved from QiuQiuCave/Postman_Deploy at revision `542a3272b503363484ca0891ac32dd0f819fab1f`. Earlier Postman documentation credits `ccrpRepo/RoboMimic_Deploy` for the original deployment framework.

The [Stable-1000 export](docs/g1-assets.md) contains an ONNX actor, controller configuration and numerical parity data. MuJoCo, NumPy, ONNX Runtime and FFmpeg are external dependencies.

The kitchen demo includes HUA's S1-A-T5 room and seven project-generated textures. The robot portion of its MJCF adapts the Unitree Mode 15 description credited above, with HUA's floating base, actuators, cameras and gripper pads. The 25 kitchen decisions and 11 original shelf decisions include reference digests of the respective physics streams.

## Optional five-point model and runtime

HUA's five-point adapter works with [Archon Robotics Anchor 1](https://github.com/ArchonRobotics/anchor/tree/6d8f0db5fec4d8196706e3183ef208bf4c934307). The external installation retains the upstream LICENSE, NOTICE and third-party notices. Archon Robotics' original software is Apache-2.0. Its contributions to the [anchor_1_release_v0 policy weights and model-specific deployment metadata](https://huggingface.co/ArchonRobotics/anchor) are covered by [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Other contributors' terms continue to apply. See the upstream [NOTICE](https://github.com/ArchonRobotics/anchor/blob/6d8f0db5fec4d8196706e3183ef208bf4c934307/NOTICE).

The user-initiated setup fetches the upstream sources, model package, Microsoft ONNX Runtime 1.16.3 (MIT, with its third-party notices) and nlohmann/json 3.11.3 (MIT). HUA distributes the adapter and 14 recorded HUA model replies. The third-party downloads, model weights and compiled CPU tracker live outside the HUA distribution.
