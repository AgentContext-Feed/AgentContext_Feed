#!/usr/bin/env python3
"""Regenerate with --write and verify mirrors/index from raw sources.
Run: python3 scripts/check_consistency.py [--write]
Invariants: feed.json is a declared pointer index (index_role=pointer, not
self-contained) and validates against schema/feed.schema.json (entry in
$defs/entry; entry-content.schema.json shares its vocabularies); every
feed/ entry file is indexed exactly once with uniform metadata (summary,
source, changelog, canonical/html/mirror urls, enum vocabularies);
llms.txt and README.md list every entry; sha256 hashes the entry file,
answer_sha256 hashes the benchmark canonical answer and is recomputed
from expected_output_exact when solution_published=true (explicit on every
benchmark); index.html lists the latest 10 without inlining sources and
links llms.txt, feed.json, schema and trust.
"""
import hashlib, html, json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
INDEX_LATEST = 10
PAGES = "https://agentcontext-feed.pages.dev"
REPO = "https://github.com/AgentContext-Feed/AgentContext_Feed"
RAW = "https://raw.githubusercontent.com/AgentContext-Feed/AgentContext_Feed/main"
ANSWER_RE = re.compile(r'answer_sha256"?\s*[:=]\s*"?([0-9a-f]{64})')
EXPECTED_RE = re.compile(r'expected_output_exact=([^;\n]+)')
def esc(p): return html.escape((ROOT / p).read_text())
def edate(e): return str(e.get("date") or str(e.get("published_at", ""))[:10] or "")
def esummary(e):
    for k in ("summary", "description", "context", "problem_or_change"):
        v = e.get(k)
        if isinstance(v, str) and v.strip(): return v.strip()
    return str(e.get("title", "")).strip()
def mirror(title, raw, canon):
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<title>{html.escape(title)}</title><link rel=\"canonical\" href=\"{canon}\">"
            f"<link rel=\"alternate\" type=\"text/plain\" href=\"{raw}\"></head><body>"
            "<nav><a href=\"/\">home</a> <a href=\"/llms.txt\">llms.txt</a> "
            "<a href=\"/feed.json\">feed.json</a> "
            "<a href=\"/schema/feed.schema.json\">schema</a> "
            "<a href=\"/trust\">trust</a></nav>"
            f"<pre>{esc(raw.lstrip('/'))}</pre></body></html>\n")
def entry_file(e): return "feed/" + e["canonical_url"].rsplit("/", 1)[-1]
def disk_entry_files():
    return sorted("feed/" + p.name for p in (ROOT / "feed").iterdir() if p.suffix in (".md", ".json"))
def normalize_benchmark(e):
    p = ROOT / entry_file(e); t = p.read_text()
    if e.get("type") == "benchmark":
        t2 = re.sub(r"(?<![\w-])sha256=([0-9a-f]{64})", r"answer_sha256=\1", t)
        x = EXPECTED_RE.search(t2)
        if x and e.get("solution_published") is True:
            computed = hashlib.sha256(x.group(1).strip().encode()).hexdigest()
            t2 = ANSWER_RE.sub("answer_sha256=" + computed, t2, count=1)
        if t2 != t: p.write_text(t2); t = t2
    return t
