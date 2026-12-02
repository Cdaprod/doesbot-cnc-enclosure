# Source reconciliation and authority

## Canonical document

`cad/doesbot_enclosure.FCStd` is the stable editable working master. It was consolidated from the latest recovered V24 completion checkpoint dated 2026-11-21. The untouched checkpoint is retained in `cad/V24_Master.FCStd`; its SHA-256 is `389d0708ec927f4d87598a39b25ebbbb602b37971f6b67b16f9e5870de7f848b`.

The authoritative source document contains the fully constrained `ComponentPlacementMasterSketch` (231 geometry elements, 784 constraints, 164 expressions), the PCB solid, 87 positioned component links, R01–R11 references where supplied, the R07 SubShapeBinder and native correction group, original V23 mesh, accepted V24 lid mesh, and V24 base relief mesh. The existing assembly links were retargeted to the accepted V24 lid/base while preserving their identity placements and all existing PCB/component placements. The model frame is PCB XY with Z up.

The stencil is an editable Part Common of the PCB solid and a 0.40 mm envelope. It therefore inherits the PCB outline and holes. The 0.40 mm thickness is a documented lightweight single-layer provisional choice, not a physical measurement.

## Repositories and revision relationships

- [`Cdaprod/esp32-c3-cnc-bridge`](https://github.com/Cdaprod/esp32-c3-cnc-bridge) contains historical Doesbot hardware/CAD material and a newer V010 ESP32-S3 UART daughterboard fit-test subproject. V010 is not the main CNC controller enclosure and its placement is not merged here.
- [`Cdaprod/lolin-s2-mini-cnc-mpg-pendant-controller`](https://github.com/Cdaprod/lolin-s2-mini-cnc-mpg-pendant-controller) is the separate MPG pendant project; it is not an enclosure source.
- [`Cdaprod/procedural-voronoi-mesh`](https://github.com/Cdaprod/procedural-voronoi-mesh) contains the reusable deterministic surface generator and historical Doesbot example, not the authoritative enclosure assembly.
- [`Cdaprod/cad-toolbox`](https://github.com/Cdaprod/cad-toolbox) contains older Doesbot OpenSCAD exports and is explicitly non-authoritative for this geometry.

The permanent synchronized local project is `/Users/davidcannan/Projects/doesbot-cnc-enclosure`. Original workspaces and backups have been left in place. This repository stores the selected V24 checkpoint and stable working filename; it does not replace historical source files.

## Export limits and validation

The lid and final relieved base are triangle meshes. Converting the entire organic cover into hundreds of thousands of B-rep faces is intentionally avoided. Consequently no STEP file is claimed for the complete lid, base, or assembly; STEP would either be absent or a misleading incomplete representation. STL and 3MF are provided for both enclosure parts. The component/stencil B-rep remains available in FreeCAD.

The source V24 completion validation is preserved under `validation/`. It reports single connected, watertight, consistent, positive-volume lid/base meshes and zero CGAL self-intersections. The model remains a computational review candidate: R02 shroud seating height, fourteen component-to-PCB intersections, R07 functional clearance, R01–R11 full port/access checks, wall thickness, screw/cable access, physical fit and test printing remain open.
