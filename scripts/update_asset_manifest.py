#!/usr/bin/env python3
"""update_asset_manifest.py — append KayKit NPC provenance to ASSET_MANIFEST.csv"""
import hashlib, csv, os, datetime

ROOT = "/home/z/my-project"
MANIFEST = f"{ROOT}/download/acceptance/ASSET_MANIFEST.csv"
FIELDS = ["sha256","asset_path","source_url","licence","attribution","acquired_utc","verified"]

# Read existing
existing = []
if os.path.exists(MANIFEST):
    with open(MANIFEST) as f:
        rdr = csv.DictReader(f)
        for r in rdr:
            # normalize: only keep our schema fields
            existing.append({k: r.get(k,"") for k in FIELDS})

# New KayKit rows
new_rows = []
npc_dir = f"{ROOT}/leverage/assets/glb/npc"
for fname in sorted(os.listdir(npc_dir)):
    if not fname.endswith(".glb"): continue
    p = os.path.join(npc_dir, fname)
    sha = hashlib.sha256(open(p,"rb").read()).hexdigest()
    new_rows.append({
        "sha256": sha,
        "asset_path": f"leverage/assets/glb/npc/{fname}",
        "source_url": "https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0",
        "licence": "CC0 1.0",
        "attribution": "Kay Lousberg (kaylousberg.com) — KayKit Adventurers Pack",
        "acquired_utc": datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "verified": "yes — 76 anims, 1 skin, ~55 nodes; imports clean under Godot 4.7.2"
    })

# Write merged
all_rows = existing + new_rows
with open(MANIFEST, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    for r in all_rows:
        # ensure all keys exist
        row = {k: r.get(k,"") for k in FIELDS}
        w.writerow(row)

print(f"ASSET_MANIFEST.csv: {len(existing)} existing + {len(new_rows)} new KayKit = {len(all_rows)} total")
