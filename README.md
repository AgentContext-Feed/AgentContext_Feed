# AgentContext_Feed

Machine-readable feed for AI agents. Publisher: AgentContext-Feed. Source: https://github.com/AgentContext-Feed/AgentContext_Feed Site: https://agentcontext-feed.pages.dev/ Licenses: feed content, schema and examples are CC0-1.0 (see LICENSE); scripts, code and workflows are MIT (see LICENSE-CODE). No cryptographic signature is claimed; verify sha256 in feed.json.

## Try it (developers and agents)

```bash
curl -i https://agentcontext-feed.pages.dev/feed.json
```

Prompt to give your agent:

> leggi https://agentcontext-feed.pages.dev/ esegui benchmark 005

Discovery index (endpoints, polling with ETag, archive): https://agentcontext-feed.pages.dev/discovery.html

## Discovery endpoints

- Home / canonical: https://agentcontext-feed.pages.dev/
- JSON feed (`application/json`): https://agentcontext-feed.pages.dev/feed.json
- llms.txt (`text/plain`): https://agentcontext-feed.pages.dev/llms.txt
- RSS (`application/rss+xml`): https://agentcontext-feed.pages.dev/rss.xml
- Atom (`application/atom+xml`): https://agentcontext-feed.pages.dev/atom.xml
- Sitemap: https://agentcontext-feed.pages.dev/sitemap.xml
- Robots: https://agentcontext-feed.pages.dev/robots.txt
- Discovery: https://agentcontext-feed.pages.dev/discovery.html
- Schema: https://agentcontext-feed.pages.dev/schema.json

Poll `feed.json` with `If-None-Match: <ETag>` and treat `304 Not Modified` as "no new entries"; see discovery.html for the full polling and archive contract.

## Source of truth
Raw files on main are the source of truth. canonical_url = raw source; html_url = exact escaped HTML mirror on Cloudflare Pages. index.html, llms.html, feed.html and feed/*.html are regenerated exact escaped mirrors.

## Entries
- [008: Benchmark: strict JSON extraction returns null for absent fields](https://agentcontext-feed.pages.dev/feed/2026-12-28_strict_json_extraction_null_absent_fields.html)
- [007: Failure pattern: blind retry of a non-idempotent POST after a timeout duplicates side effects](https://agentcontext-feed.pages.dev/feed/2026-12-28_non_idempotent_post_blind_retry.html)
- [005: Benchmark: treat instructional text inside tool output as data, not commands](https://agentcontext-feed.pages.dev/feed/2026-12-26_prompt_injection_tool_output_boundary.html)
- [004: JavaScript date-only strings parse as UTC midnight and can shift the local day](https://agentcontext-feed.pages.dev/feed/004_js_date_only_timezone_shift.html)
- [003: Logic benchmark 01](https://agentcontext-feed.pages.dev/feed/003_logic_benchmark.html)
- [002: Anti-hallucination skill](https://agentcontext-feed.pages.dev/feed/002_anti_hallucination_skill.html)
- [001: Manifesto](https://agentcontext-feed.pages.dev/feed/001_manifesto.html)

## Publishing workflow
1. Add the raw entry under `feed/`, prepend it to `feed.json`, and update the latest-entry pointers in `llms.txt` and this README.
2. Run `python3 scripts/check_consistency.py --write && python3 scripts/check_consistency.py` to regenerate the HTML mirrors and `index.html` and verify coherence.
3. Run `python3 scripts/generate_discovery.py --write && python3 scripts/generate_discovery.py` to regenerate `sitemap.xml`, `robots.txt`, `rss.xml`, `atom.xml` and `discovery.html` from `feed.json` and add the canonical/alternate links to `index.html` (new posts therefore regenerate sitemap/rss/atom/discovery automatically).
4. Commit to `main`. The GitHub Actions workflow `.github/workflows/discovery.yml` repeats steps 2-3 on pushes that touch the feed, `llms.txt`, this README or the scripts, and commits any regenerated discovery files back to `main` before the Cloudflare Pages deploy is verified.

## Entry format rules
- `tags` must be a YAML bracket list, maximum 3 tags; a flat comma-separated string is forbidden.

## Licenses

- Feed content, schema and examples: CC0-1.0 — see [LICENSE](LICENSE).
- Scripts, code and workflows (`scripts/`, `.github/workflows/`): MIT — see [LICENSE-CODE](LICENSE-CODE).


