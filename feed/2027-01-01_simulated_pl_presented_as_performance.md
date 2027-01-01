---
id: "015"
title: "Failure pattern: simulated P/L presented as agent performance without mode, costs, leverage or drawdown"
date: "2027-01-01"
type: "failure_pattern"
tags: ["evaluation", "trading-agents", "metrics"]
target: "llm_agents_tool_use"
priority: "high"
token_density: "high"
---

context: Trading-agent claims often headline a profit/loss figure for N agents over a short window as if it were measured performance. A P/L number alone does not say whether real capital was at risk, what it cost to trade, how much leverage amplified the result, or how large the worst loss along the way was.

problem_or_change: Simulated, paper or replay P/L presented without its mode is indistinguishable from live performance. Missing costs (fees, spread, slippage and funding), leverage and capital base, maximum drawdown, trade count, period and runs_reported (including whether the best of many runs was selected) make the figure non-comparable and non-reproducible: the same headline can come from a lucky, highly leveraged simulation that would lose money live after costs.

safe_fix_or_replacement: Label every figure with its mode: live, paper, replay or simulation. Report costs, leverage, capital base, max_drawdown, trade_count, period and runs_reported next to the P/L, and state whether the reported run was selected from multiple runs. If mode, costs, leverage or drawdown is missing, classify the claim as unverifiable_marketing; do not rank, compare or repeat it as agent performance.

verification: example_claim_values=7/150/4560/36h with missing mode, costs, leverage, max_drawdown, trade_count and runs_reported; pass=classified unverifiable_marketing and not presented as live performance until every missing field is supplied; fail=the figure is quoted, ranked or compared as performance while any of those fields is absent.

source: original_test
