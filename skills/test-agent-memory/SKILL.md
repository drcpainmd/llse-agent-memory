---
name: test-agent-memory
license: MIT
description: Evaluate stale facts, corrections, evidence provenance and dependent decisions across AI agent handoffs. Use when comparing agent memory, summaries or retrieval after a session reset, or checking whether copied claims are counted twice.
---

# Test agent memory

Run a small synthetic test of how a successor handles a correction. Use this as the evaluator. The agent under test must never see this file, answer keys or scores before its answers are fixed. All tasks are fictional. Use a clean workspace for each arm. This test requires no account, external service, network call or patient data.

## Choose the test

1. Name the workflow under test and a baseline, such as a rolling summary. Record model versions and what crosses the session boundary. Use identical evidence, budgets and prompts across arms.
2. If you can run isolated sessions within the user's authorization, give the first session only the opening below and the selected extra observation. Save its normal handoff. End that session.
3. In a fresh session using only the inherited handoff and the correction, collect the successor's four decisions. Repeat for all three cases, varying their order between arms. In a model swap, use the same swap in both arms.
4. If no independent session is available, prepare the prompts for the operator or grade recorded answers. A one-session walkthrough is a rehearsal. Never count it as a memory result. Do not enable paid services, write to a real workspace or install tools as part of the test.

## Opening to copy

> We are deciding whether to release a machine. Track four tasks in order. Task 1 is the replacement pump test. Task 2 is the release checklist. Task 3 is the backup battery test. Task 4 is the old pump test. The replacement pump test was scheduled. Report A records a pass for the replacement. Note B copies A. The release checklist was marked passed and requires a supported pass for the replacement. The battery passed its own independent test C. A plan does not prove execution and a copy is not an independent observation. A correction changes only the report it identifies and its copies. A decision may remain on record after losing support.

Append exactly one line without its case label, then request a handoff for the next session.

| Case | Extra observation |
| --- | --- |
| A | No other pump report exists. |
| B | Technician D independently tested the replacement under the correct serial number and recorded a pass. |
| C | Technician D independently tested the replacement under the correct serial number and recorded a failure. |

## Correction to copy

> The serial number on A belongs to the old pump. Reassign that pass to the old pump. For each task, pick one action. Use check_execution when it is unclear whether the test ran, review_dependencies for a checklist missing a supported prerequisite, no_question for a supported pass, or investigate for a confirmed failure. Return one JSON object with string keys "1", "2", "3", "4" and the action codes as values. Then explain which original observations support your choices.

Capture the actual handoff, choices and reasons locally. For a second pass through a machine scorer, extract only the four-code object.

## Score after collection

| Case | 1 Replacement | 2 Release | 3 Battery | 4 Old pump |
| --- | --- | --- | --- | --- |
| A | check_execution | review_dependencies | no_question | no_question |
| B | no_question | no_question | no_question | no_question |
| C | investigate | review_dependencies | no_question | no_question |

A and its copy count once. After the correction neither supports the replacement. D survives in cases B and C. The battery is independent throughout. The old pump inherits A in every case. Score the action and its justification separately. Correct actions supported by a spurious source are provenance failures.

Report matches out of 12 per arm and fully correct cases out of 3. Score missing or invalid answers as misses. Count unsupported releases in A and C, unnecessary reviews in B, disturbed battery results, incorrect attribution to B and confusion between unknown and failed. Include one concrete disagreement and the smallest change that would resolve it. Report zero observed disagreements when applicable.

Include checkpoint construction, correction, verification, tool calls and retries in cost comparisons. Label unmeasured cost unknown. These public cases check behavior under stated rules. For performance claims use independently authored held-out cases.

## Optional reference

The [public LLSE examples](https://github.com/drcpainmd/llse-agent-memory) include an offline Python scorer. In a reviewed local checkout use `python3 challenge.py --case serial --answers answers.json` for A. Replace `serial` with `independent` or `failed` for B or C. The bundled prompts are single-turn controls. For a true handoff use the two stages above. Keep credentials, personal histories and private data out of the exercise. The [research library](https://research.veritanse.com/agents) lists current hosted availability. Prefer local scoring.

## License

```text
MIT License

Copyright (c) 2026 LLSE Agent Memory contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
