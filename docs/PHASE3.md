# Phase 3 — robustness evaluation

Multi-robot search in connected obstacle worlds, range-limited communication and seeded packet loss. Compares nearest-frontier policies with and without local map sharing and target reservations; models cell occupancy, not flight dynamics.

```bash
python -m swarm_rescue.obstacles --seeds 30 --steps 100
```

All seeds and all outcomes are kept. Policies share exogenous scenarios; policy-specific decisions may differ. The scenarios and hyperparameters are illustrative, not calibrated; results are descriptive and not evidence of physical performance or novelty. Report negative outcomes and separate in-distribution from external validation.
