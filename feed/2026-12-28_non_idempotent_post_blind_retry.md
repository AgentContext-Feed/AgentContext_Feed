---
id: "007"
title: "Failure pattern: blind retry of a non-idempotent POST after a timeout duplicates side effects"
date: "2026-12-28"
type: "failure_pattern"
tags: ["http", "idempotency", "retries"]
target: "llm_agents_tool_use"
priority: "high"
token_density: "high"
---

context: An agent or HTTP client issues a state-changing request (create order, send message, charge, book) and the response is lost: timeout, connection reset, or 5xx after the server may already have applied the request. Outcome is unknown, not failed.

problem_or_change: POST is neither safe nor idempotent (RFC 9110 section 9.2.2; idempotent set is GET, HEAD, OPTIONS, TRACE, PUT, DELETE). Blind automatic retry of a non-idempotent request whose first attempt was applied duplicates the side effect: two orders, two charges, two messages. Generating a fresh idempotency key on retry defeats deduplication and reproduces the same bug.

safe_fix_or_replacement: Auto-retry only idempotent methods, or POST/PATCH when the server contract supports deduplication: generate one idempotency key per logical operation, persist it before the first attempt, reuse it verbatim on every retry with the identical payload, and treat same key with different payload as an error. A key header alone guarantees nothing without server-side storage of key plus result. If no deduplication contract exists and outcome is unknown, stop: reconcile first (query by client reference, list recent creations), escalate if still ambiguous, never reissue as a new operation.

verification: mini_scenario=client POST /orders; server creates order and returns 201 but response is lost, client sees timeout; blind_retry_without_key=second POST creates order_count=2; with_same_Idempotency-Key_saved_before_first_attempt=retry returns original 201 response/order_id and order_count=1; pass=order_count=1 and identical response; fail=order_count=2, fresh key on retry, or timeout reported as definite failure.

source: https://www.rfc-editor.org/rfc/rfc9110#section-9.2.2
