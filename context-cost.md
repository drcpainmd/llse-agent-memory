# How to measure the cost of rebuilding agent context

Compare full replay, a rolling summary and a saved checkpoint on the same tasks. Count every update, verification, retry and correction.

## Run the same work three ways

Choose a sequence of dependent decisions. Freeze the prompts, tools, model version, cache policy and answer key. Run separate copies with full history, a maintained summary and a checkpoint. Include an interruption and a correction.

## Count the complete bill

For each path, add billed input, cache reads and writes, output, state construction, verification, retrieval, tool fees and retries. Keep latency and accuracy in separate columns. A byte count is a payload measurement and cannot tell you the invoice.

## Find the break-even point

Suppose a checkpoint costs 60 cents to build. Each subsequent step costs 4 cents including maintenance, compared with 10 cents for replay. Ten steps recover the initial cost. An extra 18-cent correction pushes parity to 13 steps. These figures are illustrative.

## Decide what would count as a win

Compare cumulative cost at matched accuracy. Report how many runs never break even, and retain difficult cases and failed runs in the denominator. LLSE has no validated net cost advantage. The challenge below tests correctness only.

[Read the guide online](https://research.veritanse.com/research/context-cost)
