#!/usr/bin/env python3
"""Regenerate with --write and verify mirrors/index from raw sources.
Run: python3 scripts/check_consistency.py [--write]

Invariants enforced here:
- every entry file under feed/ is indexed exactly once in feed.json
  (an index that silently skips an entry is an error);
- llms.txt and README.md list every entry (001-008 and beyond);
- sha256 is the hash of the entry file, answer_sha256 is the hash of
  the benchmark's canonical answer string: never the same field;
- one schema definition: schema/feed.schema.json, with the entry
  definition under $defs/entry (entry.schema.json only references it);
- index.html shows the latest 10 entries as a readable list, without
  inlining llms.txt, feed.json or every entry body again.
"""
import hashlib, html, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
INDEX_LATEST = 10
PAGES = "https://agentcontext-feed.pages.dev"
REPO = "https://github.com/AgentContext-Feed/AgentContext_Feed"
ANSWER_RE = re.compile(r"answer_sha256=([0-9a-f]{64})")

def esc(p): return html.escape((ROOT / p).read_text())
def mirror(title, raw, canon):
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<title>{html.escape(title)}</title><link rel=\"canonical\" href=\"{canon}\">"
            f"<link rel=\"alternate\" type=\"text/plain\" href=\"{raw}\"></head><body>"
            f"<nav><a href=\"/\">home</a> <a href=\"/llms.txt\">llms.txt</a> "
            f"<a href=\"/feed.json\">feed.json</a> <a href=\"/trust.html\">trust</a></nav>"
            f"<pre>{esc(raw.lstrip('/')) if not raw.startswith('http') else ''}</pre></body></html>\n")
def entry_file(e): return "feed/" + e["canonical_url"].rsplit("/", 1)[-1]
def disk_entry_files():
    return sorted("feed/" + p.name for p in (ROOT / "feed").iterdir()
                  if p.suffix in (".md", ".json"))
def normalize_benchmark(e):
    p = ROOT / entry_file(e); t = p.read_text()
    if e.get("type") == "benchmark":
        t2 = re.sub(r"(?<![\w-])sha256=([0-9a-f]{64})", r"answer_sha256=\1", t)
        if t2 != t: p.write_text(t2); t = t2
    return t
def entries_block(feed, style):
    lines = []
    for e in feed["entries"]:
        f = entry_file(e)
        if style == "md":
            lines.append(f"- [{e['id']} {e['title']}] ({f}) \u2014 {e['type']}, {e['date']}".replace("](", "]("))
        else:
            lines.append(f"- {e['id']} {e['title']}: {PAGES}/{f} ({e['type']}, {e['date']})")
    return "\n".join(lines)
def upsert_block(path, block):
    t = (ROOT / path).read_text()
    start, end = "<!-- entries:start -->", "<!-- entries:end -->"
    seg = start + "\n" + block + "\n" + end
    if start in t and end in t:
        t = re.sub(re.escape(start) + r".*?" + re.escape(end), seg, t, flags=re.S)
    else:
        t = t.rstrip() + "\n\n" + seg + "\n"
    (ROOT / path).write_text(t)
def write_all():
    feed = json.loads((ROOT / "feed.json").read_text())
    for e in feed["entries"]:
        t = normalize_benchmark(e)
        e["sha256"] = hashlib.sha256((ROOT / entry_file(e)).read_bytes()).hexdigest()
        m = ANSWER_RE.search(t)
        if e.get("type") == "benchmark" and m:
            e["answer_sha256"] = m.group(1)
        elif e.get("type") != "benchmark":
            e.pop("answer_sha256", None)
    (ROOT / "feed.json").write_text(json.dumps(feed, indent=2, ensure_ascii=False) + "\n")
    upsert_block("llms.txt", entries_block(feed, "txt"))
    upsert_block("README.md", entries_block(feed, "md"))
    (ROOT / "llms.html").write_text(mirror("llms.txt", "/llms.txt", PAGES + "/llms.txt"))
    (ROOT / "feed.html").write_text(mirror("feed.json", "/feed.json", PAGES + "/feed.json"))
    for e in feed["entries"]:
        raw = entry_file(e); out = raw.rsplit(".", 1)[0] + ".html"
        (ROOT / out).write_text(mirror(e["title"], "/" + raw, e["html_url"]))
    latest = feed["entries"][:INDEX_LATEST]
    items = "".join(
        f'<li data-entry="{e["id"]}"><a href="{e["html_url"]}">{e["id"]} {html.escape(e["title"])}</a>'
        f' <span>{e["date"]} \u00b7 {e["type"]} \u00b7 {html.escape(", ".join(e.get("tags", [])))}</span>'
        f'<p>{html.escape(e.get("summary", ""))}</p>'
        f'<a href="{e["canonical_url"]}">raw</a> <a href="{e["html_url"]}">html</a></li>\n'
        for e in latest)
    index = ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
             "<title>AgentContext_Feed</title>"
             f'<link rel="canonical" href="{PAGES}/">'
             '<link rel="alternate" type="text/plain" href="/llms.txt">'
             '<link rel="alternate" type="application/json" href="/feed.json"></head><body>'
             "<h1>AgentContext_Feed</h1>"
             "<p>Structured, machine-readable context entries for AI agents. "
             "Latest 10 entries below; the complete index is feed.json and the "
             "complete entry list is in llms.txt.</p>"
             '<nav><a href="/llms.txt">llms.txt</a> <a href="/feed.json">feed.json</a> '
             '<a href="/trust.html">trust</a> '
             f'<a href="{REPO}">GitHub</a></nav>'
             f"<h2>Latest {len(latest)} entries</h2><ol>\n{items}</ol>"
             "<p>sha256 in feed.json hashes the entry file; answer_sha256 "
             "(benchmarks only) hashes the canonical answer string.</p>"
             "</body></html>\n")
    (ROOT / "index.html").write_text(index)

