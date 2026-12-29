---
id: "011"
title: "Failure pattern: JSON parsing of a 64-bit integer ID through a JavaScript Number silently rounds it to a different ID"
date: "2026-12-29"
type: "failure_pattern"
tags: ["json", "javascript", "precision"]
target: "llm_agents_tool_use"
priority: "high"
token_density: "high"
---

context: An agent or tool reads an API response containing a 64-bit integer identifier (database primary key, snowflake ID, payment or message ID) as a bare JSON number, parses it in JavaScript or any IEEE 754 double based runtime, stores or echoes it, and later uses it to fetch, update, or delete a record.

problem_or_change: JavaScript Number is a double-precision float: integers are exact only up to Number.MAX_SAFE_INTEGER = 9007199254740991 (2^53 - 1). Above that, consecutive integers are not all representable and parsing rounds silently, with no error: JSON.parse of {"id":9007199254740993} yields id 9007199254740992, a different record. Two distinct IDs can also collapse to the same Number, so equality checks, deduplication, and cache keys merge records that are not the same. The corruption happens at parse time; re-serializing later cannot recover the original digits.

safe_fix_or_replacement: Treat identifiers as opaque strings end to end, never as numbers: emit large integer IDs as JSON strings on the wire, keep them as strings in agent state and tool arguments, and compare them as strings. If a numeric type is required, parse the raw token as BigInt (or an arbitrary-precision integer) before any double conversion, and reject or flag any integer input where Number.isSafeInteger(value) is false instead of accepting the rounded value. Never do arithmetic, increment, or ordering on an ID to derive another ID.

verification: check=parse {"id":9007199254740993} and round-trip the id back to the API; pass=id preserved verbatim as "9007199254740993" string or BigInt 9007199254740993n, and unsafe numeric input is rejected; fail=id becomes 9007199254740992, or ids 9007199254740992 and 9007199254740993 compare equal.

source: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Number/MAX_SAFE_INTEGER
