# LLSE | Agent memory across sessions

A report turns out to describe the wrong machine. Which decisions should the next AI agent revisit? Which should it keep?

[Try four decisions in your browser](https://research.veritanse.com/challenge) · [Connect an agent](https://research.veritanse.com/agents) · [Research](https://research.veritanse.com/)

This public kit from Veritanse includes three fictional cases, reference answers, a Python client and an MCP configuration example. It contains no production engine or user records. The online evaluation takes synthetic data only. No account, email, API key or paid model is needed to run these examples.

[MIT license and scope](#license-and-scope)

## Test agent memory after a correction

[Read the evaluator skill](skills/test-agent-memory/SKILL.md) or install it in a separate evaluator project. It works with your own handoffs, with no account or hosted service. Keep the evaluator and the answer key outside the agent being tested.

```sh
npx skills@1.11.0 add drcpainmd/llse-agent-memory --skill test-agent-memory
```

Try asking the evaluator to compare a rolling summary with your current workflow. Can each successor recover a reassigned report, preserve an independent observation and revisit a dependent release decision?

- [Integrate with Codex, Claude Code, LangGraph, OpenAI Agents SDK, Pydantic AI or CrewAI](INTEGRATIONS.md)
- [Reproduce the obsolete-fact study and compare LLSE with a dictionary](STUDY.md) · Both selected the same evidence in all 74 conflict cases. [See the fresh three-arm Qwen comparison](FRESH.md), reported separately from the archived answers.
- [Read the launch-day discovery pilot](DISCOVERY.md) · Six unbranded searches found no project links.

## Test a handoff locally

Python 3.9 or later is sufficient. No dependencies or network access are required.

```sh
python3 challenge.py
```

Give only the printed prompt to a fresh session, keeping the answer key out of reach. Save its four action codes as a JSON object in answers.json. Each key is a string from "1" through "4". The example below is an intentionally naive baseline that keeps every pass.

```sh
echo '{"1":"no_question","2":"no_question","3":"no_question","4":"no_question"}' > answers.json
python3 challenge.py --answers answers.json
```

Repeat with `--case independent` and `--case failed` on both commands. Each control changes just one source of evidence. Use a fresh session for each test. Compare your own system with the [reference key](expected.json) only after saving its predictions.

## Use the scorer in continuous integration

Run `python3 challenge.py --case serial --answers answers.json --strict` to require all four decisions to match. A complete score still prints as JSON. Exit 0 means four correct decisions, exit 1 means a valid score below four, and exit 2 indicates an input, service or score validation error. A missing answer, a duplicate task ID or a missing answer file fails the check. Without `--strict`, a partial score still exits 0 for exploratory use. The flag also works with `--online` during the trial.

Only the four actions are scored. Check supporting evidence separately. Run `python3 -m unittest -v test_challenge` offline to test the exit codes.

## Run the live serial case

```sh
python3 challenge.py --online
python3 challenge.py --online --answers answers.json
```

The first command reads the prompt. The second sends only four validated codes to the public scorer. It returns the number of agreements, a decision and reason for each task, and the IDs of changed tasks. Normal evaluation events contribute to aggregate counts. Maintainers should add `--internal` for verification runs.

[GET /api/challenge](https://research.veritanse.com/api/challenge) returns the task, choices and an empty scoring template. Send the filled template as JSON to `POST /api/challenge/score` on the same host. A 400 indicates invalid input. A 410 indicates closure. Pause on 429. [OpenAPI](https://research.veritanse.com/openapi.json)

## Connect with MCP

Use the Streamable HTTP endpoint `https://research.veritanse.com/api/mcp`. The [configuration example](mcp.json) uses a servers map. Clients vary. Merge the entry into your client's existing configuration, preserving other servers. No credentials are required for the following calls.

- Call `search_llse_research` with `{"query":"agent memory","kind":"guide"}`.
- Call `read_llse_research` with `{"id":"stale-memory"}`.
- After saving your own predictions, call `preview_correction` with `{}` to inspect the synthetic handoff.

The hosted trial closes January 18, 2027 at 6 p.m. Central (January 19 at 00:00 UTC). Research search, the offline examples and the [optional reopening list](https://research.veritanse.com/waitlist) remain available.

## Practical guides

- [How to preserve agent memory across sessions](agent-memory-across-sessions.md)
- [How to test an AI agent for stale memory](stale-memory.md)
- [How to correct agent memory without losing unrelated facts](correct-dependent-decisions.md)
- [How to transfer working state between AI models](model-handoff.md)
- [How to distinguish independent evidence from repeated claims](evidence-provenance.md)
- [How to measure the cost of rebuilding agent context](context-cost.md)

## What this can establish

The scorer checks agreement with explicit rules on a public synthetic example. It does not establish clinical effectiveness, real-world reliability or net savings. The [paired evaluation protocol](BENCHMARK.md) explains how to test new cases, distinguish missed corrections from unnecessary rework, and include verification overhead.

## License and scope

The [MIT License](LICENSE) covers our original evaluation code, the `test-agent-memory` skill, the synthetic handoff cases and answer key, configuration examples, and original documentation in this repository. You can adapt the evaluator, use it commercially and redistribute it. Include the copyright and permission notices in copies or substantial portions. The standalone skill carries the full notice.

The grant covers only rights the contributors hold in those materials. The following are outside its scope.

- **Result files.** `engine-receipts.jsonl` and `qwen-run.jsonl.gz` are published for inspection. This repository offers no MIT license for these files.
- **Third-party materials.** External research, datasets, model weights, software dependencies and third-party content remain subject to their respective terms. See [the study](STUDY.md) for source attribution.
- **LLSE services and branding.** The private engine and hosted service are separate from this kit. This license grants no service access or right to represent an endorsement by Veritanse.