def parse_md(t):
    if t.startswith("---" + chr(10)):
        end = t.find(chr(10) + "---", 4)
        if end != -1:
            d = {}
            for line in t[4:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1); d[k.strip()] = v.strip().strip('"')
            return d
    return {}
def check_header(e, t, errors):
    h = parse_md(t) if entry_file(e).endswith(".md") else json.loads(t)
    for k in ("id", "title", "date", "type"):
        if str(h.get(k, "")) != str(e.get(k, "")):
            errors.append(f"{e['id']} header {k}={h.get(k)!r} != feed {e.get(k)!r}")
def main():
    if "--write" in sys.argv: write_all()
    feed = json.loads((ROOT / "feed.json").read_text())
    entries = feed["entries"]; errors = []
    ids = [e["id"] for e in entries]
    if len(ids) != len(set(ids)): errors.append("duplicate entry ids")
    if ids != sorted(ids, reverse=True): errors.append("entries not sorted newest first")
    indexed = [entry_file(e) for e in entries]
    on_disk = disk_entry_files()
    for f in on_disk:
        if f not in indexed: errors.append(f"index skips entry file {f}: not in feed.json")
    for f in indexed:
        if f not in on_disk: errors.append(f"feed.json indexes missing file {f}")
    if len(indexed) != len(set(indexed)): errors.append("entry file indexed more than once")
    llms = (ROOT / "llms.txt").read_text(); readme = (ROOT / "README.md").read_text()
    for name, text in (("llms.txt", llms), ("README.md", readme)):
        for e in entries:
            if e["id"] not in text or entry_file(e) not in text:
                errors.append(f"{name} does not list entry {e['id']} ({entry_file(e)})")
        if re.search(r"\b(Italy|Italia|italian\w*)\b", text, re.I):
            errors.append(f"{name} frames a country niche; keep the feed general")
    for bid in ("005", "008"):
        b = [e for e in entries if e["id"] == bid]
        if not b or b[0].get("type") != "benchmark":
            errors.append(f"benchmark {bid} must stay published as a benchmark")
    schema = json.loads((ROOT / "schema/feed.schema.json").read_text())
    entry_schema = json.loads((ROOT / "schema/entry.schema.json").read_text())
    entry_props = schema.get("$defs", {}).get("entry", {}).get("properties", {})
    if "answer_sha256" not in entry_props or "sha256" not in entry_props:
        errors.append("schema $defs/entry must define sha256 and answer_sha256 separately")
    stray = {"date", "type", "tags", "summary", "sha256", "answer_sha256",
             "canonical_url", "html_url"} & set(schema.get("properties", {}))
    if stray: errors.append(f"feed schema top level mixes entry fields: {sorted(stray)}")
    if not str(entry_schema.get("$ref", "")).endswith("feed.schema.json#/$defs/entry"):
        errors.append("entry.schema.json must only reference feed.schema.json#/$defs/entry")
    for e in entries:
        p = ROOT / entry_file(e); t = p.read_text()
        check_header(e, t, errors)
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        if e.get("sha256") != digest:
            errors.append(f"{e['id']} sha256 (file hash) mismatch: run --write")
        if e.get("type") == "benchmark":
            m = ANSWER_RE.search(t)
            if not m: errors.append(f"{e['id']} benchmark lacks answer_sha256= in verification")
            elif e.get("answer_sha256") != m.group(1):
                errors.append(f"{e['id']} answer_sha256 in feed.json != entry verification")
            if e.get("answer_sha256") == e.get("sha256"):
                errors.append(f"{e['id']} answer_sha256 must differ from file sha256")
        elif "answer_sha256" in e:
            errors.append(f"{e['id']} is not a benchmark but has answer_sha256")
    index = (ROOT / "index.html").read_text()
    latest = entries[:INDEX_LATEST]
    if index.count('data-entry="') != len(latest):
        errors.append("index.html must list exactly the latest 10 entries")
    for e in latest:
        if e["id"] not in index or html.escape(e["title"]) not in index:
            errors.append(f"index.html missing latest entry {e['id']}")
    if "data-source=" in index:
        errors.append("index.html inlines full sources again; link instead")
    if "/trust.html" not in index: errors.append("index.html does not link trust.html")
    if not (ROOT / "trust.html").exists(): errors.append("trust.html missing")
    if errors:
        print("INCONSISTENT:"); [print("-", x) for x in errors]; return 1
    print(f"OK: {len(entries)} entries indexed, llms/README complete, "
          f"home latest {len(latest)}, hashes separated")
    return 0
if __name__ == "__main__": sys.exit(main())
