# How to correct agent memory without losing unrelated facts

Trace a corrected fact to the decisions that depend on it. Check for both missed reversals and unnecessary rework.

## Which decisions need review?

A release depends on the replacement pump passing its test. A battery check has its own report. When the pump report moves to another unit, the replacement loses its confirmed result and the release needs review. The battery still passed.

## Separate a recorded decision from its support

The checklist really was marked passed. That observation remains true even after the evidence for releasing the unit changes. Keep the checklist entry and flag its prerequisite for review. Do not invent a failed test.

## Inspect the result

First record your predictions. In the synthetic pump case the replacement, release decision and old pump change. The battery is the independent control. The release can still be recorded as passed even though the missing prerequisite leaves it unsupported.

## Stress the rule

Add a second independent pass for the replacement before applying the correction. A second source can keep a decision supported even as the list of evidence changes. Score support and source changes separately. The caller must identify dependencies for this test.

[Read the guide online](https://research.veritanse.com/research/correct-dependent-decisions)
