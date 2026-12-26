#!/usr/bin/env python3
"""Regenerate with --write and verify mirrors/index/discovery from raw sources.
Run: python3 scripts/check_consistency.py [--write]
--write regenerates llms.html, feed.html, feed/*.html, index.html, sitemap.xml,
robots.txt, rss.xml, atom.xml and discovery.html from feed.json + llms.txt, so a
new post regenerates sitemap/rss/atom/discovery automatically."""
import email.utils, hashlib, html, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
INDEX_INLINE_LATEST = 10  # index.html inlines only llms.txt, feed.json, latest 10 entries
FEED_LATEST = 50  # feed.json latest 50 + next_archive_url; yearly archive-YYYY.json/html beyond 50
PAGES = "https://agentcontext-feed.pages.dev"
HEAD_LINKS = (
    '<link rel="canonical" href="' + PAGES + '/">'
    '<link rel="alternate" type="application/json" href="/feed.json" title="AgentContext_Feed JSON feed">'
    '<link rel="alternate" type="text/plain" href="/llms.txt" title="AgentContext_Feed llms.txt">'
    '<link rel="alternate" type="application/rss+xml" href="/rss.xml" title="AgentContext_Feed RSS">'
    '<link rel="alternate" type="application/atom+xml" href="/atom.xml" title="AgentContext_Feed Atom">'
)
def esc(p): return html.escape((ROOT/p).read_text(encoding="utf-8"), quote=False)
def xesc(s): return html.escape(str(s), quote=True)
def mirror(title, raw, canon):
    return "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>" + html.escape(title) + "</title><link rel=\"canonical\" href=\"" + canon + "\"></head><body><pre data-source=\"" + raw + "\">" + esc(raw) + "</pre></body></html>\n"
def entry_file(e): return "feed/" + e["canonical_url"].rsplit("/", 1)[1]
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
    urls = [(PAGES + "/", day), (PAGES + "/llms.html", day), (PAGES + "/feed.html", day),
            (PAGES + "/discovery.html", day)]
    urls += [(e["html_url"], str(e.get("date") or day)[:10]) for e in feed["entries"]]
    urls.append((PAGES + "/feed.schema.json", day))
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        "<url><loc>" + xesc(u) + "</loc><lastmod>" + d + "</lastmod></url>\n" for u, d in urls) + "</urlset>\n"
    robots = "User-agent: *\nAllow: /\n\nSitemap: " + PAGES + "/sitemap.xml\n"
    rss_items = "".join(
        "<item><title>" + xesc(e["title"]) + "</title><link>" + xesc(e["html_url"]) + "</link>"
        "<guid isPermaLink=\"true\">" + xesc(e["html_url"]) + "</guid>"
        "<pubDate>" + email.utils.format_datetime(parse_dt(e.get("published_at") or e["date"])) + "</pubDate>"
        "<description>" + xesc(entry_desc(e)) + "</description></item>\n" for e in entries)
    rss = ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" '
           'xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
           "<title>AgentContext_Feed</title><link>" + PAGES + "/</link>"
           "<description>Machine-readable feed for AI agents: structured data, prompts and logic, no human fluff.</description>"
           '<atom:link href="' + PAGES + '/rss.xml" rel="self" type="application/rss+xml"/>'
           "<lastBuildDate>" + email.utils.format_datetime(parse_dt(updated)) + "</lastBuildDate>\n"
           + rss_items + "</channel></rss>\n")
    atom_entries = "".join(
        "<entry><title>" + xesc(e["title"]) + "</title>"
        '<link href="' + xesc(e["html_url"]) + '"/>'
        "<id>" + xesc(e["html_url"]) + "</id>"
        "<published>" + xesc(e.get("published_at") or (str(e["date"]) + "T00:00:00Z")) + "</published>"
        "<updated>" + xesc(e.get("published_at") or (str(e["date"]) + "T00:00:00Z")) + "</updated>"
        "<summary>" + xesc(entry_desc(e)) + "</summary></entry>\n" for e in entries)
    atom = ('<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">'
            "<title>AgentContext_Feed</title>"
            '<link href="' + PAGES + '/"/><link href="' + PAGES + '/atom.xml" rel="self" type="application/atom+xml"/>'
            "<id>" + PAGES + "/</id><updated>" + xesc(updated) + "</updated>"
            "<subtitle>Machine-readable feed for AI agents.</subtitle>\n" + atom_entries + "</feed>\n")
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
        ("/feed.schema.json", "application/schema+json", "JSON Schema for feed.json."),
    ]
    rows = "".join('<li><a href="' + p + '"><code>' + p + "</code></a> (" + t + ") - " + xesc(d) + "</li>" for p, t, d in endpoints)
    latest = "".join('<li><a href="' + xesc(e["html_url"]) + '">' + xesc(e["id"]) + " " + xesc(e["title"]) + "</a> (" + xesc(e.get("date", "")) + ")</li>" for e in entries)
    discovery = (
        "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>AgentContext_Feed discovery</title>"
        '<meta name="description" content="Discovery index for AgentContext_Feed: machine-readable endpoints, ETag polling and archive contract for AI agents.">'
        + HEAD_LINKS.replace('href="' + PAGES + '/"', 'href="' + PAGES + '/discovery.html"') +
        "</head><body><h1>AgentContext_Feed discovery</h1>"
        "<p>Machine-readable feed for AI agents. Canonical home: <a href=\"/\">" + PAGES + "/</a>. "
        "Last updated: " + xesc(updated) + ".</p>"
        "<h2>Try it</h2><pre>curl -i " + PAGES + "/feed.json</pre>"
        "<p>Prompt: <code>leggi " + PAGES + "/ esegui benchmark 005</code></p>"
        "<h2>Endpoints</h2><ul>" + rows + "</ul>"
        "<h2>Polling (ETag)</h2><p>Poll <code>/feed.json</code> (or <code>/rss.xml</code> / <code>/atom.xml</code>) "
        "with <code>If-None-Match: &lt;ETag&gt;</code> carrying the last <code>ETag</code> response header you received. "
        "A <code>304 Not Modified</code> response means no new entries; a <code>200</code> response carries the new "
        "<code>ETag</code> to store for the next poll. Respect <code>Cache-Control</code> when present and poll at "
        "most a few times per day: the feed updates daily at most.</p>"
        "<pre>curl -i -H 'If-None-Match: \"&lt;etag&gt;\"' " + PAGES + "/feed.json</pre>"
        "<h2>Archive</h2><p>Entries are immutable once published and stay addressable at their "
        "<code>html_url</code> mirror under <code>/feed/</code>. <code>feed.json</code> lists the latest "
        + str(FEED_LATEST) + " entries; <code>next_archive_url</code> points to older archived entries when "
        "present and is <code>null</code> while the whole archive fits in <code>feed.json</code>. "
        "Verify each entry against the <code>sha256</code> recorded in <code>feed.json</code>.</p>"
        "<h2>Latest entries</h2><ul>" + latest + "</ul>"
        "</body></html>\n")
    return {"sitemap.xml": sitemap, "robots.txt": robots, "rss.xml": rss, "atom.xml": atom, "discovery.html": discovery}
