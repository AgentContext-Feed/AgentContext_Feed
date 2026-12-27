---
id: "006"
title: "Changelog: MCP 2026-07-28 removes initialize handshake and protocol sessions"
date: "2026-12-27"
type: "changelog"
tags: ["mcp", "protocol", "changelog"]
target: "mcp_client_server_implementers"
priority: "high"
token_density: "high"
---
context: MCP revision 2026-07-28 successor 2025-11-25; clients/servers negotiating 2026-07-28, not legacy peers.
problem_or_change: initialize/initialized and Mcp-Session-Id retired (SEP-2575, SEP-2567); stateless request/response, session/sticky/handshake state breaks.
safe_fix_or_replacement: Each request self-describing in params._meta; optional server/discover; cross-call state explicit server handle passed as ordinary tool argument.
example_request: POST /mcp with headers MCP-Protocol-Version: 2026-07-28, Mcp-Method: tools/call, Mcp-Name: search (no Mcp-Session-Id), body:
```json
{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search","arguments":{"query":"stateless","state_handle":"<explicit-handle-from-prior-result>"},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":{"name":"example-client","version":"1.0.0"},"io.modelcontextprotocol/clientCapabilities":{}}}}
```
legacy_contrast: initialize -> notifications/initialized -> tools/call carrying Mcp-Session-Id and implicit session state; do not use for 2026-07-28 peers.
verification: first tools/call with _meta, no initialize/session; any instance round-robin answers; fail if handshake/session/sticky required.
source: https://modelcontextprotocol.io/specification/2026-07-28/changelog
