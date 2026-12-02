#!/usr/bin/env python3
"""Validate indexed mesh topology and independently detect self-intersections.

Usage: python validate_cgal_mesh.py INPUT [OUTPUT.json]
Requires numpy, scipy, trimesh and libigl with igl.copyleft.cgal.
STL is triangle soup: merge vertices by exact coordinate equality only. Preserve
PLY indexing exactly; tolerance-based welding can collapse real tiny triangles.
Run in a separate process with a timeout for large or untrusted inputs.
"""
from pathlib import Path
import sys,json,time
import numpy as np, trimesh, igl.copyleft.cgal as cgal
p=Path(sys.argv[1]).resolve();start=time.monotonic()
m=trimesh.load_mesh(p,process=False)
if not isinstance(m,trimesh.Trimesh):raise TypeError('Expected one mesh')
v=np.asarray(m.vertices,dtype=np.float64);f=np.asarray(m.faces,dtype=np.int64)
if p.suffix.lower()=='.stl':
 v,inverse=np.unique(v,axis=0,return_inverse=True); f=inverse[f]
mesh=trimesh.Trimesh(vertices=v,faces=f,process=False)
e=np.bincount(mesh.edges_unique_inverse,minlength=len(mesh.edges_unique)); area=mesh.area_faces
ed=mesh.edges_unique; length=np.linalg.norm(v[ed[:,0]]-v[ed[:,1]],axis=1)
_,_,pairs,_,_=cgal.remesh_self_intersections(v,f,detect_only=True)
res={'input':str(p),'vertex_handling':'exact coordinate weld' if p.suffix.lower()=='.stl' else 'original indexed vertices','faces':len(f),'vertices':len(v),'components':len(mesh.split(only_watertight=False)),'watertight':bool(mesh.is_watertight),'winding_consistent':bool(mesh.is_winding_consistent),'positive_volume':bool(mesh.volume>0),'volume_mm3':float(mesh.volume),'edge_incidence_not_two':int((e!=2).sum()),'boundary_edges':int((e==1).sum()),'zero_area_faces':int((area==0).sum()),'min_area_mm2':float(area.min()),'minimum_edge_mm':float(length.min()),'cgal_self_intersection_face_pairs':len(pairs),'self_intersection_face_pairs':pairs.tolist(),'elapsed_s':time.monotonic()-start,'limitations':['CGAL checks geometry represented in this file; it does not establish physical clearance or manufacturing fit.','Tiny features and near-zero edges may collapse in float32 formats; validate every exported format separately.']}
s=json.dumps(res,indent=2)+'\n'
if len(sys.argv)>2:Path(sys.argv[2]).write_text(s)
print(s)
