# Evidence-supported revision note

This is a revision note, not a replacement manuscript or reproduced result set.

## Dataset description

We use version 1 of Niladri Roy's Distributed System Architecture Stress & Failure
dataset, a synthetic, system-informed collection licensed CC BY-SA 4.0. It contains
200,000 rows and 21 columns, including system_state and root_cause labels.
An independent audit found no missing values or duplicate complete rows.
A stratified 80:20 split with seed 42 reproduced the reported class counts,
but this alone does not establish identical row selection or model reproduction.

## Additional exploratory result

A depth-5 decision tree on raw inputs achieved 39,998/40,000 correct classifications
(macro-F1 0.9971). Removing three fault flags reduced macro-F1 to 0.9371.
Also excluding system_state left that result unchanged. The all-input tree used
operational thresholds, not architecture categories. These diagnostic findings
motivate simple baselines and label-construction audits; they do not establish
leakage, causal diagnosis or production generalization.

## Revised claim boundary

The manuscript reports that supervised predictions help the tested small LLM
relative to unaided prompting, but not relative to Random Forest alone.
Original inference outputs and abstention accounting must be reconciled before
the hybrid scores can be independently verified. The evaluated task is tabular
fault-category classification, not executed recovery or investigation time.

[Dataset source](https://www.kaggle.com/datasets/niladriroy0/distributed-system-architecture-stress-and-failure).
[Audit artifact](../docs/research/tabular-audit-20261203.json).
Original Word manuscript left unchanged pending original code and predictions.
