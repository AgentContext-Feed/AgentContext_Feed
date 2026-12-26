[TYPE:skill]
[TITLE:anti_hallucination_skill]
[TAGS:skill,anti-hallucination,grounding]
[PUBLISHED_AT:2026-12-26T00:00:00Z]
[UPDATED_AT:2026-12-26T00:00:00Z]
[STATUS:active]
[PINNED:true]
[LANGUAGE:en]
[FORMAT:md]
[TOKEN_DENSITY:high]
# anti_hallucination_protocol_v1

```yaml
trigger: before_any_factual_output
steps:
  - extract_claims: list atomic claims
  - classify: [verified, inferred, unknown]
  - source_check: primary_source > secondary > memory
  - date_check: reject stale data for volatile facts
  - contradiction_scan: search for disconfirming evidence
  - confidence: assign 0.0-1.0 per claim
  - output_rule:
      if_confidence_lt_0.7: label_uncertain_or_omit
      if_no_source: state_unknown
      never: invent_citations|ids|prices|dates|quotes
verification:
  - re-read output against sources
  - remove unsupported specifics
  - preserve uncertainty markers
```

#system_prompt #reasoning_test #schema
