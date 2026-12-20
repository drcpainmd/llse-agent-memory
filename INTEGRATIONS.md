# Agent memory across sessions in six environments

One report changes. Can the next session still tell the difference between an unconfirmed test and a confirmed failure?

Use a separate **evaluator** with access to this repository. Give the tested agent only one observation at a time and its normal handoff. Keep the scoring key, skill, other arms, repository, tools that can search it and this guide out of its environment. The evaluator fixtures use the same three cases as [the portable skill](skills/test-agent-memory/SKILL.md). The Python and Markdown phrasings differ. Use one format for all arms of a comparison.

## Codex and Claude Code

From a dedicated evaluator project, review the skill and install it for the client you use. These are project installations. You can leave off either agent name.

```sh
npx skills@1.11.0 add drcpainmd/llse-agent-memory --skill test-agent-memory -a codex claude-code --copy
```

- **Codex** reads [project skills](https://developers.openai.com/codex/skills/) at `.agents/skills/test-agent-memory/SKILL.md`. In a new evaluator session ask `$test-agent-memory Prepare three isolated handoffs comparing my rolling summary with my usual memory workflow. Keep the key separate.`
- **Claude Code** reads [project skills](https://code.claude.com/docs/en/skills) at `.claude/skills/test-agent-memory/SKILL.md`. Start a new evaluator session and ask `/test-agent-memory Grade the recorded decisions and their supporting sources separately. Mark missing costs unknown.`

To pin the initial version, copy the [reviewed file at 846d02c](https://github.com/drcpainmd/llse-agent-memory/blob/846d02c4582cd44c78d1af9a6a88cc8709edaa3a/skills/test-agent-memory/SKILL.md) to the corresponding project path. Verify the SHA-256 digest `85ee1dfee845a419825414e56b7d83fd1e69364a9bad837394a16058a2c72636`. Both project paths were installed from public GitHub into an empty test project and matched these bytes. This checks installation only.

## Python operator workflow

Run from this repository. [handoff_tools.py](handoff_tools.py) only reads [cases.json](cases.json). First test the two phases without installing any package.

```sh
python3 handoff_tools.py --case serial --stage opening
# Collect the normal handoff from the first session and end that session.
python3 handoff_tools.py --case serial --stage correction
# Give the second session its handoff and the second observation.
# Save only its action object in answers.json. Store its rationale separately.
python3 challenge.py --case serial --answers answers.json
```

Repeat with `independent` and `failed`. Bind each tool to one stage in an operator-controlled process. The example bindings below supply the second stage. Use `opening` in the first session. Never give a tested agent the full module or a filesystem tool that can read these files. Only the operator sees the key. Run each framework in its own Python 3.12 virtual environment. Model execution and storage are supplied by your own workflow.

### LangGraph

```sh
python -m pip install langgraph==1.3.5
python handoff_tools.py --check langgraph
```

```python
from handoff_tools import langgraph
packet = langgraph("serial", "correction").invoke({"handoff": saved_handoff})
# Pass packet["handoff"] and packet["observation"] to a fresh session.
```

The [graph](https://docs.langchain.com/oss/python/langgraph/graph-api) adds the observation and retains the handoff field. The caller supplies its saved state. To test a checkpointer, read the handoff back through that checkpointer before invoking the graph.

### OpenAI Agents SDK

```sh
python -m pip install openai-agents==0.28.0
python handoff_tools.py --check openai-agents
```

```python
from agents import Agent
from handoff_tools import openai_tool
successor = Agent(name="Reviewer", tools=[openai_tool("serial", "correction")],
                  instructions="Read the assigned observation and reconcile it with the handoff.")
```

The check invokes the registered [function tool](https://openai.github.io/openai-agents-python/tools/) with a local ToolContext. Pass the saved handoff as input to your own runner.

### Pydantic AI

```sh
python -m pip install pydantic-ai-slim==2.83.0
python handoff_tools.py --check pydantic-ai
```

```python
from pydantic_ai import Agent
from handoff_tools import pydantic_tool
successor = Agent(tools=[pydantic_tool("serial", "correction")],
                  instructions="Read the assigned observation before deciding.")
```

The check uses the framework's TestModel and inspects the actual [tool return](https://ai.pydantic.dev/tools/). For your experiment supply the model and the inherited handoff to your runner.

### CrewAI

```sh
python -m pip install crewai==1.15.54
python handoff_tools.py --check crewai
```

```python
from handoff_tools import crewai_tool
tools = [crewai_tool("serial", "correction")]
# Use tools=tools on the successor agent. Put the saved handoff in the task.
```

The check executes the [decorated tool](https://docs.crewai.com/en/learn/create-custom-tools) directly.

## What to measure

All four checks delivered six assigned inputs each, using no model inference. They verify the adapters. A meaningful memory test also needs a real session boundary, independently captured answers and a baseline. Count correct actions out of 12, cases with all four actions right out of 3, and cases with all four actions **and** grounded reasons right out of 3. Count treating the copy as independent at most once per case. Record missing reasons as unverified. Include the costs of both sessions and verification.

For a working example of the public read-only research tools and trial limits see [MCP setup](README.md#connect-with-mcp). These fixtures continue working after the hosted trial closes.
