# How to transfer working state between AI models

Switch models halfway through a task and measure what the successor loses. Keep the task mapping and evidence available outside either model’s chat.

## Choose a decision with a verifiable answer

Model A sees a completed inspection with no result. Model B gets a short record and the mapping from the task number to the inspection. Ask which step comes next. The useful question is what the inspection found.

## Change the model once

Save the handoff before model B runs. Replay it in fresh sessions of A and B with the same instructions and tool permissions. Record each model version, the answer and the evidence cited. Keep the same-model run as a control.

## Test whether the work can leave the service

Export the fictional event history before the workspace expires. Keep the task dictionary and expected results locally. Replay the events into a fresh empty workspace if authorized and compare the resulting task states. Do not put access keys in the exported task description.

## Interpret the gap

If both models lose a fact, inspect the handoff first. If only B loses it, repeat with the full history to check whether B struggles with the underlying task. A single successful swap cannot establish portability across models.

[Read the guide online](https://research.veritanse.com/research/model-handoff)