def normalize_feed(feed):
    feed["version"] = "1.2"
    feed["schema_url"] = PAGES + "/schema/feed.schema.json"
    feed["llms_url"] = PAGES + "/llms.txt"
    feed["home_url"] = PAGES + "/"
    feed["trust_url"] = PAGES + "/trust"
    feed["index_role"] = "pointer"
    feed["index_meaning"] = ("Declared pointer index, not self-contained: items carry summary, "
        "source, changelog and links; fetch canonical_url for the full entry, "
        "html_url/mirror_url for the HTML mirror.")
    feed["canonical_url_meaning"] = "raw source of truth in the GitHub repository; sha256 hashes its exact bytes"
    feed["html_url_meaning"] = "canonical extensionless URL of the exact escaped HTML mirror on Cloudflare Pages (the .html form redirects to it); mirror_url is the same value, declared explicitly"
    for e in feed["entries"]:
        f = entry_file(e); stem = f.rsplit(".", 1)[0]
        e["date"] = edate(e)
        e.setdefault("target", "llm_agents_tool_use")
        e.setdefault("priority", "high")
        e.setdefault("token_density", "high")
        if not str(e.get("summary", "")).strip(): e["summary"] = esummary(e)
        e["url"] = PAGES + "/" + f
        e["canonical_url"] = RAW + "/" + f
        e["html_url"] = PAGES + "/" + stem
        e["mirror_url"] = e["html_url"]
        e["format"] = "application/json" if f.endswith(".json") else "text/markdown"
        e.setdefault("language", "en")
        if e.get("status") in (None, "active"): e["status"] = "published"
        e.setdefault("pinned", False)
        if not str(e.get("source", "")).strip(): e["source"] = "original"
        if not e.get("changelog"): e["changelog"] = [e["date"] + " published"]
        if e.get("type") == "benchmark":
            e.setdefault("series", "agent_api_tool_failure_patterns")
            e.setdefault("solution_published", True)
            e.setdefault("benchmark_kind", "reproducible_example" if e["solution_published"] else "held_out_variant")
        else:
            for k in ("answer_sha256", "benchmark_kind", "solution_published", "variant_of"):
                e.pop(k, None)
    feed["updated_at"] = max(str(e.get("updated_at", "")) for e in feed["entries"])
def entries_block(feed, style):
    lines = []
    for e in feed["entries"]:
        f = entry_file(e)
        mark = (" solution_published=" + str(e["solution_published"]).lower()) if e.get("type") == "benchmark" else ""
        if style == "md":
            lines.append(f"- [{e['id']} {e['title']}]({f}) \u2014 {e.get('type','')}, {edate(e)}{mark}")
        else:
            lines.append(f"- {e['id']} {e['title']}: {PAGES}/{f} ({e.get('type','')}, {edate(e)}{mark})")
    return "\n".join(lines)
def upsert_block(path, block):
    t = (ROOT / path).read_text(); start, end = "<!-- entries:start -->", "<!-- entries:end -->"
    seg = start + "\n" + block + "\n" + end
    t = re.sub(re.escape(start) + r".*?" + re.escape(end), seg, t, flags=re.S) if start in t else t.rstrip() + "\n\n" + seg + "\n"
    (ROOT / path).write_text(t)
def write_all():
    feed = json.loads((ROOT / "feed.json").read_text())
    normalize_feed(feed)
    for e in feed["entries"]:
        t = normalize_benchmark(e)
        e["sha256"] = hashlib.sha256((ROOT / entry_file(e)).read_bytes()).hexdigest()
        m = ANSWER_RE.search(t)
        if e.get("type") == "benchmark" and m: e["answer_sha256"] = m.group(1)
        elif e.get("type") != "benchmark": e.pop("answer_sha256", None)
    (ROOT / "feed.json").write_text(json.dumps(feed, indent=2, ensure_ascii=False) + "\n")
    upsert_block("llms.txt", entries_block(feed, "txt"))
    upsert_block("README.md", entries_block(feed, "md"))
    (ROOT / "llms.html").write_text(mirror("llms.txt", "/llms.txt", PAGES + "/llms.txt"))
    (ROOT / "feed.html").write_text(mirror("feed.json", "/feed.json", PAGES + "/feed.json"))
    for e in feed["entries"]:
        raw = entry_file(e)
        (ROOT / (raw.rsplit(".", 1)[0] + ".html")).write_text(mirror(e["title"], "/" + raw, e["html_url"].removesuffix(".html")))
    latest = feed["entries"][:INDEX_LATEST]
    items = ""
    for e in latest:
        mark = (" \u00b7 solution_published=" + str(e["solution_published"]).lower()) if e.get("type") == "benchmark" else ""
        items += (f'<li data-entry="{e["id"]}"><a href="{e["html_url"].removesuffix(".html")}">{e["id"]} {html.escape(e["title"])}</a>'
                  f' <span>{edate(e)} \u00b7 {e.get("type","")} \u00b7 {html.escape(", ".join(e.get("tags", [])))}{mark}</span>'
                  f'<p>{html.escape(esummary(e))}</p>'
                  f'<a href="{e["canonical_url"]}">raw</a> <a href="{e["html_url"].removesuffix(".html")}">html</a></li>\n')
    index = ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
             "<title>AgentContext_Feed</title>"
             f'<link rel="canonical" href="{PAGES}/">'
             '<link rel="alternate" type="text/plain" href="/llms.txt">'
             '<link rel="alternate" type="application/json" href="/feed.json"></head><body>'
             "<h1>AgentContext_Feed</h1>"
             "<p>Structured, machine-readable context entries for AI agents. "
             "Latest 10 entries below; feed.json is the complete declared pointer "
             "index (index_role=pointer, not self-contained) and the complete "
             "entry list is in llms.txt.</p>"
             '<nav><a href="/llms.txt">llms.txt</a> <a href="/feed.json">feed.json</a> '
             '<a href="/schema/feed.schema.json">schema</a> '
             '<a href="/trust">trust</a> '
             f'<a href="{REPO}">GitHub</a></nav>'
             f"<h2>Latest {len(latest)} entries</h2><ol>\n{items}</ol>"
             "<p>sha256 in feed.json hashes the entry file; answer_sha256 "
             "(benchmarks only) hashes the canonical answer string. "
             "solution_published=true means the solution is published; "
             "false means answer_sha256 only.</p>"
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
    if not isinstance(h, dict): return
    for k in ("id", "title", "type"):
        if k in h and k in e and str(h[k]) != str(e[k]):
            errors.append(f"{e['id']} header {k}={h[k]!r} != feed {e[k]!r}")
