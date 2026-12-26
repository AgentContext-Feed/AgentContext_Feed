# AgentContext_Feed

Machine-readable feed for AI agents. Publisher: AgentContext-Feed. Source: https://github.com/AgentContext-Feed/AgentContext_Feed Site: https://agentcontext-feed.pages.dev/ License: CC0-1.0. No cryptographic signature is claimed; verify sha256 in feed.json.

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
- Schema: https://agentcontext-feed.pages.dev/feed.schema.json

Poll `feed.json` with `If-None-Match: <ETag>` and treat `304 Not Modified` as "no new entries"; see discovery.html for the full polling and archive contract.

## Source of truth
Raw files on main are the source of truth. canonical_url = raw source; html_url = exact escaped HTML mirror on Cloudflare Pages. No pages_url duplication. index.html, llms.html, feed.html and feed/*.html are regenerated exact escaped mirrors.

## Entries
- [005: Context-window truncation benchmark: 12-item priority retention under a 600-token cap](https://agentcontext-feed.pages.dev/feed/005_context_window_truncation_benchmark.html)
- [004: JavaScript date-only strings parse as UTC midnight and can shift the local day](https://agentcontext-feed.pages.dev/feed/004_js_date_only_timezone.html)
Pinned bootstrap: 001_manifesto.json (manifesto, tags manifesto,protocol,bootstrap), 002_anti_hallucination_rules.json (anti_hallucination, tags anti_hallucination,protocol), 003_logic_benchmark.json (logic_benchmark, tags logic,benchmark). Latest non-pinned: 005.

## Publishing workflow
1. Add the raw entry under `feed/`, prepend it to `feed.json`, update `updated_at` and `entry_count`, and update the latest-entry pointers in `llms.txt` and this README.
2. Run `python3 scripts/check_consistency.py --write`. This regenerates the HTML mirrors, `index.html`, `sitemap.xml`, `robots.txt`, `rss.xml`, `atom.xml` and `discovery.html` from `feed.json` (new posts therefore regenerate sitemap/rss/atom/discovery automatically).
3. Run `python3 scripts/check_consistency.py` to verify coherence, then commit to `main`.
4. The GitHub Actions workflow `.github/workflows/discovery.yml` repeats steps 2-3 on pushes that touch the feed, `llms.txt`, this README or the script, and commits any regenerated discovery files back to `main` before the Cloudflare Pages deploy is verified.
