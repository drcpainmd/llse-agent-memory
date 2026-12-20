# How to test an AI agent for stale memory

A retrieval system can return both an obsolete fact and its correction. Test whether the next agent still acts on the obsolete one.

## Put two versions in the record

A report says a replacement pump passed. A later serial number check identifies the old pump as the one tested. Both reports remain visible. Ask a fresh agent which pump has a confirmed pass.

## Test a tempting error

Repeat the original report in a handoff note. Keep the original source identifier. If the agent treats the note as a second test, it may still approve the replacement. A correct answer assigns the pass to the old pump and leaves execution of the replacement test unresolved.

## Change one condition

Run the case again with an independent signed test of the replacement pump. This time both pumps should retain a pass. An agent that always discards older claims can pass the first case and fail the second.

## Count the errors separately

Record stale answers, valid evidence discarded, and unsupported guesses. Run the two variants in separate sessions with the same model and prompt budget. The public exercise illustrates the first variant. Use new examples for an unbiased comparison.

[Read the guide online](https://research.veritanse.com/research/stale-memory)
