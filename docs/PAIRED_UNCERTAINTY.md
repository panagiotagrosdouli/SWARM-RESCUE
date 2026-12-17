# Paired uncertainty analysis

Coordination minus gossip, stratified by communication dropout.

`python -m swarm_rescue.paired --seeds 30 --steps 100`

Each independent seed contributes one candidate-minus-baseline difference per regime and metric. Resample paired seed differences, not individual correlated frames or episodes. Report descriptive means, sign counts and 95% percentile bootstrap intervals (4,000 draws, fixed resampling seed); retain all original rows in the CI artifact. Positive differences are not always improvements. Intervals are marginal, not multiplicity-corrected, and conditional on the synthetic scenario generator. No external generalization or significance claim is made.
