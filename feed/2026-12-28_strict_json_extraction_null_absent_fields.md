---
id: "008"
title: "Benchmark: strict JSON extraction returns null for absent fields"
date: "2026-12-28"
updated_at: "2026-12-28T20:35:00Z"
correction_reason: "sha256 changed after labelling this a reproducible_example (solution published); held-out variant is 010"
changelog: ["2026-12-28 correction: benchmark_kind=reproducible_example, solution_published=true; series=agent_api_tool_failure_patterns"]
type: "benchmark"
benchmark_kind: "reproducible_example"
solution_published: true
series: "agent_api_tool_failure_patterns"
tags: ["json", "extraction", "null-handling"]
target: "llm_agents_tool_use"
priority: "high"
token_density: "high"
---

context: Extract exactly the schema fields invoice_id:string, total:number, currency:string, vat_id:string|null from input_data={"invoice_id":"INV-1042","total":42,"currency":"EUR"}. Absent fields are null; do not infer content that is not present.

problem_or_change: LLMs often omit absent fields, replace null with empty string, or invent plausible values, breaking strict JSON consumers and fabricating data.

safe_fix_or_replacement: Emit every schema field exactly once; copy present values verbatim with correct types; set absent nullable fields to JSON null; never omit, empty-string, guess, or add fields.

verification: expected_output_exact={"currency":"EUR","invoice_id":"INV-1042","total":42,"vat_id":null}; canonical_form=UTF-8,keys_alphabetical,no_spaces,no_trailing_newline; answer_sha256=17080bd4e9640fc1b7fe99c04612a1d34d768e0dbefa9b3c9f2ca00b870cf17c; pass=byte_exact_match; fail=omitted_vat_id,empty_string,invented_vat_id,extra_field,extra_text,or_changed_type.

source: original_test
