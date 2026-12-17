# Advanced synthetic benchmark

Distributed nearest-frontier exploration with range-limited intermittent communication, local maps, distinct target assignment inside connected components and explicit vertex conflict avoidance. Compare independent frontier, gossip and coordinated policies on paired schedules.

```bash
python -m swarm_rescue.frontier --seeds 30 --steps 100
python -m unittest discover -s tests -v
```

All rows and seed-level outputs are retained in results/advanced.json and the CI artifact. Summaries are descriptive, not evidence of statistical significance or external validity. The experiment is synthetic; a negative comparison is an informative outcome. No physical deployment, real sensor validation or scientific novelty is asserted.
