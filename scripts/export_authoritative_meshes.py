"""Export the actual mesh/native features from doesbot_enclosure.FCStd.

Run with FreeCADCmd. This exports only accepted mesh geometry and the small
PCB-derived stencil; it never converts the organic enclosure to a B-rep.
"""
from pathlib import Path
import FreeCAD as App
import MeshPart
ROOT = Path(__file__).resolve().parents[1]
doc = App.openDocument(str(ROOT / "cad" / "doesbot_enclosure.FCStd"))
for obj_name, out_name in (("Generated_Cover_Review", "doesbot_enclosure_top.stl"), ("V24_Base_Relief", "doesbot_enclosure_bottom.stl")):
    doc.getObject(obj_name).Mesh.write(str(ROOT / "exports" / out_name))
stencil = doc.getObject("Bottom_Stencil")
assert stencil.Shape.isValid() and len(stencil.Shape.Solids) == 1
mesh = MeshPart.meshFromShape(Shape=stencil.Shape, LinearDeflection=0.08, AngularDeflection=0.20, Relative=False)
mesh.write(str(ROOT / "exports" / "doesbot_enclosure_bottom_stencil.stl"))
print("Exported top, bottom, and PCB-derived stencil STL files")
