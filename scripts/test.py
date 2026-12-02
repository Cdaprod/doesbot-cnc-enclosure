from pathlib import Path
import json,sys,subprocess,hashlib,importlib.util,numpy as np,trimesh
P=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('generator',P/'generator/generate.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
a=g.load(P/'exports/lid.stl');b=g.load(P/'exports/base.stl');pcb=g.load(P/'references/pcb.stl')
r={'lid_base_overlap_mm3':float((a^b).volume()),'lid_PCB_overlap_mm3':float((a^pcb).volume()),'base_PCB_overlap_mm3':float((b^pcb).volume()),'mating_allowance_mm':.2,'allowance_profile_chord_tolerance_mm':.005,'component_physical_fit':'unverified; see component-PCB.json'}
(P/'validation/assembly.json').write_text(json.dumps(r,indent=2));assert r['lid_base_overlap_mm3']<1e-6
for n in ['lid','base']:
 subprocess.run([sys.executable,str(P/'generator/validate.py'),str(P/'exports'/f'{n}.stl'),str(P/'validation'/f'{n}-topology.json')],check=True,stdout=subprocess.DEVNULL)
 d=json.loads((P/'validation'/f'{n}-topology.json').read_text());assert d['components']==1 and d['watertight'] and d['cgal_self_intersection_face_pairs']==0 and d['zero_area_faces']==0
print(json.dumps(r))