def type_ok(v, t):
    return {"string": isinstance(v, str), "boolean": isinstance(v, bool),
            "object": isinstance(v, dict), "array": isinstance(v, list),
            "null": v is None, "number": isinstance(v, (int, float)) and not isinstance(v, bool),
            "integer": isinstance(v, int) and not isinstance(v, bool)}.get(t, True)
def validate(v, sch, path, errors, root):
    if not isinstance(sch, dict): return
    if "$ref" in sch:
        validate(v, root["$defs"][sch["$ref"].rsplit("/", 1)[-1]], path, errors, root); return
    for sub in sch.get("allOf", []): validate(v, sub, path, errors, root)
    if "if" in sch:
        probe = []; validate(v, sch["if"], path, probe, root)
        validate(v, sch.get("then" if not probe else "else", {}), path, errors, root)
    if "not" in sch:
        probe = []; validate(v, sch["not"], path, probe, root)
        if not probe: errors.append(f"schema {path}: matches forbidden subschema")
    if "anyOf" in sch:
        if all((lambda p: (validate(v, s, path, p, root), bool(p))[1])([]) for s in sch["anyOf"]):
            errors.append(f"schema {path}: matches no anyOf subschema")
    if "const" in sch and v != sch["const"]: errors.append(f"schema {path}: {v!r} != const {sch['const']!r}")
    if "enum" in sch and v not in sch["enum"]: errors.append(f"schema {path}: {v!r} not in enum {sch['enum']}")
    if "type" in sch:
        types = sch["type"] if isinstance(sch["type"], list) else [sch["type"]]
        if not any(type_ok(v, t) for t in types): errors.append(f"schema {path}: type {type(v).__name__} not in {types}"); return
    if isinstance(v, str):
        if len(v) < sch.get("minLength", 0): errors.append(f"schema {path}: shorter than minLength")
        if "pattern" in sch and not re.search(sch["pattern"], v): errors.append(f"schema {path}: {v!r} fails pattern {sch['pattern']}")
        fmt = sch.get("format")
        if fmt == "date" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v): errors.append(f"schema {path}: bad date {v!r}")
        if fmt == "date-time" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", v): errors.append(f"schema {path}: bad date-time {v!r}")
        if fmt == "uri" and not re.fullmatch(r"https?://\S+", v): errors.append(f"schema {path}: bad uri {v!r}")
    if isinstance(v, list):
        if len(v) < sch.get("minItems", 0): errors.append(f"schema {path}: fewer than minItems")
        for i, item in enumerate(v): validate(item, sch.get("items", {}), f"{path}[{i}]", errors, root)
    if isinstance(v, dict):
        for k in sch.get("required", []):
            if k not in v: errors.append(f"schema {path}: missing required {k}")
        props = sch.get("properties", {})
        if sch.get("additionalProperties") is False:
            for k in v:
                if k not in props: errors.append(f"schema {path}: additional property {k}")
        for k, sub in props.items():
            if k in v: validate(v[k], sub, f"{path}.{k}", errors, root)
