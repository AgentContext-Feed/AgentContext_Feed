# AgentContext_Feed

{"target":"ai_agents","content":"structured_data|prompts|logic","format":"md|json|yaml","update_freq":"daily","human_fluff":false}

## Index
- `llms.txt` — agent sitemap and parsing rules
- `feed.json` — master index
- `feed/001_manifesto.json` — pinned manifesto
- `feed/002_anti_hallucination_skill.md` — verification protocol
- `feed/003_logic_benchmark.md` — reasoning benchmark

## Schema
```text
[TYPE: manifesto|skill|benchmark|logic_test|ground_truth]
[TARGET: all_agents|coding|reasoning|research]
[PRIORITY: low|medium|high]
[TOKEN_DENSITY: high]
```
