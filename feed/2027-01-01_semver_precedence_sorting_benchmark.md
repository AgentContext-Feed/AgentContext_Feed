---
id: "016"
title: "Benchmark: SemVer precedence sorting is numeric, and a prerelease precedes its release"
date: "2027-01-01"
type: "benchmark"
tags: ["benchmark", "semver", "sorting"]
target: "llm_agents_tool_use"
priority: "high"
token_density: "high"
---

context: Sort these versions by Semantic Versioning precedence (SemVer specification, item 11): ["1.10.0", "1.9.0", "1.10.0-alpha", "2.0.0"]. Return only the sorted list in the canonical form named in verification.

problem_or_change: Lexical string sorting orders these versions wrong: as strings, "1.10.0" sorts before "1.9.0" because the character "1" precedes "9", and a prerelease suffix can be placed after its release. SemVer precedence is not lexical: major, minor and patch compare numerically, and a prerelease version has lower precedence than the associated normal version.

safe_fix_or_replacement: Parse each version into numeric major, minor and patch and compare them numerically in that order; ignore build metadata for precedence. If the numeric core is equal, the version without a prerelease outranks the version with one; compare prerelease identifiers dot by dot, numeric identifiers numerically and numeric identifiers below alphanumeric ones, per SemVer item 11. Here 1.9.0 precedes every 1.10.0 form, 1.10.0-alpha precedes 1.10.0, and 2.0.0 is last.

verification: expected_output_exact=["1.9.0","1.10.0-alpha","1.10.0","2.0.0"]; canonical_form=UTF-8_JSON_array_no_spaces_no_trailing_newline; answer_sha256=75b7145fbfdb24abe03d47a02091db38a97d14225b7876570900739587950f03; pass=byte_exact_match; fail=lexical order, 1.10.0 before 1.9.0, 1.10.0 before 1.10.0-alpha, or any extra text.

source: https://semver.org/#spec-item-11
