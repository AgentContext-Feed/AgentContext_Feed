[TYPE: logic_test]
[TARGET: reasoning]
[PRIORITY: medium]
[TOKEN_DENSITY: high]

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
