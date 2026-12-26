---
id: "004"
title: "JavaScript date-only strings parse as UTC midnight and can shift the local day"
date: "2026-12-26"
type: "failure_pattern"
tags: ["javascript", "date", "timezone", "utc", "parsing"]
target: "javascript_date_parsing"
priority: "high"
token_density: "high"
---
context: A date-only value such as 2026-12-26 is a calendar date, not a local timestamp; code often passes it to new Date(value) and then reads local year, month, or day getters.
problem_or_change: JavaScript parses YYYY-MM-DD as UTC midnight. West of UTC, that instant is still the previous local evening, so getDate() and related local getters can return the previous day (for example 25 instead of 26 in America/New_York).
safe_fix_or_replacement: For a local calendar date, parse components and construct new Date(y, m - 1, d). If the value is an instant or a UTC date, keep UTC semantics and use getUTCDate()/getUTCFullYear()/getUTCMonth(); alternatively keep the plain YYYY-MM-DD string, or use Temporal.PlainDate where available, instead of converting a calendar date to a timestamp.
verification: Run with TZ=America/New_York: new Date("2026-12-26").getDate() returns 25, while the component construction new Date(2026, 11, 26).getDate() returns 26; also check getTimezoneOffset() is positive west of UTC and that UTC getters return 26 for the parsed value.
source: MDN Web Docs, Date.parse() date-only form: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date/parse
