"""Render assembly in saved master coordinates; exploded offsets are Z-only display copies."""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
import bmesh

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"previews"
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1600; scene.render.resolution_y=1200; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.83,0.87,0.91,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.7
scene.render.image_settings.color_mode='RGB'
scene.render.resolution_percentage=100

def mat(name, color, rough=.55, alpha=1.0, emission=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,alpha); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*color,alpha)
    bs.inputs['Roughness'].default_value=rough
    if alpha<1:
        m.surface_render_method='BLENDED'; m.show_transparent_back=True
        bs.inputs['Alpha'].default_value=alpha
    if emission:
        bs.inputs['Emission Color'].default_value=(*emission,1); bs.inputs['Emission Strength'].default_value=1.2
    return m

covermat=mat('V23 + R07 cover',(0.23,.34,.46),.48)
bottommat=mat('Lower enclosure',(0.40,.44,.49),.62)
pcbmat=mat('PCB',(0.12,.40,.26),.60)
compmat=mat('Installed component bodies',(.72,.52,.22),.4)
pinmat=mat('Header pins',(.83,.70,.39),.28)
redmat=mat('Measured common volume diagnostic',(.95,.035,.025),.24,.70,(.6,.01,.005))

def import_stl(path, name, material):
    before=set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=str(path))
    added=[o for o in bpy.data.objects if o not in before and o.type=='MESH']
    for i,o in enumerate(added):
        o.name=name if i==0 else name+f'_{i}'
        o.data.materials.clear(); o.data.materials.append(material)
    return added

cover=import_stl(ROOT/'exports/lid.stl','V23_R07_cover',covermat)[0]
before=set(bpy.data.objects)
bpy.ops.wm.obj_import(filepath=str(ROOT/'references/assembly.obj'), forward_axis='Y', up_axis='Z')
refs=[o for o in bpy.data.objects if o not in before and o.type=='MESH']
for o in refs:
    if o.name.startswith('Scaled_Bottom'): o.data.materials.clear(); o.data.materials.append(bottommat)
    elif o.name.startswith('PCB_'): o.data.materials.clear(); o.data.materials.append(pcbmat)
    elif 'Contact' in o.name or 'Pins' in o.name or 'Header' in o.name: o.data.materials.clear(); o.data.materials.append(pinmat)
    else: o.data.materials.clear(); o.data.materials.append(compmat)
oldbottom=next(o for o in refs if o.name.startswith('Scaled_Bottom'))
refs.remove(oldbottom); bpy.data.objects.remove(oldbottom,do_unlink=True)
bottom=import_stl(ROOT/'exports/base.stl','Scaled_Bottom',bottommat)[0]; refs.append(bottom)
pcb=next(o for o in refs if o.name.startswith('PCB_'))

def lighting():
    def area(name,loc,power,size):
        d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size
        o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc
        o.rotation_euler=(Vector((0,0,5))-o.location).to_track_quat('-Z','Y').to_euler()
    area('Key',(-80,-110,155),95000,95); area('Fill',(125,-20,95),62000,90); area('Rim',(10,115,125),105000,85)
lighting()
def camera(name, eye, target, scale, filename, up='Y'):
    d=bpy.data.cameras.new(name); d.type='ORTHO'; d.ortho_scale=scale
    o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=eye
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z',up).to_euler(); scene.camera=o
    scene.render.filepath=str(OUT/filename); bpy.ops.render.render(write_still=True)

# Base and all references retain saved source placements. Cover is exactly at its saved placement.

cover.hide_render=False
cover.data.materials.clear(); cover.data.materials.append(covermat)
covermat.diffuse_color=(.23,.34,.46,1)
camera('Native-coordinate closed assembly diagnostic', (150,-185,155),(0,0,5),190,'closed-assembly.png')


cover.location.z+=55
for o in refs:
 if o!=bottom:o.location.z+=25
camera('Exploded',(155,-195,190),(0,0,20),225,'exploded-assembly.png')
cover.location.z-=55
for o in refs:
 if o!=bottom:o.location.z-=25
camera('Top',(0,0,205),(0,0,4),150,'lid-top.png')
camera('Underside',(0,0,-205),(0,0,4),150,'lid-underside.png')