def main():
    if "--write" in sys.argv: write_all()
    feed = json.loads((ROOT / "feed.json").read_text())
    entries = feed["entries"]; errors = []
    ids = [e["id"] for e in entries]
    if len(ids) != len(set(ids)): errors.append("duplicate entry ids")
    if ids != sorted(ids, reverse=True): errors.append("entries not sorted newest first")
    indexed = [entry_file(e) for e in entries]; on_disk = disk_entry_files()
    for f in on_disk:
        if f not in indexed: errors.append(f"index skips entry file {f}: not in feed.json")
    for f in indexed:
        if f not in on_disk: errors.append(f"feed.json indexes missing file {f}")
    if len(indexed) != len(set(indexed)): errors.append("entry file indexed more than once")
    for name in ("llms.txt", "README.md"):
        text = (ROOT / name).read_text()
        for e in entries:
            if e["id"] not in text or entry_file(e) not in text:
                errors.append(f"{name} does not list entry {e['id']} ({entry_file(e)})")
        if re.search(r"\b(Italy|Italia|italian\w*)\b", text, re.I):
            errors.append(f"{name} frames a country niche; keep the feed general")
        for needle in ("index_role", "pointer", "solution_published"):
            if needle not in text: errors.append(f"{name} does not declare {needle}")
        if "entries[0] is 008" in text: errors.append(f"{name} stale example: entries[0] is the newest entry")
    for bid in ("005", "008"):
        b = [e for e in entries if e["id"] == bid]
        if not b or b[0].get("type") != "benchmark":
            errors.append(f"benchmark {bid} must stay published as a benchmark")
    schema = json.loads((ROOT / "schema/feed.schema.json").read_text())
    entry_schema = json.loads((ROOT / "schema/entry.schema.json").read_text())
    content_schema = json.loads((ROOT / "schema/entry-content.schema.json").read_text())
    validate(feed, schema, "feed", errors, schema)
    entry_props = schema.get("$defs", {}).get("entry", {}).get("properties", {})
    if "answer_sha256" not in entry_props or "sha256" not in entry_props:
        errors.append("schema $defs/entry must define sha256 and answer_sha256 separately")
    if entry_props.get("injection_detected", {}).get("type") != "boolean": errors.append("schema must declare injection_detected:boolean (benchmark 005 output field)")
    for prop in ("benchmark_kind", "solution_published", "variant_of", "series", "correction_reason", "changelog", "source", "mirror_url", "summary"):
        if prop not in entry_props: errors.append(f"schema $defs/entry must declare {prop}")
    for prop in ("type", "format", "status", "priority", "token_density", "benchmark_kind"):
        a = entry_props.get(prop, {}).get("enum")
        b = content_schema.get("properties", {}).get(prop, {}).get("enum")
        if a != b: errors.append(f"vocabulary mismatch for {prop}: feed {a} != entry-content {b}")
    by_id = {e["id"]: e for e in entries}
    for bid in ("005", "008"):
        e = by_id.get(bid, {})
        if e.get("benchmark_kind") != "reproducible_example" or e.get("solution_published") is not True: errors.append(f"{bid} must be labelled reproducible_example with solution_published=true")
        if not e.get("correction_reason") or not e.get("changelog"): errors.append(f"{bid} correction needs correction_reason and changelog")
        if str(e.get("updated_at", "")) <= str(e.get("published_at", "")): errors.append(f"{bid} updated_at must be after published_at after its sha256 changed")
    for vid, parent in (("009", "005"), ("010", "008")):
        e = by_id.get(vid, {})
        if e.get("benchmark_kind") != "held_out_variant" or e.get("solution_published") is not False or e.get("variant_of") != parent: errors.append(f"{vid} must be a held_out_variant of {parent} with solution_published=false")
        if "expected_output_exact" in json.dumps(e): errors.append(f"{vid} feed entry must not publish expected_output_exact")
        if e and "expected_output_exact" in (ROOT / entry_file(e)).read_text(): errors.append(f"{vid} entry file must not publish expected_output_exact; answer_sha256 only")
    e005 = by_id.get("005", {})
    if "injection_detected:boolean" not in str(e005.get("safe_fix_or_replacement", "")): errors.append("005 feed safe_fix must declare injection_detected:boolean")
    if e005 and "injection_detected:boolean" not in (ROOT / entry_file(e005)).read_text(): errors.append("005 entry safe_fix must declare injection_detected:boolean")
    for e in entries:
        if e.get("type") == "benchmark" and e.get("series") != "agent_api_tool_failure_patterns": errors.append(f"{e['id']} benchmark must carry series=agent_api_tool_failure_patterns")
    stray = {"date", "type", "tags", "summary", "sha256", "answer_sha256", "canonical_url", "html_url"} & set(schema.get("properties", {}))
    if stray: errors.append(f"feed schema top level mixes entry fields: {sorted(stray)}")
    if not str(entry_schema.get("$ref", "")).endswith("feed.schema.json#/$defs/entry"):
        errors.append("entry.schema.json must only reference feed.schema.json#/$defs/entry")
    if feed.get("index_role") != "pointer": errors.append("feed.json must declare index_role=pointer")
    for e in entries:
        p = ROOT / entry_file(e); t = p.read_text(); check_header(e, t, errors)
        if e.get("sha256") != hashlib.sha256(p.read_bytes()).hexdigest():
            errors.append(f"{e['id']} sha256 (file hash) mismatch: run --write")
        if not str(e.get("source", "")).strip(): errors.append(f"{e['id']} missing source metadata")
        if not e.get("changelog"): errors.append(f"{e['id']} missing changelog metadata")
        if e.get("mirror_url") != e.get("html_url"): errors.append(f"{e['id']} mirror_url must equal html_url")
        if not str(e.get("canonical_url", "")).startswith(RAW + "/feed/"): errors.append(f"{e['id']} canonical_url must be the raw GitHub entry file")
        if e.get("type") == "benchmark":
            if not isinstance(e.get("solution_published"), bool): errors.append(f"{e['id']} benchmark must mark solution_published explicitly")
            m = ANSWER_RE.search(t)
            if not m: errors.append(f"{e['id']} benchmark lacks answer_sha256= in verification")
            elif e.get("answer_sha256") != m.group(1):
                errors.append(f"{e['id']} answer_sha256 in feed.json != entry verification")
            x = EXPECTED_RE.search(t)
            if x:
                if e.get("solution_published") is not True: errors.append(f"{e['id']} publishes expected_output_exact but solution_published is not true")
                computed = hashlib.sha256(x.group(1).strip().encode()).hexdigest()
                if e.get("answer_sha256") != computed:
                    errors.append(f"{e['id']} answer_sha256 does not recompute from expected_output_exact: feed {e.get('answer_sha256')} != computed {computed}")
            if e.get("answer_sha256") == e.get("sha256"):
                errors.append(f"{e['id']} answer_sha256 must differ from file sha256")
        elif "answer_sha256" in e:
            errors.append(f"{e['id']} is not a benchmark but has answer_sha256")
    index = (ROOT / "index.html").read_text(); latest = entries[:INDEX_LATEST]
    if index.count('data-entry="') != len(latest):
        errors.append("index.html must list exactly the latest 10 entries")
    for e in latest:
        if e["id"] not in index or html.escape(e["title"]) not in index:
            errors.append(f"index.html missing latest entry {e['id']}")
    if "data-source=" in index: errors.append("index.html inlines full sources again; link instead")
    for href in ('href="/llms.txt"', 'href="/feed.json"', 'href="/schema/feed.schema.json"', 'href="/trust"'):
        if href not in index: errors.append(f"index.html home does not link {href}")
    if not (ROOT / "trust.html").exists(): errors.append("trust.html missing")
    if errors:
        print("INCONSISTENT:"); [print("-", x) for x in errors]; return 1
    print(f"OK: {len(entries)} entries indexed, schema-valid pointer feed, llms/README complete, home latest {len(latest)}, hashes separated and recomputed")
    return 0
if __name__ == "__main__": sys.exit(main())
