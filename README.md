# Mirrored side-assignment receipt

Independent offline prototype inspired by CoArena's blind computer-use comparisons. **Not a product integration, actual CoArena analysis or assertion that CoArena lacks safeguards.** All labels and votes are fictional.

## Motivation

CoArena already randomizes sides, hides identities, filters compromised judgments and fits its leaderboard over admissible comparisons. This toy audit considers a different, specifically controlled review question: if an evaluator schedules two orientations of a task with different judges, does the resulting evidence support consistent preferences under both orientations? Raw votes can look strong while mirror coverage is weak.

## Run

Python 3.9+ standard library only.

```sh
python main.py demo.json
python -m unittest -v
```

The demo exits 1 (HOLD). Six fictional library-task votes initially appear to favor model A 5 to 1. Only two of four expected task blocks have a complete mirror with different judges and equal step budgets. Those blocks contain three A wins and one B win. Catalog consistently favors A, while hours chooses the left side in both orientations, and two other task blocks lack a reversed vote. This suggests reviewing the comparison, **not** proving position bias (judge differences and other uncontrolled factors can explain the disagreement).

## Input contract

The manifest specifies unique block IDs and immutable task revisions. Each vote specifies a unique vote ID, block ID, revision, judge ID, which fictional model (A/B) occupied the left lane, winning side (left/right/tie), declared blinded/completed/trusted statuses, and the positive integer step budget per side. Votes are excluded if the task is unknown or its revision differs, if either run was not complete, if blindness/trust failed, or if the within-comparison budgets differ.

A matched block has exactly one eligible vote per orientation, distinct judges and equal budgets across that block. Missing or ambiguous orientations are unmatched. The raw eligible tally counts every accepted vote, including unmatched blocks; the mirrored tally only includes matched blocks. Report consistent, split, both-left and both-right outcomes separately. Excluded votes, incomplete mirror coverage or split blocks trigger HOLD under this conservative **illustrative review policy**. READY means only that the stated policy cleared; unanimous ties are valid. Exit 0 READY, 1 HOLD, 2 INVALID.

This toy policy does not estimate Bradley–Terry ratings, effect size, uncertainty, judge quality, statistical significance or causal position effects. It does not identify actual model preferences. The adapter's flags and this task revision are asserted inputs, not cryptographic evidence of identity hiding or identical environments; actual mirrored evaluation would need repeatable tasks, validated identical contexts, assignment randomization, enough repeated judgments, and a statistically appropriate analysis.

## Checked December 26, 2026

- [CoArena founders' paper, submitted September 13, 2026](https://arxiv.org/abs/2609.14239): contemporaneous user tasks, anonymous comparisons and ranking methodology.
- [CoArena methodology](https://coarena.ai/benchmark/methodology): admissible votes, treatment of ties, exclusions and uncertainty.
- [CoArena governance](https://coarena.ai/governance): confirms same scaffold and randomized side assignment, and identifies Coasty Systems as operator.
- [YC profile](https://www.ycombinator.com/companies/coarena): active Summer 2026 startup, 2-person team in San Francisco; [YC jobs](https://www.ycombinator.com/companies/coarena/jobs) currently lists zero.
- [Official GitHub organization](https://github.com/coasty-ai).

No external services, real agent outputs, model names, credentials or actual company data were accessed or used by this CLI.
