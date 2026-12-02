from pathlib import Path
import zipfile,xml.etree.ElementTree as E,numpy as np,trimesh,json
P=Path(__file__).resolve().parents[1]
ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';E.register_namespace('',ns)
for name in ['lid','base']:
 m=trimesh.load_mesh(P/'exports'/f'{name}.stl',process=False);v,i=np.unique(m.vertices,axis=0,return_inverse=True);f=i[m.faces]
 root=E.Element('{'+ns+'}model',unit='millimeter');res=E.SubElement(root,'resources');o=E.SubElement(res,'object',id='1',type='model');me=E.SubElement(o,'mesh');ve=E.SubElement(me,'vertices');tr=E.SubElement(me,'triangles')
 for x in v:E.SubElement(ve,'vertex',x=repr(float(x[0])),y=repr(float(x[1])),z=repr(float(x[2])))
 for x in f:E.SubElement(tr,'triangle',v1=str(x[0]),v2=str(x[1]),v3=str(x[2]))
 E.SubElement(E.SubElement(root,'build'),'item',objectid='1')
 out=P/'exports'/f'{name}.3mf'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  z.writestr('3D/3dmodel.model',E.tostring(root,encoding='utf-8',xml_declaration=True))
 with zipfile.ZipFile(out) as z:
  r=E.fromstring(z.read('3D/3dmodel.model'));q=np.array([[float(e.attrib[k]) for k in ['x','y','z']] for e in r.iter() if e.tag.endswith('vertex')]);assert np.array_equal(v,q)
 print(name,'3MF roundtrip exact vertices',len(v),len(f))
