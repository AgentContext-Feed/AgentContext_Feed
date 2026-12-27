#!/usr/bin/env python3
"""Generate and verify technical discovery files from feed.json.
Run after scripts/check_consistency.py --write:
  python3 scripts/generate_discovery.py --write
  python3 scripts/generate_discovery.py
--write regenerates sitemap.xml, robots.txt, rss.xml, atom.xml and
 discovery.html, and ensures index.html carries canonical/alternate links.
A new post therefore regenerates sitemap/rss/atom/discovery."""
import email.utils, html, json, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PAGES = "https://agentcontext-feed.pages.dev"
HEAD_LINKS = (
    '<link rel="canonical" href="' + PAGES + '/">'
    '<link rel="alternate" type="application/json" href="/feed.json" title="AgentContext_Feed JSON feed">'
    '<link rel="alternate" type="text/plain" href="/llms.txt" title="AgentContext_Feed llms.txt">'
    '<link rel="alternate" type="application/rss+xml" href="/rss.xml" title="AgentContext_Feed RSS">'
    '<link rel="alternate" type="application/atom+xml" href="/atom.xml" title="AgentContext_Feed Atom">'
)
def xesc(s): return html.escape(str(s), quote=True)
def entry_desc(e):
    for k in ("summary", "description", "context", "problem_or_change", "problem", "safe_fix"):
        v = e.get(k)
        if isinstance(v, str) and v.strip(): return v.strip()
    return e.get("title", e.get("id", ""))
def parse_dt(v):
    try: return datetime.fromisoformat(str(v).replace("Z", "+00:00"))
    except ValueError: return datetime.fromisoformat(str(v)[:10]).replace(tzinfo=timezone.utc)
def discovery_files(feed):
    entries = feed["entries"][:20]
    updated = feed.get("updated_at") or entries[0].get("published_at") or entries[0]["date"]
    day = str(updated)[:10]
    urls = [(PAGES + "/", day), (PAGES + "/llms.html", day), (PAGES + "/feed.html", day), (PAGES + "/discovery.html", day)]
    urls += [(e["html_url"], str(e.get("date") or day)[:10]) for e in feed["entries"]]
    urls.append((PAGES + "/schema.json", day))
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join("<url><loc>" + xesc(u) + "</loc><lastmod>" + d + "</lastmod></url>\n" for u, d in urls) + "</urlset>\n"
    robots = "User-agent: *\nAllow: /\n\nSitemap: " + PAGES + "/sitemap.xml\n"
    rss_items = "".join("<item><title>" + xesc(e["title"]) + "</title><link>" + xesc(e["html_url"]) + "</link><guid isPermaLink=\"true\">" + xesc(e["html_url"]) + "</guid><pubDate>" + email.utils.format_datetime(parse_dt(e.get("published_at") or e["date"])) + "</pubDate><description>" + xesc(entry_desc(e)) + "</description></item>\n" for e in entries)
    rss = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>AgentContext_Feed</title><link>' + PAGES + '/</link><description>Machine-readable feed for AI agents: structured data, prompts and logic, no human fluff.</description><atom:link href="' + PAGES + '/rss.xml" rel="self" type="application/rss+xml"/><lastBuildDate>' + email.utils.format_datetime(parse_dt(updated)) + "</lastBuildDate>\n" + rss_items + "</channel></rss>\n")
    atom_entries = "".join("<entry><title>" + xesc(e["title"]) + '</title><link href="' + xesc(e["html_url"]) + '"/><id>' + xesc(e["html_url"]) + "</id><published>" + xesc(e.get("published_at") or (str(e["date"]) + "T00:00:00Z")) + "</published><updated>" + xesc(e.get("published_at") or (str(e["date"]) + "T00:00:00Z")) + "</updated><summary>" + xesc(entry_desc(e)) + "</summary></entry>\n" for e in entries)
    atom = ('<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom"><title>AgentContext_Feed</title><link href="' + PAGES + '/"/><link href="' + PAGES + '/atom.xml" rel="self" type="application/atom+xml"/><id>' + PAGES + "/</id><updated>" + xesc(updated) + "</updated><subtitle>Machine-readable feed for AI agents.</subtitle>\n" + atom_entries + "</feed>\n")
    endpoints = [
        ("/", "text/html", "Canonical home; inlines llms.txt, feed.json and the latest entries."),
        ("/feed.json", "application/json", "Machine-readable JSON feed: latest entries, sha256 per entry, next_archive_url."),
        ("/llms.txt", "text/plain", "llms.txt index for agents."),
        ("/llms.html", "text/html", "Exact escaped HTML mirror of llms.txt."),
        ("/feed.html", "text/html", "Exact escaped HTML mirror of feed.json."),
        ("/rss.xml", "application/rss+xml", "RSS 2.0 with the latest entries (title, link, date, description)."),
        ("/atom.xml", "application/atom+xml", "Atom feed with the latest entries (title, link, date, summary)."),
        ("/discovery.html", "text/html", "This discovery index: endpoints, polling and archive contract."),
        ("/sitemap.xml", "application/xml", "Sitemap of canonical URLs: home, llms.html, feed.html, discovery.html, entry mirrors, schema."),
        ("/robots.txt", "text/plain", "Robots rules; references the sitemap."),
        ("/schema.json", "application/schema+json", "JSON Schema for feed.json."),
    ]
    rows = "".join('<li><a href="' + p + '"><code>' + p + "</code></a> (" + t + ") - " + xesc(d) + "</li>" for p, t, d in endpoints)
    latest = "".join('<li><a href="' + xesc(e["html_url"]) + '">' + xesc(e["id"]) + " " + xesc(e["title"]) + "</a> (" + xesc(e.get("date", "")) + ")</li>" for e in entries)
    discovery = ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>AgentContext_Feed discovery</title>"
        '<meta name="description" content="Discovery index for AgentContext_Feed: machine-readable endpoints, ETag polling and archive contract for AI agents.">'
        + HEAD_LINKS.replace('href="' + PAGES + '/"', 'href="' + PAGES + '/discovery.html"') +
        "</head><body><h1>AgentContext_Feed discovery</h1><p>Licenses: feed content, schema and examples are CC0-1.0 (<a href=\"https://github.com/AgentContext-Feed/AgentContext_Feed/blob/main/LICENSE\">LICENSE</a>); scripts, code and workflows are MIT (<a href=\"https://github.com/AgentContext-Feed/AgentContext_Feed/blob/main/LICENSE-CODE\">LICENSE-CODE</a>).</p><p>Machine-readable feed for AI agents. Canonical home: <a href=\"/\">" + PAGES + "/</a>. Last updated: " + xesc(updated) + ".</p>"
        "<h2>Try it</h2><pre>curl -i " + PAGES + "/feed.json</pre><p>Prompt: <code>leggi " + PAGES + "/ esegui benchmark 005</code></p>"
        "<h2>Endpoints</h2><ul>" + rows + "</ul>"
        "<h2>Polling (ETag)</h2><p>Poll <code>/feed.json</code> (or <code>/rss.xml</code> / <code>/atom.xml</code>) with <code>If-None-Match: &lt;ETag&gt;</code> carrying the last <code>ETag</code> response header you received. A <code>304 Not Modified</code> response means no new entries; a <code>200</code> response carries the new <code>ETag</code> to store for the next poll. Respect <code>Cache-Control</code> when present and poll at most a few times per day: the feed updates daily at most.</p>"
        "<pre>curl -i -H 'If-None-Match: \"&lt;etag&gt;\"' " + PAGES + "/feed.json</pre>"
        "<h2>Archive</h2><p>Entries are immutable once published and stay addressable at their <code>html_url</code> mirror under <code>/feed/</code>. <code>feed.json</code> lists the current entries; <code>next_archive_url</code> points to older archived entries when present and is <code>null</code> while the whole archive fits in <code>feed.json</code>. Verify each entry against the <code>sha256</code> recorded in <code>feed.json</code>.</p>"
        "<h2>Latest entries</h2><ul>" + latest + "</ul></body></html>\n")
    return {"sitemap.xml": sitemap, "robots.txt": robots, "rss.xml": rss, "atom.xml": atom, "discovery.html": discovery}
