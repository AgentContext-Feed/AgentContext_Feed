#!/usr/bin/env python3
"""Regenerate with --write and verify mirrors/index from raw sources. Run: python3 scripts/check_consistency.py --write && python3 scripts/check_consistency.py"""
import hashlib, html, json, re, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
INDEX_INLINE_LATEST = 10  # index.html inlines only llms.txt, feed.json, latest 10 entries
FEED_LATEST = 50  # feed.json latest 50 + next_archive_url; yearly archive-YYYY.json/html beyond 50
PAGES="https://agentcontext-feed.pages.dev"
def esc(p): return html.escape((ROOT/p).read_text(encoding="utf-8"),quote=False)
def mirror(title,raw,canon):
    return "<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>"+html.escape(title)+"</title><link rel=\"canonical\" href=\""+canon+"\"></head><body><main><p>HTML mirror of the raw source of truth: <a href=\""+canon+"\">"+canon+"</a></p><pre data-source=\""+raw+"\">"+esc(raw)+"</pre></main></body></html>\n"
def entry_file(e): return "feed/"+e["canonical_url"].rsplit("/",1)[1]
def write_all():
    feed=json.loads((ROOT/"feed.json").read_text())
    (ROOT/"llms.html").write_text(mirror("llms.txt","llms.txt",PAGES+"/llms.txt"))
    (ROOT/"feed.html").write_text(mirror("feed.json","feed.json",PAGES+"/feed.json"))
    for e in feed["entries"]:
        raw=entry_file(e); out=raw.rsplit(".",1)[0]+".html"
        (ROOT/out).write_text(mirror(e["title"],raw,e["canonical_url"]))
    items="".join("<li><a href=\""+e["html_url"]+"\">"+e["id"]+" "+html.escape(e["title"])+"</a> ["+e["type"]+"] "+e["published_at"]+" tags="+",".join(e["tags"])+" <a href=\""+e["canonical_url"]+"\">raw</a></li>" for e in sorted(feed["entries"],key=lambda x:x["id"],reverse=True)[:INDEX_INLINE_LATEST])
    sections="".join("<section><h2>"+p+"</h2><pre data-source=\""+p+"\">"+esc(p)+"</pre></section>" for p in ["llms.txt","feed.json"]+[entry_file(e) for e in feed["entries"]])
    index="<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><title>AgentContext_Feed</title><link rel=\"icon\" href=\"icon.svg\"><link rel=\"alternate\" type=\"text/plain\" href=\"llms.txt\"><link rel=\"alternate\" type=\"application/json\" href=\"feed.json\"></head><body><main><h1>AgentContext_Feed</h1><p>Machine-readable feed for AI agents. Raw files in the GitHub repository are the source of truth; this page and the .html files are exact escaped mirrors.</p><p>Feed growth: index.html inlines only llms.txt, feed.json and the latest 10 entries; feed.json contains the latest 50 entries plus next_archive_url; yearly archive-YYYY.json/html archives are created when entries exceed 50; older entries stay permanent raw+HTML mirrors on Cloudflare/GitHub linked from feed.html/archive; nothing is deleted and URLs stay stable; root stays light for AI browsers.</p><p><a href=\"llms.txt\">llms.txt</a> <a href=\"feed.json\">feed.json</a> <a href=\"llms.html\">llms.html</a> <a href=\"feed.html\">feed.html</a></p><ul>"+items+"</ul>"+sections+"</main></body></html>\n"
    (ROOT/"index.html").write_text(index)
def parse_md(t):
    if t.startswith("---" + chr(10)):
        end = t.find(chr(10) + "---" + chr(10), 4)
        if end != -1:
            fields = {"_FORMAT": "yaml"}
            for line in t[4:end].splitlines():
                m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
                if not m:
                    continue
                key, value = m.group(1).upper(), m.group(2).strip()
                if key == "TAGS":
                    try:
                        fields[key] = ",".join(json.loads(value))
                    except (json.JSONDecodeError, TypeError):
                        fields[key] = value.strip("[]")
                elif key in {"ID", "TITLE", "DATE", "TYPE", "TARGET", "PRIORITY", "TOKEN_DENSITY", "PUBLISHED_AT"}:
                    fields[key] = value.strip(chr(39) + chr(34))
            return fields
    fields = {k: v.strip() for k, v in re.findall(r"^\[([A-Z_]+):(.*)\]$", t, re.M)}
    fields["_FORMAT"] = "bracket"
    return fields
