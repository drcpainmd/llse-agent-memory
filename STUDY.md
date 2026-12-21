# Can a memory layer keep an obsolete fact out of the next prompt?

**Result, 20 December 2026.** In 74 synthetic conflicts, LLSE Free and a small Python dictionary produced the same 74 corrected evidence sets. Dropping the oldest statement worked in 42. In this task a reliable rule for identifying the same fact did all the interesting work. The results give us no reason to prefer LLSE over the dictionary for this workload.

This page covers the archived scores and a new evidence-selection experiment. [Fresh inference on both Qwen models](FRESH.md) is reported separately. The filtered prompt is the same for the two selectors.

## 1. Recount the published answers

We reanalyzed the controlled four-statement comparison from [Poikarayil et al., *When Retrieval Is Not Enough: Obsolete Facts in Agent Memory*](https://arxiv.org/abs/2610.36308). The authors released [the data and scripts](https://github.com/oleeviyababu/Memory_Conflict/tree/d15df5d2fb78ccd58d1981d69861d345451258c7). The questions come from the single-hop FactConsolidation task of MemoryAgentBench. Treat these statements as fictional, even when they use familiar names.

Each model saw 74 paired questions. The clean condition contained a current fact and three unrelated statements. The conflict condition replaced one unrelated statement with an older value of the same fact. Both included the current fact. We recomputed the paper's normalized substring score from all 296 saved answers. Every row agreed with the original flag.

| Archived model | Clean | Conflict | Old value only in conflict | Strict clean | Strict conflict |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5 7B Instruct | 74/74 | 33/74 (44.6%) | 41/74 | 73/74 | 32/74 |
| Qwen3 14B, thinking off | 74/74 | 65/74 (87.8%) | 9/74 | 74/74 | 65/74 |

The strict sensitivity check requires the entire normalized response to equal a gold answer. At zero-based indices 38 (clean) and 47 (conflict), Qwen2.5 mentioned both current and obsolete values. The primary metric accepted both responses. The stricter metric rejected both. Other longer, legitimately explanatory responses could also fail that rule. The two models share the same 74 questions and history.

## 2. Test selection before inference

We stripped each statement to its number and text, including removal of the optional field marking an obsolete value. The selector never receives the question, answer, condition, model response or other member of the pair. A small English-template parser assigns each recognized entity and relation a slot. Unrecognized statements get separate slots. This parser was written after inspecting the released data. It assumes that the newest assignment to a slot replaces its predecessor. That assumption comes from this benchmark.

The adapter records each observation as a completed task for its slot, referencing the superseded event when present. We ran these events against the local LLSE Free trial engine, serializing and restoring the checkpoint between individual updates. We mapped surviving root numbers back to statements and compared exact ordered lists. A separate Python dictionary kept the latest statement for each parsed key. A second control simply discarded the lowest numbered statement.

| Packet | Success criterion | LLSE Free | Dictionary | Drop oldest |
| --- | --- | ---: | ---: | ---: |
| Clean, four statements | Preserve all four | 74/74 | 74/74 | 0/74 |
| Conflict, four statements | Preserve precisely the three statements shared with the clean packet | 74/74 | 74/74 | 42/74 |
| Union, five statements | Reconstruct the clean four | 74/74 | 74/74 | 35/74 |

The union is a diagnostic constructed from both conditions. It supplies an extra distractor unavailable to the conflict arm. We never assign the clean model scores to a filtered prompt. A corrected three-statement prompt can still elicit a wrong answer. An unconditional drop always damages the clean control.

The adapter supplies the replacement links. This tests how the engine applies those links. Free text interpretation, deciding whether new evidence is trustworthy, conflicting independent sources, downstream invalidation and operating cost remain open questions. For an example with downstream decisions and a second independent observer see [the handoff skill](skills/test-agent-memory/SKILL.md).

## Reproduce offline

Use Python 3.10 or newer and Git. The initial clone downloads public upstream material. All subsequent checks below work offline with the standard library. From this repository run

```sh
git clone https://github.com/oleeviyababu/Memory_Conflict.git
git -C Memory_Conflict checkout --detach d15df5d2fb78ccd58d1981d69861d345451258c7
python3 replay.py Memory_Conflict --export events.jsonl
python3 check_replay.py Memory_Conflict
python3 rerun.py Memory_Conflict
```

[replay.py](replay.py) checks source digests, scores the archive and implements a reference replay of the public replacement semantics. Export requires an unused filename. [engine-receipts.jsonl](engine-receipts.jsonl) contains the surviving one-based event numbers from the LLSE Free run, once per unique packet. [check_replay.py](check_replay.py) compares all 222 receipts with both public implementations, reverses input order while retaining statement numbers and checks all 444 request templates. Readers can verify these outputs without the proprietary engine. The receipts are author-generated, with no independent replication of the engine run.

The local trial engine source had SHA-256 `5090221cf363d78345ba468c934706272f4c4e0a4afa9249f4a2eddcbf5c0b48`. The corresponding contract digest was `e2f990bb27df395314d5c831c2604b0e7fa5ca942b272693d30925c3295807b8`.

## Optional fresh inference

[rerun.py](rerun.py) prepares three arms per model. It reads pinned upstream prompt literals without running upstream code. It uses the original settings with a 2,048-token context, temperature 0, seed 42, output limit 64 and Qwen3 thinking off. The filtered arm uses only the four conflict statements as input to selection and sends the surviving three. Changes in prompt length and content both matter. The dictionary and LLSE selectors produce identical input for the model on these cases, so a single filtered arm covers both.

With both model tags already installed on a local Ollama server, the following **runs 444 model calls**. Omit the flag for a dry run. Use a new output path. No remote provider, model download, automatic retry or public trial call is configured.

```sh
python3 rerun.py Memory_Conflict --run-local fresh.jsonl
python3 score_fresh.py Memory_Conflict fresh.jsonl
```

The log includes model digests, runtime version, raw answers, per-row scores, elapsed time and available token counts. Model tags can move. Compare arms within the same fresh run, and report partial runs separately. Engine overhead and the cost of extracting replacement links would have to be measured before claiming savings.
