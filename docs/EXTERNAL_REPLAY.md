# External MovingAI map evaluation

Uses three published benchmark maps from https://movingai.com/benchmarks/mapf/ (map attribution and hashes retained). Evaluates exploration in largest four-connected free component with matched seeded starts, synthetic targets and 40% per-agent communication dropout. Not the official MAPF scenarios, nor real-world robot navigation. Known map assumption and abstract occupancy constraints remain. Run `python -m swarm_rescue.external_eval`.
