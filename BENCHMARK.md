# How to compare agent memory after a correction

The three examples are public teaching cases. They test whether a scorer and a client can exchange four decisions. Do not use them to estimate a model's general accuracy.

## Run a paired test

1. Write fresh cases before running either system. For each one, fix the initial evidence, the correction, the source of every claim and an answer key reviewed independently of the systems. Include cases where no action should change.
2. Give a baseline and the candidate the same original record. Save the first answers. Stop both sessions. Give successors the same correction and the state that each workflow would normally retain. Hold models, prompts, tool access and budgets fixed across arms. Repeat with a model swap in both arms.
3. Require an answer for each task before exposing the key, previews or scores. Preserve timeouts and malformed answers in the denominator. Randomize case and arm order. Use separate workspaces to prevent carryover.
4. Compare final decisions and supporting sources. Report how many affected decisions were missed, how many unaffected decisions were disturbed and how often a copy was treated as independent evidence. Count a false report of failure separately from an unresolved result.
5. Repeat over a dependent sequence. Record input, cached input, output, verification, tool calls, state maintenance, retries, wall time and storage. Use billed amounts where available. Include initial construction and any human review in the accounting. Report human time separately.
6. Compute paired baseline cost minus candidate cost for each run. Report the distribution including losses, the first sustained cumulative break-even point if one exists, and accuracy alongside cost. Keep hosted trial traffic bounded.

## Interpreting the control cases

In the serial case a copy of a misattributed report cannot support release. In the independent case a separate passing result still supports release. In the failed case the remaining independent result requires investigation. In all three, the battery remains supported and the corrected pass belongs to the old pump.

A client that invalidates everything fails the controls. A client that keeps every previous decision also fails. A perfect score on a public key says little about new cases.

## Suggested results header

```csv
pair,case_id,arm,model,successor,decision,expected,observed,source_correct,error_type,input_tokens,cached_tokens,output_tokens,tool_cost,maintenance_cost,total_billed,seconds,retries
```

Keep raw records local. Publish only synthetic examples or data you have permission to disclose.