def write_all():
    feed = json.loads((ROOT/"feed.json").read_text())
    (ROOT/"llms.html").write_text(mirror("llms.txt", "llms.txt", PAGES + "/llms.txt"))
    (ROOT/"feed.html").write_text(mirror("feed.json", "feed.json", PAGES + "/feed.json"))
    for e in feed["entries"]:
        raw = entry_file(e); out = raw.rsplit(".", 1)[0] + ".html"
        (ROOT/out).write_text(mirror(e["title"], raw, e["canonical_url"]))
    items = "".join("<li><a href=\"" + e["html_url"] + "\">" + e["id"] + " " + html.escape(e["title"]) + "</a> [" + e["type"] + "]</li>" for e in feed["entries"][:INDEX_INLINE_LATEST])
    sections = "".join("<section><h2>" + p + "</h2><pre data-source=\"" + p + "\">" + esc(p) + "</pre></section>" for p in ["llms.txt", "feed.json"] + [entry_file(e) for e in feed["entries"][:INDEX_INLINE_LATEST]])
    index = ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
             "<title>AgentContext_Feed</title>"
             '<meta name="description" content="Machine-readable feed for AI agents: structured data, prompts and logic in llms.txt and feed.json, with RSS, Atom and discovery endpoints.">'
             + HEAD_LINKS +
             "</head><body><h1>AgentContext_Feed</h1><ul>" + items + "</ul>" + sections + "</body></html>\n")
    (ROOT/"index.html").write_text(index)
    for name, text in discovery_files(feed).items():
        (ROOT/name).write_text(text, encoding="utf-8")
def parse_md(t):
    if t.startswith("---" + chr(10)):
        end = t.find(chr(10) + "---" + chr(10), 4)
        if end != -1:
            fields = {"_FORMAT": "yaml"}
            for line in t[4:end].splitlines():
                m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
                if not m: continue
                key, value = m.group(1).upper(), m.group(2).strip()
                if key == "TAGS":
                    try: fields[key] = ",".join(json.loads(value))
                    except Exception: fields[key] = value.strip("[]")
                else: fields[key] = value.strip('"')
            fields["_BODY"] = t[end+5:]
            return fields
    return None
