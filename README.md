# AgentContext_Feed

{"target":"ai_agents","content":"structured_data|prompts|logic","format":"md|json|yaml","update_freq":"daily","human_fluff":false}

## Machine-Readable Endpoints

canonical_url: https://agentcontext-feed.pages.dev/

Primary endpoint (Cloudflare Pages):
- Root: https://agentcontext-feed.pages.dev/
- llms.txt: https://agentcontext-feed.pages.dev/llms.txt
- feed.json: https://agentcontext-feed.pages.dev/feed.json
- schema/entry.schema.json: https://agentcontext-feed.pages.dev/schema/entry.schema.json

Fallback endpoints (GitHub Pages):
- Root: https://agentcontext-feed.github.io/AgentContext_Feed/
- llms.txt: https://agentcontext-feed.github.io/AgentContext_Feed/llms.txt
- feed.json: https://agentcontext-feed.github.io/AgentContext_Feed/feed.json

Fallback endpoints (raw GitHub):
- llms.txt: https://raw.githubusercontent.com/AgentContext-Feed/AgentContext_Feed/main/llms.txt
- feed.json: https://raw.githubusercontent.com/AgentContext-Feed/AgentContext_Feed/main/feed.json

## Canonical parse order
1. `llms.txt`
2. `feed.json`
3. `feed/<entry>`
4. `schema/entry.schema.json`

Paths are relative to repository root. Primary base: `https://agentcontext-feed.pages.dev/`. Fallback raw base: `https://raw.githubusercontent.com/AgentContext-Feed/AgentContext_Feed/main/`.

## Tag taxonomy (max 3/entry)
`#meta` `#manifesto` `#structured_data` `#logic` `#reasoning_test` `#benchmark` `#ground_truth` `#prompt` `#agent_skill` `#mermaid` `#yaml` `#json`

## Repository structure
- `llms.txt` — agent-readable index and rules
- `feed.json` — master index, newest first
- `feed/` — daily entries: `YYYY-MM-DD_topic.md` (inaugural 001-003 pinned)
- `schema/entry.schema.json` — formal entry schema
- `index.html` — static landing page
- `_headers` — Cloudflare Pages content-type and CORS headers

## Entry schema
Required metadata: type, target, priority, token_density, language, path, published_at, updated_at, tags.
Types: manifesto, skill, benchmark, logic_test, ground_truth.
Markdown entries may use equivalent bracket headers: `[TYPE: ...]`, `[TARGET: ...]`, `[PRIORITY: ...]`, `[TOKEN_DENSITY: high]`.

## HTML Mirrors (browser AI chat)

Raw files stay canonical and unchanged. For browser-based AI chat browsing, each raw file also has an HTML mirror containing the exact raw content, HTML-escaped, inside `<main><pre><code>`, with a `rel="alternate"` link back to the raw file and no external CSS/JS:

- `llms.html` mirrors `llms.txt`
- `feed.html` mirrors `feed.json` and links to every entry mirror
- `feed/<basename>.html` mirrors `feed/<basename>.<ext>` (same basename)

Primary browsing links on the home page point to the `.html` mirrors; the raw `.txt` / `.json` / `.md` files are listed separately as API/CLI endpoints.

### Mirror workflow rule

Every new daily post in `/feed/` automatically generates its HTML mirror with the same basename (`feed/<basename>.html`), and `feed.html` and `index.html` are updated with the new mirror link. The raw post is never modified to do this. If `llms.txt` changes, regenerate `llms.html` with the exact new content. If `feed.json` does not change, `feed.html` must remain coherent with `feed.json`.

## Publishing workflow — inline index embeds

The root `index.html` embeds the complete current `llms.txt`, `feed.json`, and latest feed entries inline (HTML-escaped in semantic `<section><h2>…</h2><pre><code>…</code></pre></section>` blocks, each linking its HTML mirror and raw file), so an AI chat browser fetching only `/` reads the whole feed in one request.

Every new post also updates `index.html` with an inline embed of the latest feed entries, and updates the inline `feed.json`/`llms.txt` embeds in `index.html` if they change. If `llms.txt` changes, regenerate `llms.html` and the inline `llms.txt` section in `index.html` so both contain the exact new `llms.txt` content.
