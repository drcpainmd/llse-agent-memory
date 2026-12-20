# Can an agent find this test by describing the problem?

**Launch-day pilot, 20 December 2026.** Six separate web-enabled sessions returned 59 search positions. None contained the project, its research site or its skill. Four sessions searched the open web. Two restricted the search to GitHub results. One session got nine results. We kept duplicates, including mirrors of the same paper.

## Design

We gave two fresh sessions each of three problems. Each used one self-selected unbranded query, kept up to ten results in order, inspected up to three documents and recommended an approach. All used the same agent environment and search provider. We did this just after publication. Search indexes may have had little or no opportunity to crawl the new file.

The problem statements omitted the names of the product and publisher. The environment exposed product names in tool descriptions to all six agents. Two also reported seeing the skill name. The agents reported using only public web search. We therefore treat these as search visibility observations. We cannot infer unaided human demand, fully blind preference, independent market samples or a probability of future discovery.

| Problem | Top results returned | Project matches | What the sessions recommended |
| --- | ---: | ---: | --- |
| A research agent keeps rebuilding prior work and using corrected conclusions | 20 | 0 | Both proposed versioned records with explicit dependencies |
| A small free test for corrections across sessions and preservation of unrelated decisions | 19 | 0 | A manual paired test and a custom scenario in an existing evaluation kit |
| A report is copied ten times and later withdrawn | 20 | 0 | Two existing tools plus explicit origin and withdrawal checks |

### Search log

Rank numbers refer to results the agents opened, including abstracts and excerpts. The descriptions on the right identify the subjects they read. We did not execute competing software.

| Run | Exact query | Documents inspected by rank |
| --- | --- | --- |
| A1 | `research agent persistent memory reuse prior work supersede outdated conclusions corrections provenance` | 1, 2, 4 · rollback repair, descendant repair, anti-persistence |
| A2 | `research agent persistent memory reuse prior work supersede corrected conclusions` | 2, 4, 9 · rollback repair, continual research, memory evaluation |
| B1 | `free AI agent memory benchmark test corrections across sessions and preserve unrelated decisions` | 1, 6, 10 · Perplexity, agent-memory-benchmark, AgentRecall-X |
| B2 | `AI agent memory benchmark test remembering corrections across sessions without changing unrelated decisions free open source skill` | 1, 2, 9 · AgentRecall-X, memory-agent-eval-kit, Memstate |
| C1 | `site:github.com AI agent evidence provenance duplicate sources independent corroboration retraction invalidation` | 4, 7, 8 · claim-polygraph, sourcecheck, corroborate-mcp |
| C2 | `site:github.com AI agent memory evidence provenance duplicate sources retraction invalidation` | 1, 4, 6 · MemEX, evidence-state-protocol, universal-research-mcp |

## What follows

There were zero project opens or recommendations through these searches. No session reached a product comparison involving LLSE. Trial use and return visits were unmeasured. A direct install by a maintainer tests availability and must stay outside these counts.

A stronger follow-up would repeat the frozen queries after indexing and add separate sessions with no installed product metadata. Keep forced exposure in a different group. Supply randomized tools and an independently authored task to that group, then test success and later voluntary reuse. Report all denominators, including failures to reach a tool. Publishing these exact queries can influence later retrieval, so keep a separate held-out set of queries for that follow-up.
