#!/usr/bin/env python3
"""build_roadmap_html.py — render MASTER_ROADMAP_STATUS.json as a readable HTML."""
import json, html, os, datetime

JSON = "/home/z/my-project/production/roadmap/MASTER_ROADMAP_STATUS.json"
OUT  = JSON.replace(".json",".html")

d = json.load(open(JSON))
counts = d["status_counts"]
STATUS_COLORS = {"PASS":"#3fb950","IN_PROGRESS":"#f0883e","NOT_STARTED":"#8b949e","BLOCKED_EXTERNAL":"#f85149","UNVERIFIED":"#a371f7","FAILED":"#f85149","RESEARCHING":"#58a6ff"}

CSS = """
body{background:#0e1117;color:#e6edf3;font-family:-apple-system,system-ui,sans-serif;margin:0;padding:24px;font-size:14px;line-height:1.5}
h1{font-size:22px;margin:0 0 4px}
h2{font-size:16px;color:#58a6ff;margin:24px 0 8px;border-bottom:1px solid #30363d;padding-bottom:4px}
.sub{color:#8b949e;font-size:12px;margin-bottom:16px}
.counts{display:flex;gap:14px;flex-wrap:wrap;margin:14px 0}
.counts div{background:#161b22;border:1px solid #30363d;padding:8px 12px;border-radius:6px;font-size:12px}
.counts b{font-size:18px;display:block}
.card{background:#161b22;border:1px solid #30363d;border-radius:6px;padding:12px 16px;margin:8px 0}
.card .title{font-weight:600;font-size:14px}
.card .id{color:#58a6ff;font-family:monospace;font-size:12px;margin-right:8px}
.badge{display:inline-block;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:600;color:#0e1117;margin-left:8px}
.ev{color:#8b949e;font-size:12px;margin:6px 0 0 18px}
.ev li{margin:2px 0}
.next{color:#f0883e;font-size:12px;margin-top:6px}
.note{background:#0c1118;border-left:3px solid #58a6ff;padding:8px 14px;margin:14px 0;color:#c9d1d9;font-size:13px}
a{color:#58a6ff}
"""
def status_badge(s):
    c = STATUS_COLORS.get(s,"#8b949e")
    return f'<span class="badge" style="background:{c}">{s}</span>'

html_out = [f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>LEVERAGE Roadmap Status</title><style>{CSS}</style></head><body>
<h1>LEVERAGE: CINDER CITY — Master Roadmap Status</h1>
<div class="sub">Generated {d['generated']} · Branch <code>{d['branch']}</code> · HEAD <code>{d['head_short']}</code></div>
<div class="counts">
<div><b>{counts.get('PASS',0)}</b>PASS</div>
<div><b>{counts.get('IN_PROGRESS',0)}</b>IN_PROGRESS</div>
<div><b>{counts.get('NOT_STARTED',0)}</b>NOT_STARTED</div>
<div><b>{counts.get('BLOCKED_EXTERNAL',0)}</b>BLOCKED_EXTERNAL</div>
<div><b>{counts.get('UNVERIFIED',0)}</b>UNVERIFIED</div>
<div><b>{counts.get('FAILED',0)}</b>FAILED</div>
</div>
<div class="note"><strong>Governing directives:</strong> {', '.join(d['governing_directives'])}<br>
<strong>Reconciliation:</strong> {html.escape(d['reconciliation_note'][:600])}…<br>
<strong>Master build document:</strong> <a href="../master/MASTER_BUILD_DOCUMENT.html">MASTER_BUILD_DOCUMENT.html</a></div>
<h2>Toolchain</h2>
<div class="card">
<span class="title">Godot {d['toolchain']['godot']['version']}</span> (released {d['toolchain']['godot']['release_date']}) — <span style="color:#3fb950">{d['toolchain']['godot']['verified']}</span><br>
<a href="{d['toolchain']['godot']['source']}">{d['toolchain']['godot']['source']}</a><br>
<span class="title">Blender {d['toolchain']['blender']['version']}</span> (released {d['toolchain']['blender']['release_date']}) — <span style="color:#3fb950">{d['toolchain']['blender']['verified']}</span><br>
<a href="{d['toolchain']['blender']['source']}">{d['toolchain']['blender']['source']}</a><br>
<span class="title">Display:</span> {d['toolchain']['display']} &nbsp; <span class="title">Audio:</span> {d['toolchain']['audio']}
</div>
<h2>iOS route verdict</h2>
<div class="card">
<span class="title">{d['ios_route_verdict']['status']}</span> — {html.escape(d['ios_route_verdict']['reason'])}<br>
<a href="{d['ios_route_verdict']['documented_route']}">{d['ios_route_verdict']['documented_route']}</a><br>
Xogot: <a href="{d['ios_route_verdict']['xogot_route']}">{d['ios_route_verdict']['xogot_route']}</a>
</div>
"""]

for ph in sorted(d["phases"].keys()):
    html_out.append(f"<h2>Phase {ph}</h2>")
    for m in d["phases"][ph]:
        html_out.append(f'<div class="card"><span class="id">{m["id"]}</span><span class="title">{html.escape(m["name"])}</span>{status_badge(m["status"])}')
        if m.get("commit"): html_out.append(f' <span class="sub">commit {html.escape(str(m["commit"]))}</span>')
        if m.get("evidence"):
            html_out.append('<ul class="ev">')
            for e in m["evidence"]: html_out.append(f"<li>{html.escape(e)}</li>")
            html_out.append("</ul>")
        if m.get("next"): html_out.append(f'<div class="next">NEXT: {html.escape(m["next"])}</div>')
        if m.get("blocker"): html_out.append(f'<div class="next" style="color:#f85149">BLOCKER: {html.escape(m["blocker"])}</div>')
        html_out.append("</div>")

html_out.append("</body></html>")
with open(OUT,"w") as f: f.write("\n".join(html_out))
print(f"WROTE {OUT} ({os.path.getsize(OUT)} bytes)")