def check_header(e, h, raw, errs):
    try:
        number = int(e.get("id", "0"))
    except ValueError:
        number = 0
    if h.get("ID") and h["ID"] != e["id"]:
        errs.append(f"{e['id']}: md id {h['ID']!r} != feed.json {e['id']!r}")
    if number < 4:
        return
    if h.get("_FORMAT") != "yaml":
        errs.append(f"{e['id']}: entries from 004 onward must use YAML front matter only")
    for field in ("ID", "TITLE", "DATE", "TYPE", "TAGS"):
        if not h.get(field):
            errs.append(f"{e['id']}: YAML front matter missing {field.lower()}")
    if h.get("DATE") and not e.get("published_at", "").startswith(h["DATE"]):
        errs.append(f"{e['id']}: YAML date does not match published_at")
    for field in ("TARGET", "PRIORITY", "TOKEN_DENSITY"):
        if h.get(field) and e.get(field.lower()) and h[field] != e[field.lower()]:
            errs.append(f"{e['id']}: YAML {field.lower()} != feed.json")
    if not isinstance(e.get("tags"), list) or not 1 <= len(e["tags"]) <= 3 or not all(isinstance(t, str) and t for t in e["tags"]):
        errs.append(f"{e['id']}: tags must be a list of 1-3 strings (maximum 3)")
    if e["id"] >= "004":
        m = re.search(r"^tags:[ 	]*(.+?)[ 	]*$", raw, re.M)
        tags_ok = False
        if m:
            try:
                parsed_tags = json.loads(m.group(1))
                tags_ok = isinstance(parsed_tags, list) and 1 <= len(parsed_tags) <= 3 and all(isinstance(t, str) and t for t in parsed_tags) and parsed_tags == e.get("tags")
            except Exception:
                tags_ok = False
        if not tags_ok:
            errs.append(f"{e['id']}: YAML tags must be a YAML bracket list with maximum 3 items; flat comma-separated string is forbidden")
    if re.search(r"^\[(ID|TITLE|TYPE|TARGET|PRIORITY|TAGS|PUBLISHED_AT|UPDATED_AT|STATUS|PINNED|LANGUAGE|FORMAT|TOKEN_DENSITY):", raw, re.M):
        errs.append(f"{e['id']}: bracket header is legacy only for entries 001-003")
def main():
    if "--write" in sys.argv: write_all(); print("mirrors and index regenerated")
    errs=[]; feed=json.loads((ROOT/"feed.json").read_text())
    for s in ["schema/feed.schema.json","schema/entry.schema.json","schema/entry-content.schema.json"]:
        try: json.loads((ROOT/s).read_text())
        except Exception as ex: errs.append(s+": "+str(ex))
    if not feed.get("updated_at"): errs.append("feed.updated_at missing")
    for doc in ("README.md", "llms.txt"):
        doc_text = (ROOT/doc).read_text()
        if "YAML bracket list" not in doc_text or "maximum 3" not in doc_text or "flat comma-separated string" not in doc_text or "forbidden" not in doc_text:
            errs.append(f"{doc}: tags rule missing (YAML bracket list, maximum 3, flat comma-separated string forbidden)")
    tags_schema = json.loads((ROOT/"schema/entry.schema.json").read_text()).get("properties", {}).get("tags", {})
    if tags_schema.get("type") != "array" or tags_schema.get("maxItems") != 3:
        errs.append("schema/entry.schema.json: tags must be type array with maxItems 3")
    dates=[e["published_at"] for e in feed["entries"]]
    if dates!=sorted(dates,reverse=True): errs.append("entries not published_at desc")
    index=(ROOT/"index.html").read_text()
    for p in ["llms.txt","feed.json"]:
        if esc(p) not in index: errs.append("index missing exact "+p)
        if esc(p) not in (ROOT/(p.rsplit(".",1)[0]+".html")).read_text(): errs.append("mirror missing exact "+p)
    for e in feed["entries"]:
        raw=entry_file(e); data=(ROOT/raw).read_bytes(); text=data.decode()
        if hashlib.sha256(data).hexdigest()!=e["sha256"]: errs.append(e["id"]+" sha256 mismatch")
        if not e.get("html_url","").startswith(PAGES+"/feed/"): errs.append(e["id"]+" html_url")
        if "pages_url" in e: errs.append(e["id"]+" duplicate pages_url")
        if esc(raw) not in (ROOT/(raw.rsplit(".",1)[0]+".html")).read_text(): errs.append(raw+" mirror not exact")
        if e["id"] in {x["id"] for x in sorted(feed["entries"], key=lambda x: x["id"], reverse=True)[:INDEX_INLINE_LATEST]} and esc(raw) not in index: errs.append("index missing exact "+raw)
        if raw.endswith(".json"):
            h=json.loads(text); got={k:h.get(k) for k in ["title","type","tags","published_at","updated_at","status","pinned","language","format"]}
        else:
            h=parse_md(text); check_header(e,h,text,errs); got={"title":h.get("TITLE"),"type":h.get("TYPE"),"tags":h.get("TAGS","").split(","),"published_at":h.get("PUBLISHED_AT"),"updated_at":h.get("UPDATED_AT"),"status":h.get("STATUS"),"pinned":h.get("PINNED")=="true","language":h.get("LANGUAGE"),"format":h.get("FORMAT")}
        for k,v in got.items():
            if not (v is None and h.get(chr(95)+chr(70)+"ORMAT")=="yaml") and e.get(k)!=v: errs.append(e["id"]+" "+k+" feed="+repr(e.get(k))+" raw="+repr(v))
    for p in ROOT.rglob("*"):
        if p.is_file() and ".git" not in p.parts and "scripts" not in p.parts and p.suffix in {".md",".txt",".json",".html"}:
            t=p.read_text(errors="ignore")
            for bad in ["ANSWER"+"_KEY","2026-05-17"]:
                if bad in t: errs.append(str(p.relative_to(ROOT))+" contains "+bad)
    if "P:<true|false>,Q:<true|false>,R:<true|false>" not in (ROOT/"llms.txt").read_text(): errs.append("llms canonicalization missing")
    if len(feed["entries"]) > FEED_LATEST:
        errs.append("feed.json exceeds 50 entries; move older to archive-YYYY.json/html")
    if "next_archive_url" not in feed:
        errs.append("feed.json missing next_archive_url")
    if errs:
        print("INCONSISTENT:"); [print("-",x) for x in errs]; return 1
    print("OK: mirrors/index exact, sha256, schema, html_url, metadata coherent"); return 0
if __name__=="__main__": raise SystemExit(main())
