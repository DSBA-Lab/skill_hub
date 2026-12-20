# Final evaluation

Use only when development evidence justifies a paper-level claim and the project or
user requests it. Lock the method, metric, preprocessing, and evaluation protocol
before the final run. Use an evaluation population not used for tuning, as defined
by the project, and document actual exposure.

A public set such as TESTpublic is seen if inspected or used for tuning. Independent
repeats measure variability; they do not restore an untouched holdout. Narrow the
claim or reserve a sealed evaluation when needed.

Report matched baseline comparisons, essential ablations, generalization across the
claimed population, and efficiency/resource costs when relevant. Keep development
tuning, final results, and post-hoc diagnostics distinct. A promising development gain
can support further bounded work without establishing a paper-level claim.
