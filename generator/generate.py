"""Deterministic mechanical build and standalone seeded Voronoi height-shell generator."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np,trimesh,manifold3d as md,yaml
ROOT=Path(__file__).resolve().parents[1]
def load(p):
 m=trimesh.load_mesh(p,process=False);v,i=np.unique(m.vertices,axis=0,return_inverse=True)
 return md.Manifold(md.Mesh64(np.ascontiguousarray(v),np.ascontiguousarray(i[m.faces],dtype=np.uint64)))
def save(m,p):
 assert m.status()==md.Error.NoError
 q=m.to_mesh64();trimesh.Trimesh(q.vert_properties[:,:3],q.tri_verts,process=False).export(p)
def seeded(c,out):
 # Closed structured shell: smooth nearest/second-nearest Voronoi ridge relief.
 nx,ny=c['grid'];w,h=c['size_mm'];x=np.linspace(-w/2,w/2,nx);y=np.linspace(-h/2,h/2,ny);X,Y=np.meshgrid(x,y)
 rng=np.random.default_rng(c['seed']);b=c['border_mm'];s=np.c_[rng.uniform(-w/2+b,w/2-b,c['cells']),rng.uniform(-h/2+b,h/2-b,c['cells'])]
 d=(X[:,:,None]-s[:,0])**2+(Y[:,:,None]-s[:,1])**2;ij=np.argsort(d,axis=2)[:,:,:2];a=np.take_along_axis(d,ij,axis=2);sep=np.linalg.norm(s[ij[:,:,0]]-s[ij[:,:,1]],axis=2)
 r=np.clip((a[:,:,1]-a[:,:,0])/(2*sep*np.maximum(sep*.5,2)),0,1);t=np.clip(np.minimum(w/2-abs(X),h/2-abs(Y))/c['perimeter_fade_mm'],0,1)
 z=c['thickness_mm']+c['relief_mm']*r*t*t*(3-2*t)
 v=np.r_[np.c_[X.ravel(),Y.ravel(),z.ravel()],np.c_[X.ravel(),Y.ravel(),np.zeros(nx*ny)]];f=[];n=nx*ny
 for j in range(ny-1):
  for i in range(nx-1):
   a=j*nx+i;b=a+1;d=a+nx;e=d+1;f.extend([[a,b,e],[a,e,d],[a+n,e+n,b+n],[a+n,d+n,e+n]])
 ring=list(range(nx))+[j*nx+nx-1 for j in range(1,ny)]+list(range(n-2,n-nx-1,-1))+[j*nx for j in range(ny-2,0,-1)]
 for a,b in zip(ring,ring[1:]+ring[:1]):f.extend([[a,a+n,b+n],[a,b+n,b]])
 m=trimesh.Trimesh(v,np.array(f),process=False);m.export(out);return {'seed':c['seed'],'cells':c['cells'],'historical_V23_identity':'not established; standalone shell variant only'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--config',type=Path,default=Path(__file__).parent/'presets/doesbot-original.yaml');p.add_argument('--output',type=Path);p.add_argument('--mechanical',action='store_true');a=p.parse_args();c=yaml.safe_load(a.config.read_text())
 if not a.mechanical:
  out=a.output or ROOT/'exports/voronoi-example.stl';out.parent.mkdir(parents=True,exist_ok=True);print(json.dumps(seeded(c,out)));return
 lid=load(ROOT/'exports/lid.stl');base=load(ROOT/'references/base-original.stl')
 # Actual mating band ends at original base top Z=1.5. Profile derived from lid sections.
 profile=md.CrossSection()
 for z in [.001,.375,.75,1.125,1.499]:profile=profile+lid.slice(z)
 allowance=c['mating_allowance_mm'];tool=profile.simplify(0.005).offset(allowance,md.JoinType.Round,circular_segments=32).simplify(0.005).extrude(1.5)
 result=base-tool
 import igl.copyleft.cgal as cgal
 ba=base.to_mesh64();to=tool.to_mesh64();vv,ff,_=cgal.mesh_boolean(np.asarray(ba.vert_properties)[:,:3],np.asarray(ba.tri_verts,dtype=np.int64),np.asarray(to.vert_properties)[:,:3],np.asarray(to.tri_verts,dtype=np.int64),'difference')
 vv,ii=np.unique(vv,axis=0,return_inverse=True);ff=ii[ff]
 ff=np.asarray([np.roll(row,-int(np.argmin(row))) for row in ff]);ff=ff[np.lexsort((ff[:,2],ff[:,1],ff[:,0]))]
 trimesh.Trimesh(vv,ff,process=False).export(ROOT/'exports/base.stl')
 save(tool,ROOT/'references/mating-allowance-tool.stl')
 report={'mating_allowance_mm':allowance,'radial_XY_allowance':True,'band_z_mm':[0,1.5],'datum':'PCB XY Z-up; existing identity registration; base roof band relieved around lid profile','base_lid_common_mm3':(result^lid).volume(),'removed_volume_mm3':base.volume()-result.volume(),'components':len(result.decompose()),'physical_fit':'unverified provisional PLA 0.4mm-nozzle preset; printer/profile not inspected'}
 (ROOT/'validation/mating.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if __name__=='__main__':main()
