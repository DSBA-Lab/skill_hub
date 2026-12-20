---
name: fmad-experiment-protocol
description: Implement or evaluate an FMAD method with a controlled, reproducible comparison.
metadata:
  category: experiment
  owner: crimama
  status: experimental
  version: "0.1.0"
---

# FMAD experiments

The current project contract and user request own datasets, baselines, budgets,
remote execution, and artifact locations. Historical notes provide evidence,
not permissions or permanent method bans.

Before running, state the hypothesis, method boundary, comparator, metric and
direction, split, seed/support manifest, budget, and useful stop condition.
Use the smallest informative development comparison; do only novelty checks
that can change the design or comparison.

Keep candidate and baseline data, preprocessing, support selection, training,
and evaluation conditions matched. Declare any changed backbone or trainable
parameters as part of the method or ablation. Prevent label and ground-truth
leakage into fitting, prediction, or post-hoc method selection.

Tune on development evidence. Record actual label and split use; repeated runs
on a seen population do not make it an untouched holdout. For a paper-level
final claim, read [final evaluation](references/final-evaluation.md).

Keep runtime failures separate from method performance. Label post-hoc mechanism
explanations as hypotheses. Report non-comparable conditions rather than a win/loss.
Retry safe failures only within the authorized budget and record why.

Use the project's existing runner and collector. Save compact metrics, logs,
exact config/command, seed/split/support provenance, and validation status.
Anomaly maps and weights default off. Container replacement, artifact deletion,
credential changes, and resource expansion require their own authorization.

Literature discovery is optional: use the selected discovery skill when explicitly
requested or when an unresolved novelty question affects the method claim.