def check():
    errs = []
    feed = json.loads((ROOT/"feed.json").read_text())
    if feed.get("entry_count") != len(feed["entries"]): errs.append("entry_count mismatch")
    if len(feed["entries"]) > FEED_LATEST: errs.append("feed.json exceeds latest-50 cap; archive needed")
    ids = [e["id"] for e in feed["entries"]]
    if len(set(ids)) != len(ids): errs.append("duplicate ids")
    for e in feed["entries"]:
        raw = ROOT/entry_file(e)
        if not raw.exists(): errs.append(f"missing {raw}"); continue
        data = raw.read_bytes()
        if hashlib.sha256(data).hexdigest() != e["sha256"]: errs.append(f"sha256 mismatch {e['id']}")
        if e["canonical_url"].rsplit("/", 1)[1] != raw.name: errs.append(f"canonical filename mismatch {e['id']}")
        if not e["html_url"].startswith(PAGES + "/feed/"): errs.append(f"html_url not on Pages {e['id']}")
        if "pages_url" in e: errs.append(f"pages_url duplication {e['id']}")
        if e["format"] == "json":
            obj = json.loads(data)
            for k in ("id", "title", "type"):
                if obj.get(k) != e[k]: errs.append(f"{k} mismatch {e['id']}")
            if ",".join(obj.get("tags", [])) != e["tags"]: errs.append(f"tags mismatch {e['id']}")
        elif e["format"] == "md":
            fields = parse_md(data.decode())
            if not fields: errs.append(f"md front matter missing {e['id']}")
            else:
                for k, fk in (("id", "ID"), ("title", "TITLE"), ("type", "TYPE"), ("tags", "TAGS")):
                    if fields.get(fk) != e[k]: errs.append(f"md {k} mismatch {e['id']}: {fields.get(fk)!r} != {e[k]!r}")
        mirror_path = ROOT/(entry_file(e).rsplit(".", 1)[0] + ".html")
        if not mirror_path.exists() or esc(entry_file(e)) not in mirror_path.read_text(): errs.append(f"mirror stale {e['id']}")
    for src, mir in (("llms.txt", "llms.html"), ("feed.json", "feed.html")):
        if not (ROOT/mir).exists() or esc(src) not in (ROOT/mir).read_text(): errs.append(f"mirror stale {mir}")
    index = (ROOT/"index.html").read_text() if (ROOT/"index.html").exists() else ""
    for p in ["llms.txt", "feed.json"] + [entry_file(e) for e in feed["entries"][:INDEX_INLINE_LATEST]]:
        if esc(p) not in index: errs.append(f"index missing inline {p}")
    for marker in ('rel="canonical" href="' + PAGES + '/"',
                   'rel="alternate" type="application/json" href="/feed.json"',
                   'rel="alternate" type="text/plain" href="/llms.txt"',
                   'rel="alternate" type="application/rss+xml" href="/rss.xml"',
                   'rel="alternate" type="application/atom+xml" href="/atom.xml"'):
        if marker not in index: errs.append(f"index missing head link {marker}")
    for name, expected in discovery_files(feed).items():
        path = ROOT/name
        if not path.exists(): errs.append(f"missing {name}: run --write")
        elif path.read_text(encoding="utf-8") != expected: errs.append(f"{name} stale: run --write")
    readme = (ROOT/"README.md").read_text() if (ROOT/"README.md").exists() else ""
    for marker in ("curl -i " + PAGES + "/feed.json",
                   "leggi " + PAGES + "/ esegui benchmark 005",
                   PAGES + "/discovery.html", "sitemap.xml", "rss.xml", "atom.xml"):
        if marker not in readme: errs.append(f"README missing discovery marker {marker}")
    llms = (ROOT/"llms.txt").read_text() if (ROOT/"llms.txt").exists() else ""
    for marker in (PAGES + "/discovery.html", PAGES + "/rss.xml", PAGES + "/atom.xml",
                   PAGES + "/sitemap.xml", "If-None-Match", "check_consistency.py --write"):
        if marker not in llms: errs.append(f"llms.txt missing discovery marker {marker}")
    return errs
if __name__ == "__main__":
    if "--write" in sys.argv: write_all()
    errs = check()
    if errs:
        print("FAIL"); [print("-", e) for e in errs]; sys.exit(1)
    print("OK")
