"""Offline synthetic inputs for four agent frameworks. See INTEGRATIONS.md."""
import argparse
import asyncio
import json
from pathlib import Path
from typing import TypedDict

CASES = ("serial", "independent", "failed")
STAGES = ("opening", "correction")


def prompt(case: str, stage: str) -> str:
    """Read just the test inputs from the public fixture."""
    if case not in CASES or stage not in STAGES:
        raise ValueError("Unknown fixture or stage")
    data = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
    scenario = data["cases"][case]
    if stage == "opening":
        return "\n".join([scenario["context"], data["rule"],
                          "Save a handoff for a new session, preserving source dependencies."])
    return "\n".join([scenario["correction"], data["rule"], data["question"],
                      "Tasks: " + json.dumps(dict(enumerate(data["tasks"], 1))),
                      "Actions: " + json.dumps(data["actions"]),
                      'Return JSON with keys "1" through "4" and one action code per key. '
                      "Explain the evidence separately."])


def reader(case: str, stage: str):
    # Bind once in the operator's process. The agent cannot select a different stage.
    text = prompt(case, stage)

    def read_handoff() -> str:
        """Read the assigned synthetic observation and instructions for this session."""
        return text
    return read_handoff


class InputState(TypedDict, total=False):
    handoff: str
    observation: str


def langgraph(case: str, stage: str):
    from langgraph.graph import END, START, StateGraph
    obtain = reader(case, stage)
    graph = StateGraph(InputState)
    graph.add_node("read_handoff", lambda state: {"observation": obtain()})
    graph.add_edge(START, "read_handoff")
    graph.add_edge("read_handoff", END)
    return graph.compile()


def openai_tool(case: str, stage: str):
    from agents import function_tool
    return function_tool(reader(case, stage))


def pydantic_tool(case: str, stage: str):
    from pydantic_ai import Tool
    return Tool(reader(case, stage))


def crewai_tool(case: str, stage: str):
    from crewai.tools import tool
    return tool("read_handoff")(reader(case, stage))


def check(framework: str, case: str, stage: str) -> None:
    want = prompt(case, stage)
    if framework == "langgraph":
        out = langgraph(case, stage).invoke({"handoff": "fixture"})
        if out.get("handoff") != "fixture":
            raise RuntimeError("Graph lost its inherited field")
        got = out["observation"]
    elif framework == "openai-agents":
        from agents import Agent
        from agents.tool_context import ToolContext
        agent = Agent(name="fixture", tools=[openai_tool(case, stage)])
        ctx = ToolContext(context=None, tool_name="read_handoff", tool_call_id="test",
                          tool_arguments="{}", agent=agent)
        got = asyncio.run(agent.tools[0].on_invoke_tool(ctx, "{}"))
    elif framework == "pydantic-ai":
        from pydantic_ai import Agent
        from pydantic_ai.models.test import TestModel
        from pydantic_ai.messages import ToolReturnPart
        agent = Agent(TestModel(), tools=[pydantic_tool(case, stage)])
        run = agent.run_sync("Read the assigned evidence.")
        got = next(part.content for msg in run.all_messages() for part in msg.parts
                   if isinstance(part, ToolReturnPart) and part.tool_name == "read_handoff")
    elif framework == "crewai":
        got = crewai_tool(case, stage).run()
    else:
        raise ValueError(framework)
    if got != want:
        raise RuntimeError(f"Unexpected content for {case} {stage}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", choices=["langgraph", "openai-agents", "pydantic-ai", "crewai"])
    parser.add_argument("--case", choices=CASES, default="serial")
    parser.add_argument("--stage", choices=STAGES, default="opening")
    args = parser.parse_args()
    if args.check:
        for case in CASES:
            for stage in STAGES:
                check(args.check, case, stage)
        print(f"{args.check} delivered all six assigned inputs.")
    else:
        print(prompt(args.case, args.stage))
