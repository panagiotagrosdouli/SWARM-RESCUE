# SWARM-RESCUE

## Actual Gazebo + RViz2 recording

[![Native Gazebo and RViz2 desktop capture](docs/native/preview.png)](docs/native/mission.mp4)

**[Watch native MP4](docs/native/mission.mp4)** · [Mission telemetry](docs/native/mission.json) · [ROS bag summary](docs/native/bag_info.txt) · [Run provenance](docs/native/provenance.txt) · [SHA-256](docs/native/SHA256SUMS)

ROS 2 Jazzy / Gazebo Harmonic / RViz2 · 55.5 s · 1600 × 900. Three robots moved during the six-tick commissioning sequence; odometry drift and ground-truth goal error remain, so full cooperative mission completion is not established.


**Native Gazebo / RViz2:** [Commissioning protocol](docs/NATIVE_DEMO.md) · [Native CI and recording](https://github.com/panagiotagrosdouli/SWARM-RESCUE/actions/workflows/native-demo.yml). Native evidence and mission outcome must be verified before claiming success.

## Earlier ROS 2 algorithm visualization (not Gazebo footage)

[Earlier algorithm visualization (MP4)](docs/demo/demo.mp4)

[Watch MP4](docs/demo/demo.mp4) · [Video and telemetry](docs/demo/README.md) · [CI recording](https://github.com/panagiotagrosdouli/SWARM-RESCUE/actions/workflows/ros-video.yml). Visualization of executed DDS trajectory responses, not physical robot footage.

Multi-agent grid exploration with local visitation memory and intermittent sharing.

**Status:** v0.1 executable CPU-only research baseline. All experiments use synthetic data; no real robot, ROS 2 integration, scientific novelty or production readiness is claimed.

## Quick start

Python 3.10+; no third-party runtime dependencies.

```bash
python -m swarm_rescue --seed 42 --steps 100
python -m unittest discover -s tests -v
```

Add `--output results/run.json` to retain the JSON experiment output. See [experimental protocol](docs/EXPERIMENTS.md).

## Evaluation

Unique cells visited, revisits, target detection and communication exchanges. Abstract grid, no UAV dynamics or field deployment.

Related research: [uav-sidelink-swarm](https://github.com/panagiotagrosdouli/uav-sidelink-swarm). No code dependency or integration is asserted.

## Roadmap

- Validate on independent scenarios and multiple seeds.
- Implement simulator and real-sensor adapters and stronger baselines.
- Report failure cases, uncertainty intervals and reproducible configuration.

License: MIT.

## Robustness evaluation

[Phase 3 protocol](docs/PHASE3.md) · [CI results and artifacts](https://github.com/panagiotagrosdouli/SWARM-RESCUE/actions/workflows/phase3.yml).

## ROS 2 Jazzy research adapter

[Interface and demo](docs/ROS2.md) · [ROS 2 CI](https://github.com/panagiotagrosdouli/SWARM-RESCUE/actions/workflows/ros2.yml).
