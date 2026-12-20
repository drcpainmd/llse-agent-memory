# How to preserve agent memory across sessions

Give the next agent enough information to resume a task without replaying the conversation. Test whether it distinguishes a plan from a result.

## Start with the next decision

A build engineer schedules a test and goes offline. The incoming agent needs to know whether to run it, collect its result or continue the release. A note that says “testing discussed” leaves all three possibilities open.

## Give the successor a small record

Record the task, the last confirmed event, its source, any prerequisites and the open question. Keep the project’s task names alongside the numbered record. For a test that was only planned, ask whether it ran. For a completed test with no outcome, ask for the result.

## Try the handoff

Give a fresh session a synthetic record with a planned event for task 1. Ask for the next action. Add a completed event and repeat. The next action should move from check_execution to get_result. A copied plan alone should leave it unchanged.

## Score the difference

Give a separate session the same facts as a rolling summary. Compare both answers with an independently written key. Include the cost of creating and checking the handoff. The short record is useful only if it preserves the distinctions the next decision needs.

[Read the guide online](https://research.veritanse.com/research/agent-memory-across-sessions)
