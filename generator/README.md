# Deterministic Voronoi shell generator

Install `python -m pip install -r generator/requirements.txt` from the package root.

Generate an example: `python generator/generate.py --config generator/presets/doesbot-original.yaml --output exports/example.stl`.

Run the enclosure export/validation/render pipeline: `sh scripts/build.sh`.

The seeded examples are closed relief shells, not complete enclosures with board-specific ports. The enclosure build preserves the pinned V23-derived lid and regenerates the mechanical base relief from it. It does not claim to reconstruct V23 from the historical seed. This distinction prevents a new generic shell from replacing the accepted Doesbot exterior.

Historical settings: seed 20261110; 55 cells; relief 1.8 mm; border 7 mm; perimeter fade 4 mm. Fine/coarse/reinforced examples vary cell count or minimum solid shell thickness. All four presets were built twice with byte-identical STL output. The standalone shells have no board hardware or functional openings.

Mating: `mating_allowance_mm: 0.2` is a provisional PLA FDM radial XY allowance. It modifies the base mating band at Z0–1.5 only. It is not a verified printer compensation. Profile simplification uses a 0.005 mm chord tolerance; no micron-sized translations are introduced.