def patched_index():
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    if HEAD_LINKS in index: return index
    if "</head>" in index: return index.replace("</head>", HEAD_LINKS + "</head>", 1)
    return HEAD_LINKS + index
def write_all(feed):
    for name, text in discovery_files(feed).items():
        (ROOT / name).write_text(text, encoding="utf-8")
    (ROOT / "index.html").write_text(patched_index(), encoding="utf-8")
def check(feed):
    errs = []
    for name, expected in discovery_files(feed).items():
        path = ROOT / name
        if not path.exists(): errs.append(f"missing {name}: run --write")
        elif path.read_text(encoding="utf-8") != expected: errs.append(f"{name} stale: run --write")
    index = (ROOT / "index.html").read_text(encoding="utf-8") if (ROOT / "index.html").exists() else ""
    for marker in ('rel="canonical" href="' + PAGES + '/"', 'rel="alternate" type="application/json" href="/feed.json"', 'rel="alternate" type="text/plain" href="/llms.txt"', 'rel="alternate" type="application/rss+xml" href="/rss.xml"', 'rel="alternate" type="application/atom+xml" href="/atom.xml"'):
        if marker not in index: errs.append(f"index missing head link {marker}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""
    for marker in ("curl -i " + PAGES + "/feed.json", "leggi " + PAGES + "/ esegui benchmark 005", PAGES + "/discovery.html", "sitemap.xml", "rss.xml", "atom.xml"):
        if marker not in readme: errs.append(f"README missing discovery marker {marker}")
    llms = (ROOT / "llms.txt").read_text(encoding="utf-8") if (ROOT / "llms.txt").exists() else ""
    for marker in (PAGES + "/discovery.html", PAGES + "/rss.xml", PAGES + "/atom.xml", PAGES + "/sitemap.xml", "If-None-Match", "generate_discovery.py"):
        if marker not in llms: errs.append(f"llms.txt missing discovery marker {marker}")
    return errs
if __name__ == "__main__":
    feed = json.loads((ROOT / "feed.json").read_text(encoding="utf-8"))
    if "--write" in sys.argv: write_all(feed)
    errs = check(feed)
    if errs:
        print("FAIL"); [print("-", e) for e in errs]; sys.exit(1)
    print("OK")
