#!/usr/bin/env python3
"""r22_forensic_audit.py — R22 forensic truth and provenance audit.

Per Arena §8.4 + R1.6 §1.12 R22:
  1. Hash all protected documents (governing docs, canon, git history)
  2. Inventory every file in the current implementation
  3. Classify each mesh/asset as: sourced / custom / procedural / primitive / unknown
  4. Map assets to sources
  5. Produce before-manifest for the wipe
"""
import os, hashlib, json, subprocess, datetime

ROOT = "/home/z/my-project"
OUT = f"{ROOT}/production/audit"

os.makedirs(OUT, exist_ok=True)
NOW = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()

def git(args):
    try:
        return subprocess.check_output(["git", "-C", ROOT] + args, text=True,
                                       stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""

# ---- 1. PROTECTED DOCUMENTS (hash + preserve) ----
protected = {
    "governing_docs": {
        "upload/LEVERAGE_CINDER_CITY_V10_IMPLEMENTATION_ENCYCLOPEDIA_COMPANION.html": "V10 Implementation Encyclopedia (governing canon)",
        "upload/LEVERAGE_CINDER_CITY_R1.6_COMPLETE_ASSET_FIRST_PRODUCTION_DIRECTIVE.html": "R1.6 Asset-First Production Directive (governing execution)",
        "upload/LEVERAGE_CINDER_CITY_ARENA_ALL_IN_ONE_MASTER_DIRECTIVE_V10_IMPLEMENTATION_ENCYCLOPEDIA.html": "Arena All-In-One Master Directive",
    },
    "canon_data": {
        "leverage/data/missions/": "48 mission canon dossiers (M01-M48) — V10 canon, protected",
    },
    "production_docs": {
        "production/master/MASTER_BUILD_DOCUMENT.html": "Master build document (canon reference)",
    },
    "cc0_sources": {
        "assets_src/quaternius/": "KayKit Character Pack CC0 (verified CC0, redistributable)",
    },
    "git_history": "23 commits — preserved, not force-pushed",
}

protected_hashes = {}
for category, items in protected.items():
    if not isinstance(items, dict):
        continue
    for relpath, desc in items.items():
        full = os.path.join(ROOT, relpath.rstrip('/'))
        if os.path.isfile(full):
            protected_hashes[relpath] = {"sha256": sha256(full), "desc": desc, "type": "file"}
        elif os.path.isdir(full):
            # hash all files in dir
            dir_hashes = {}
            for dirpath, _, filenames in os.walk(full):
                for fn in filenames:
                    fp = os.path.join(dirpath, fn)
                    if os.path.isfile(fp):
                        dir_hashes[os.path.relpath(fp, full)] = sha256(fp)
            protected_hashes[relpath] = {"desc": desc, "type": "dir", "file_count": len(dir_hashes), "files": dir_hashes}

# ---- 2. CURRENT IMPLEMENTATION INVENTORY ----
impl_inventory = {"scripts": [], "scenes": [], "glbs": [], "textures": [], "audio": [], "other": []}
leverage_root = os.path.join(ROOT, "leverage")
if os.path.isdir(leverage_root):
    for dirpath, _, filenames in os.walk(leverage_root):
        for fn in filenames:
            fp = os.path.join(dirpath, fn)
            rel = os.path.relpath(fp, leverage_root)
            sz = os.path.getsize(fp)
            entry = {"path": rel, "size": sz, "sha256": sha256(fp) if sz < 50_000_000 else "TOO_LARGE"}
            ext = fn.rsplit('.', 1)[-1].lower() if '.' in fn else ''
            if ext in ('gd',):
                impl_inventory["scripts"].append(entry)
            elif ext in ('tscn', 'scn', 'tres'):
                impl_inventory["scenes"].append(entry)
            elif ext in ('glb', 'gltf'):
                impl_inventory["glbs"].append(entry)
            elif ext in ('png', 'jpg', 'jpeg', 'webp', 'ktx'):
                impl_inventory["textures"].append(entry)
            elif ext in ('wav', 'ogg', 'mp3', 'flac'):
                impl_inventory["audio"].append(entry)
            elif ext in ('uid', 'import', 'godot', 'cfg'):
                impl_inventory["other"].append(entry)
            # skip the core dump

# ---- 3. ASSET CLASSIFICATION (current GLBs) ----
# Inspect each GLB to classify its geometry
def glb_info(path):
    """Read GLB JSON chunk to get mesh/node/material counts + names."""
    import struct
    try:
        with open(path, 'rb') as f:
            magic = f.read(4)
            if magic != b'glTF':
                return {"error": "not a GLB"}
            f.read(8)  # version + length
            cl = struct.unpack('<I', f.read(4))[0]
            f.read(4)  # chunk type
            j = json.loads(f.read(cl).decode('utf-8'))
        return {
            "meshes": len(j.get("meshes", [])),
            "nodes": len(j.get("nodes", [])),
            "materials": len(j.get("materials", [])),
            "node_names": [n.get("name", "?") for n in j.get("nodes", [])][:20],
        }
    except Exception as e:
        return {"error": str(e)}

glb_classifications = {}
for glb in impl_inventory["glbs"]:
    full = os.path.join(leverage_root, glb["path"])
    info = glb_info(full)
    # classify: KayKit = sourced CC0; ashfield_district etc = procedural (Z.ai-built)
    name = glb["path"]
    if "npc/" in name or "marcus" in name:
        classification = "sourced_cc0_kaykit" if "npc/" in name else "custom_marcus"
    elif "ashfield_cell" in name:
        classification = "procedural_blockout"
    elif "_district" in name:
        classification = "procedural_blockout"
    else:
        classification = "unknown"
    glb_classifications[name] = {"classification": classification, "info": info}

# ---- 4. PRODUCE REPORT ----
report = {
    "generated": NOW,
    "agent": "Arena",
    "directive": "R1.6 §8 (Arena clean-slate track) + §1.12 R22 forensic truth",
    "project_root": ROOT,
    "git": {
        "head": git(["rev-parse", "HEAD"]),
        "head_short": git(["rev-parse", "--short", "HEAD"]),
        "branch": git(["branch", "--show-current"]),
        "commit_count": git(["rev-list", "--count", "HEAD"]),
        "remote": git(["remote", "-v"]) or "(no remote — local repo)",
    },
    "protected_documents": protected_hashes,
    "protected_count": len(protected_hashes),
    "implementation_inventory_summary": {
        "scripts": len(impl_inventory["scripts"]),
        "scenes": len(impl_inventory["scenes"]),
        "glbs": len(impl_inventory["glbs"]),
        "textures": len(impl_inventory["textures"]),
        "audio": len(impl_inventory["audio"]),
        "other": len(impl_inventory["other"]),
    },
    "glb_classifications": glb_classifications,
    "honest_assessment": {
        "current_state": "Z.ai R21 implementation — primitive/procedural blockout geometry, NOT final art",
        "district_glbs": "All 6 district GLBs are procedural boxes/planes authored in Blender via Python scripts — not sourced CC0 assets, not art-directed final geometry",
        "npcs": "KayKit CC0 (sourced, redistributable) — but low-poly stylized, not realistic humans per V10 standard",
        "marcus": "Custom-built primitive rig — not the V10 hero-character pipeline with likeness",
        "vehicles": "Box mesh on CharacterBody3D — not a real vehicle asset",
        "roads": "Flat planes with flat materials — no PBR asphalt, no kerbs, no drainage, no markings",
        "interiors": "Mission interactables placed in open air — no real walkable furnished interiors",
        "audio": "NONE — zero audio files committed",
        "verdict": "ALL visual claims UNVERIFIED per R1.6 §1.2. Wipe authorized per Arena §8 within LEVERAGE project boundary.",
    },
    "wipe_boundary": {
        "delete": ["leverage/scripts/", "leverage/scenes/", "leverage/assets/glb/*.glb (procedural blockouts)",
                   "leverage/autoload/", "leverage/tests/", "leverage/project.godot", "leverage/core (crash dump)"],
        "preserve": ["upload/ (governing docs)", "assets_src/quaternius/ (CC0 KayKit)",
                     "leverage/data/missions/ (48 canon dossiers)", "production/master/ (canon reference)",
                     ".git/ (git history, 23 commits)", "skills/ (z.ai tools, unrelated)"],
        "method": "git rm + rm within leverage/ except data/missions/, then clean baseline commit",
    },
}

json.dump(report, open(f"{OUT}/R22_FORENSIC_AUDIT.json", "w"), indent=2)

# Markdown summary
md = [
    f"# R22 Forensic Truth & Provenance Audit",
    f"**Generated:** {NOW}  ",
    f"**Agent:** Arena  ",
    f"**Directive:** R1.6 §8 (Arena clean-slate) + §1.12 R22",
    f"",
    f"## Git state",
    f"- HEAD: `{report['git']['head_short']}` ({report['git']['head']})",
    f"- Branch: `{report['git']['branch']}`",
    f"- Commits: {report['git']['commit_count']}",
    f"- Remote: {report['git']['remote']}",
    f"",
    f"## Protected documents (hashed, preserved)",
]
for path, info in protected_hashes.items():
    if info["type"] == "file":
        md.append(f"- `{path}` — SHA-256: `{info['sha256'][:16]}…` — {info['desc']}")
    else:
        md.append(f"- `{path}` — {info['file_count']} files — {info['desc']}")
md.append("")
md.append("## Current implementation inventory (Z.ai R21 — to be wiped)")
md.append(f"| Type | Count |")
md.append(f"|---|---|")
for k, v in report["implementation_inventory_summary"].items():
    md.append(f"| {k} | {v} |")
md.append("")
md.append("## GLB classification (honest)")
md.append("| GLB | Classification | Meshes | Nodes | Materials |")
md.append("|---|---|---|---|---|")
for name, c in glb_classifications.items():
    info = c.get("info", {})
    md.append(f"| {name} | {c['classification']} | {info.get('meshes','?')} | {info.get('nodes','?')} | {info.get('materials','?')} |")
md.append("")
md.append("## Honest assessment")
for k, v in report["honest_assessment"].items():
    md.append(f"- **{k}:** {v}")
md.append("")
md.append("## Wipe boundary (Arena §8 — authorized within LEVERAGE project)")
md.append("**Delete:** " + ", ".join(report["wipe_boundary"]["delete"]))
md.append("**Preserve:** " + ", ".join(report["wipe_boundary"]["preserve"]))
md.append("**Method:** " + report["wipe_boundary"]["method"])
open(f"{OUT}/R22_FORENSIC_AUDIT.md", "w").write("\n".join(md))

print(f"WROTE {OUT}/R22_FORENSIC_AUDIT.json")
print(f"WROTE {OUT}/R22_FORENSIC_AUDIT.md")
print(f"Protected docs: {len(protected_hashes)}")
print(f"Implementation: {report['implementation_inventory_summary']}")
print(f"GLBs classified: {len(glb_classifications)}")
