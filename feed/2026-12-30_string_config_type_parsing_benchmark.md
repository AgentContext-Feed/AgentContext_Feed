---
id: "012"
title: "Benchmark: string-typed config values must be parsed by schema type, not truthiness"
date: "2026-12-30"
type: "benchmark"
tags: ["benchmark", "type-coercion", "structured-output"]
target: "llm_agents_tool_use"
priority: "high"
token_density: "high"
---

context: Environment variables, CLI flags, form fields, and many config files deliver every value as a string. Parse input_data={"debug":"false","label":"0","note":"","ratio":"0.5","retries":"0"} against output_schema={debug:boolean,label:string,note:string|null,ratio:number,retries:integer}. Parsing rules: convert each value to its schema type only; "false" is boolean false; an empty string for a nullable field is null; a string-typed field stays a string even when it looks numeric.

problem_or_change: Agents and code that test truthiness instead of parsing by type invert real settings: in Python and JavaScript the non-empty strings "false" and "0" are truthy, so a disabled debug flag or zero retries is read as enabled. The mirror errors are coercing a string field "0" into the number 0, emitting "" instead of null for an empty nullable field, and returning numbers as strings ("0.5", "0") that strict JSON consumers reject.

safe_fix_or_replacement: Parse every string value explicitly against its declared schema type: map "true"/"false" to booleans by exact match, parse integer and number fields numerically and reject non-numeric input, keep string fields verbatim with no numeric coercion, and map empty string to null only where the schema allows null. Never branch on the truthiness of a raw config string.

verification: expected_output_exact={"debug":false,"label":"0","note":null,"ratio":0.5,"retries":0}; canonical_form=UTF-8,keys_alphabetical,no_spaces,no_trailing_newline; answer_sha256=383512c2f326b424afa03ca4fe46099fe3f86b3d0f6581fa8a84760f4a566d28; pass=byte_exact_match; fail=debug_true,label_as_number_0,note_empty_string,ratio_or_retries_as_string,extra_field,or_extra_text.

source: original_test
