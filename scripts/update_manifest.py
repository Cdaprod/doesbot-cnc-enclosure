"""Refresh file hashes and the provenance manifest; no CAD operations occur."""
from pathlib import Path
import hashlib, json
ROOT = Path(__file__).resolve().parents[1]
files = {}
for path in sorted(ROOT.rglob("*")):
    if not path.is_file() or path.name in {"manifest.json", "checksums.sha256"}:
        continue
    if any(part in {".git", "__pycache__"} for part in path.parts) or path.suffix in {".FCBak", ".pyc", ".FCStd1", ".FCStd2"}:
        continue
    files[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
manifest = {
    "project": "Doesbot CNC controller enclosure",
    "status": "V24 computational review candidate; physical fit and manufacturing acceptance open",
    "authoritative_document": "cad/doesbot_enclosure.FCStd",
    "preserved_source_checkpoint": "cad/V24_Master.FCStd",
    "source_checkpoint_sha256": "389d0708ec927f4d87598a39b25ebbbb602b37971f6b67b16f9e5870de7f848b",
    "source_checkpoint_date": "2026-11-21",
    "coordinate_frame": "PCB XY, Z up; identity lid/base placement; existing component placements retained",
    "master_sketch": {"geometry": 231, "constraints": 784, "expressions": 164, "fully_constrained": True},
    "assembly": {"component_links": 87, "lid_object": "Generated_Cover_Review", "base_object": "V24_Base_Relief"},
    "stencil": {"object": "Bottom_Stencil", "thickness_mm": 0.4, "source": "PCB_Notched_Body outline and mounting holes; provisional single-layer sheet"},
    "historical_voronoi": {"seed": 20261110, "cells": 55, "relief_mm": 1.8, "exact_v23_reconstruction_verified": False},
    "step_exports": "Not produced: final lid and relieved base are meshes; full mesh-to-BRep conversion is intentionally avoided.",
    "files_sha256": files,
}
(ROOT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
(ROOT / "checksums.sha256").write_text("".join(f"{digest}  {name}\n" for name, digest in files.items()))
print(f"Updated hashes for {len(files)} files")
