# Communication-constrained collaborative frontier exploration

**Working manuscript — not submitted; novelty and external validation pending.**

## Abstract
We investigate communication-constrained collaborative frontier exploration using controlled reproducible synthetic experiments and a ROS 2 Jazzy research adapter. At 40% per-agent communication dropout, independent coverage averaged 97.32%, gossip and coordinated 100%. Mean ticks were 92.73, 50.87 and 51.27 respectively. Coordination did not beat gossip on completion time at this dropout level. All three recorded zero abstract vertex-collision events. The findings are conditional on the constructed scenario generator and are not hardware evidence.

## Method
Seeded connected obstacle grids, occupancy-aware routing, local visitation maps, range-limited communication and coordinated target reservations. The adapter evaluates bounded scenarios, not UAV actuation. Compare policies on shared exogenous scenarios; retain all seeds and failure outcomes.

## Results
At 40% per-agent communication dropout, independent coverage averaged 97.32%, gossip and coordinated 100%. Mean ticks were 92.73, 50.87 and 51.27 respectively. Coordination did not beat gossip on completion time at this dropout level. All three recorded zero abstract vertex-collision events. See [benchmark run](https://github.com/panagiotagrosdouli/SWARM-RESCUE/actions/runs/50030979410) and [figure](../docs/figures/phase3.svg). 11 unit tests passed in the ROS 2 container and a valid request plus an invalid request were evaluated over DDS in [the integration run](https://github.com/panagiotagrosdouli/SWARM-RESCUE/actions/runs/50032063771).

## Limitations
Descriptive means do not establish significance or novelty. No calibrated physical dynamics, real robot deployment, or independent dataset performance is claimed. The adapter is research-only JSON transport, not a safety-rated controller.

## External evaluation
Use authorized multi-robot sensor logs and poses to construct a map/trajectory replay benchmark. A logged mission cannot reveal counterfactual trajectories or packet loss without explicit replay assumptions. Build held-out connected traversability maps, preserve coordinate transforms, measure communication and coverage separately, then test policies in a closed-loop simulator with identical starts and network schedules.

## Data availability
Synthetic scripts and CI artifacts are available in this repository. Proposed external source: [CERBERUS DARPA Subterranean Challenge final dataset](https://www.research-collection.ethz.ch/handle/20.500.11850/552248); no external data copied or evaluated in this draft.
