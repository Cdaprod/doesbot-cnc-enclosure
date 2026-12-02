"""Create the stable Doesbot master from the preserved V24 source checkpoint.

Run with FreeCADCmd or FreeCAD's Python console. The source FCStd is never
modified. This script intentionally avoids full-mesh-to-BRep conversion.
"""
from pathlib import Path
import FreeCAD as App
import Part, MeshPart
from FreeCAD import Vector

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "cad" / "V24_Master.FCStd"
OUTPUT = ROOT / "cad" / "doesbot_enclosure.FCStd"

doc = App.openDocument(str(SOURCE))
cover = doc.getObject("Scaled_Lid")
base = doc.getObject("Scaled_Bottom")
assembly = doc.getObject("BoardScaledAssembly")
pcb = doc.getObject("PCB_Notched_Body")
assert all((cover, base, assembly, pcb))
# Keep the existing assembly links and their placements; update only their targets.
cover.setLink(doc.getObject("Generated_Cover_Review"))
base.setLink(doc.getObject("V24_Base_Relief"))
cover.Label = "V24 Lid — accepted mesh"
base.Label = "V24 Base — accepted mesh with 0.20 mm XY allowance"
assembly.Label = "V24 Assembly — authoritative PCB-coordinate pose"

stencil_group = doc.getObject("Stencil_Derived")
if stencil_group is None:
    stencil_group = doc.addObject("App::DocumentObjectGroup", "Stencil_Derived")
stencil_group.Label = "Derived bottom stencil"
# A 0.40 mm sheet is a documented one-layer provisional stencil. Its XY shape
# is the exact constrained PCB solid, including through mounting holes.
tool = doc.getObject("StencilThicknessTool")
if tool is None:
    tool = doc.addObject("Part::Box", "StencilThicknessTool")
tool.Label = "Stencil thickness envelope — 0.40 mm"
tool.Length, tool.Width, tool.Height = 200.0, 200.0, 0.4
tool.Placement.Base = Vector(-100.0, -100.0, 0.0)
if "DesignNote" not in tool.PropertiesList:
    tool.addProperty("App::PropertyString", "DesignNote", "Design")
tool.DesignNote = "0.40 mm provisional lightweight single-layer print; footprint and holes inherit from PCB_Notched_Body."
stencil = doc.getObject("Bottom_Stencil")
if stencil is None:
    stencil = doc.addObject("Part::Common", "Bottom_Stencil")
stencil.Label = "Bottom stencil — PCB footprint and mounting holes"
stencil.Base = pcb
stencil.Tool = tool
for obj in (tool, stencil):
    if obj not in stencil_group.Group:
        stencil_group.addObject(obj)
doc.recompute()
assert stencil.Shape.isValid() and len(stencil.Shape.Solids) == 1
assert abs(stencil.Shape.BoundBox.ZLength - 0.4) < 1e-6
assert len(doc.getObject("ComponentPlacementMasterSketch").Constraints) == 784
assert doc.getObject("ComponentPlacementMasterSketch").FullyConstrained
doc.Label = "Doesbot CNC Controller Enclosure — authoritative working master"
doc.saveAs(str(OUTPUT))
stencil_mesh = MeshPart.meshFromShape(Shape=stencil.Shape, LinearDeflection=0.08, AngularDeflection=0.20, Relative=False)
stencil_mesh.write(str(ROOT / "exports" / "doesbot_enclosure_bottom_stencil.stl"))
print("Saved", OUTPUT)
print("Assembly component links:", sum(o.Name.startswith("Scaled_R") for o in assembly.Group))
print("Stencil volume mm^3:", stencil.Shape.Volume)
