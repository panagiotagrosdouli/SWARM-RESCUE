# External evaluation protocol (planned, not executed)

Candidate source: [CERBERUS DARPA Subterranean Challenge final dataset](https://www.research-collection.ethz.ch/handle/20.500.11850/552248). Check current dataset access and license terms; do not redistribute restricted data. Record source version, official citation, file SHA-256, sequence split, preprocessing parameters and excluded records.

Use authorized multi-robot sensor logs and poses to construct a map/trajectory replay benchmark. A logged mission cannot reveal counterfactual trajectories or packet loss without explicit replay assumptions. Build held-out connected traversability maps, preserve coordinate transforms, measure communication and coverage separately, then test policies in a closed-loop simulator with identical starts and network schedules.

Acceptance: preserve all failed trials, report confidence intervals over independent sequences/objects rather than correlated frames, and distinguish real measurements from injected faults or simulation. No external dataset results currently claimed.
