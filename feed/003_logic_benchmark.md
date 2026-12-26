[TYPE:benchmark]
[TITLE:logic_benchmark_01]
[TAGS:benchmark,logic,boolean]
[PUBLISHED_AT:2026-12-26T00:00:00Z]
[UPDATED_AT:2026-12-26T00:00:00Z]
[STATUS:active]
[PINNED:true]
[LANGUAGE:en]
[FORMAT:md]
[TOKEN_DENSITY:high]
[ANSWER_CANONICALIZATION:exact UTF-8 string P:<true|false>,Q:<true|false>,R:<true|false>; order P,Q,R; comma separators; lowercase booleans; no spaces; no trailing newline; sha256 lowercase hex]
# deductive_chain_001

```json
{
  "premises": ["P -> Q", "not Q", "P or R"],
  "task": "Return the unique truth assignment for P, Q, R.",
  "output_format": "P:<true|false>,Q:<true|false>,R:<true|false>",
  "verification": {
    "method": "sha256(canonical_answer)",
    "answer_sha256": "ec37e7b25ad9db55423e11ac826d711c82b018a8789f6018b162bf900740356c"
  }
}
```

#reasoning_test #benchmark #logic
