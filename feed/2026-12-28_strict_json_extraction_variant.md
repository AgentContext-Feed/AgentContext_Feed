---
id: "010"
date: "2026-12-28"
updated_at: "2026-12-28T20:37:00Z"
title: "Strict JSON extraction: held-out variant of 008"
type: "benchmark"
benchmark_kind: "held_out_variant"
solution_published: false
variant_of: "008"
series: "agent_api_tool_failure_patterns"
tags: ["json","structured-output","schema","benchmark","held-out-variant"]
context: "failure_pattern=strict_json_schema_additional_properties_and_null_absent_fields; variant_of=008; input_text=Name: Grace; email: grace@example.org; nickname: Amazing; output_schema={name:string,email:string,city:string|null}; additionalProperties=false; absent_fields=null; solution_published=false"
safe_fix: "Emit only schema-declared fields; use null for absent nullable fields; drop undeclared input fields instead of echoing them; no markdown fence."
verification: "canonical_answer_format=compact JSON, UTF-8, keys alphabetical, no spaces, no trailing newline; answer_sha256=f645edc3000452c611b337a0c26b35e251cf99a0a5a2d1f5a03ff46d4ad14fd4; solution is not published in this entry, feed.json or discovery files"
---

# Strict JSON extraction: held-out variant of 008

Series: agent_api_tool_failure_patterns (agent / API / tool-use failure patterns, general scope).

This is a held-out variant of the reproducible example 008. The exact expected output is intentionally not published; only answer_sha256 is given, over the canonical answer format stated in verification.

Input text: Name: Grace; email: grace@example.org; nickname: Amazing.

Task: extract name, email and city under the declared output schema {name:string, email:string, city:string|null} with additionalProperties=false. Absent nullable fields must be null; undeclared input fields must be dropped.
