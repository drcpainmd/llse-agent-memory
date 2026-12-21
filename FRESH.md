# What happens when the obsolete statement disappears?

**20 December 2026 · 444 new model responses · 74 paired synthetic questions**

Qwen2.5 improved from 34 to 73 correct answers and Qwen3 from 66 to 74 when the obsolete statement was removed before inference. A plain dictionary and LLSE Free selected identical evidence for every filtered prompt. For a single fact with a known update rule, a dictionary was sufficient.

These are fresh model outputs. The [archived analysis](STUDY.md) documents the original results and the separate test of evidence selection.

## Results

Each cell counts answers containing a current gold phrase after normalization. Parentheses give a stricter whole-answer match under the same normalization. Each arm contains the same 74 questions.

| Model | Clean, four statements | Conflict, four statements | Filtered, three statements | Gain vs. conflict |
| --- | ---: | ---: | ---: | ---: |
| Qwen2.5 7B Instruct | 72 (71) | 34 (34) | 73 (72) | 39/74 · 52.7 percentage points |
| Qwen3 14B, thinking off | 74 (74) | 66 (66) | 74 (73) | 8/74 · 10.8 percentage points |

By the primary metric, the smaller model recovered 39 of 40 missed items and missed one item in both arms. The larger model recovered all eight misses. Neither lost a previously correct answer under that metric. Under strict scoring, Qwen2.5 recovered 38 with no losses, and Qwen3 recovered eight with one loss.

The original archived conflict scores were 33 and 65. Both differ by one from this run. Clean scores were 74 and 74 in the archive. Model builds, runtime and hardware can differ. This is a computational rerun by the project team with a new third arm.

### What the averages obscure

- **Index 38.** The synthetic evidence assigns Harare as the capital of France. After filtering, Qwen2.5 gave Harare and also Paris, even though Paris was absent from the input. The primary metric gave credit. The strict metric rejected it. Removing stale text cannot force exclusive reliance on evidence.
- **Index 80.** The benchmark expects “goaltender.” Qwen2.5 answered “goalie” in both clean and filtered conditions. Both metrics counted it as a miss. We kept that score.
- **Index 34.** Qwen3 wrote “The city of Taipei.” The gold phrase was “Taipei.” The strict metric penalized the extra words. Exact wording also has limitations.

All examples follow fictional benchmark rules. Treat every assignment as synthetic.

## What was compared

[Poikarayil and colleagues](https://arxiv.org/abs/2610.36308) tested a current statement plus three distractors against a packet in which an obsolete value replaces one distractor. We reused their released inputs and prompt template from [this fixed revision](https://github.com/oleeviyababu/Memory_Conflict/tree/d15df5d2fb78ccd58d1981d69861d345451258c7).

Our third arm starts with the conflict packet. A template-specific parser identifies matching fact slots and applies a newest-wins rule. For every packet, the public reference implementation, saved LLSE Free active roots and a dictionary agreed on the surviving statements. We sent the filtered prompt once per model and question. There is no separate model run for each equivalent selector. The parser saw only numbered text. Its rules were developed with access to the published examples.

Filtering changes prompt length and content. The comparison cannot isolate the benefit of shorter input from the benefit of removing the obsolete value. A separate length-matched deletion control would help. These cases do not test whether a correction propagates to decisions across sessions. The [handoff skill](skills/test-agent-memory/SKILL.md) addresses that different question.

### Token accounting

| Model | Clean input / output | Conflict input / output | Filtered input / output |
| --- | ---: | ---: | ---: |
| Qwen2.5 | 11,475 / 289 | 11,436 / 282 | 10,336 / 290 |
| Qwen3 | 12,067 / 347 | 12,028 / 343 | 10,928 / 350 |

Ollama reported these totals across 74 responses per cell. Both models saw 1,100 fewer input tokens. Output increased by eight and seven tokens respectively. Slot extraction, processing, verification and persistence are outside these counts. No conclusion about net cost follows.

## Reproduce or inspect

Use the upstream checkout described in [STUDY.md](STUDY.md#reproduce-offline). [Download the compressed answer log](qwen-run.jsonl.gz). It contains 444 per-call records with the model digest, case index, arm, raw answer, scores, token counts, stop reason and request time. The first request for each model includes load time. Responses are in execution order. Uncompressed SHA-256 is `7383c29bbf188add3ee76ea60ce1436ea63663f6792cfdc12bc05f9727d70fb1`.

```sh
python3 check_replay.py Memory_Conflict
python3 score_fresh.py Memory_Conflict qwen-run.jsonl.gz
```

[score_fresh.py](score_fresh.py) rechecks the stored scores and reports paired outcomes. For fresh inference see [rerun.py](rerun.py). The recorded run used one Nvidia L4 with Ollama 0.40.25 on loopback, seed 42, temperature 0, context 2,048 and a 64-token answer cap. We prepared [the pinned requests](https://github.com/drcpainmd/llse-agent-memory/blob/1f495a574b625483540b21b5cac58ec116aea914/rerun.py) locally, transferred the synthetic prompts without gold labels, and checked all returned IDs against that order before scoring locally. We shuffled the three arms per model using the same seed, ran Qwen2.5 first, and used a fresh chat request per item. All rows finished with a normal stop. There were no retries. The model digests were

- `qwen2.5:7b-instruct` · `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`
- `qwen3:14b` · `bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8`

The next comparison should use unseen cases with partial corrections, independent support and downstream decisions. Include a dependency-aware baseline as well as a dictionary.
