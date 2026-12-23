"""Run with Blender --background --factory-startup --python-exit-code 1 --python lab/studio/blender.py"""
import bpy, json, math, tempfile, subprocess
from pathlib import Path
from mathutils import Vector,Quaternion
here=Path(__file__).resolve().parent
if not bpy.app.background:raise RuntimeError("Use a fresh background Blender process")
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'geometry.json'
    subprocess.run(['node',str(here/'export.cjs'),str(f)],check=True)
    data=json.loads(f.read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='01  ARIC  |  Exploded study'
meshes={}
materials={}
def material(c):
    if c not in materials:
        m=bpy.data.materials.new(f'ARIC  {c:06x}')
        rgb=[((c>>s)&255)/255 for s in (16,8,0)]
        m.diffuse_color=(*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in rgb),1)
        m.metallic=.45 if c in [0x92aaba,0x536e80,0xedaf58] else .055
        m.roughness=.4
        m.use_nodes=True
        shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value=m.diffuse_color
        shader.inputs['Metallic'].default_value=m.metallic
        shader.inputs['Roughness'].default_value=.4
        materials[c]=m
    return materials[c]
def build(node,coll,parent=None):
    geo=None
    if 'mesh' in node:
        key=node['mesh'],node['color']
        if key not in meshes:
            vs,tri,norm=data['geometry'][key[0]]
            geo=bpy.data.meshes.new('Part '+str(key[0]))
            geo.from_pydata(list(zip(*[iter(vs)]*3)),[],list(zip(*[iter(tri)]*3)))
            geo.update()
            geo.polygons.foreach_set('use_smooth',[True]*len(geo.polygons))
            geo.normals_split_custom_set_from_vertices(list(zip(*[iter(norm)]*3)))
            geo.materials.append(material(key[1]))
            meshes[key]=geo
        geo=meshes[key]
    lab=node['info'].get('label')
    if lab:
        geo=bpy.data.curves.new('Mark','FONT')
        geo.body=lab['s'];geo.align_x='CENTER';geo.align_y='CENTER';geo.size=min(lab['h']*.85,lab['w']*1.5/len(lab['s']))
        geo.materials.append(material(lab['c']))
    obj=bpy.data.objects.new(node['name'] or parent.name.split('.')[0]+' detail',geo)
    coll.objects.link(obj)
    obj.parent=parent
    obj.location=node['pos']
    q=node['q'];obj.rotation_mode='QUATERNION';obj.rotation_quaternion=Quaternion((q[3],*q[:3]))
    obj.scale=node['scale']
    if not geo:obj.empty_display_size=.001
    d=node['info']
    if 'id' in d:
        for key in ['id','spec','desc','link']:obj[key]=d[key]
        if d['cat']==6:obj.hide_render=True;obj.hide_viewport=True
        for frame,factor in [(1,0),(32,0),(112,1),(151,1),(231,0),(240,0)]:
            obj.location=Vector(d['home'])+Vector(d['delta'])*factor
            obj.keyframe_insert('location',frame=frame)
    for child in node['children']:
        target=coll
        if 'id' in child['info'] or node['name']=='Hospital':
            target=bpy.data.collections.new(child['name'])
            coll.children.link(target)
            if child['info'].get('cat')==6:target.hide_render=target.hide_viewport=True
        build(child,target,obj)
    return obj
def setup(scene,pos,target,width):
    scene.unit_settings.system='METRIC'
    scene.render.resolution_x=1440;scene.render.resolution_y=1080;scene.render.resolution_percentage=100
    scene.render.fps=24;scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=True
    scene.world=bpy.data.worlds.new('Soft daylight');scene.world.color=(.68,.78,.89)
    scene.world.use_nodes=True
    background=next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND')
    background.inputs['Color'].default_value=(.72,.82,.95,1)
    background.inputs['Strength'].default_value=.72
    cd=bpy.data.cameras.new('Study');cam=bpy.data.objects.new('Study camera',cd);scene.collection.objects.link(cam)
    cd.type='ORTHO';cd.ortho_scale=width;cam.location=pos;cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler();scene.camera=cam
    for n,loc,energy in [('Key',(2,-3,5),2.2),('Fill',(-2,1,3),1.25)]:
        light=bpy.data.lights.new(n,'SUN');light.energy=energy;light.angle=.36
        ob=bpy.data.objects.new(n,light);scene.collection.objects.link(ob)
        ob.rotation_euler=Vector(loc).to_track_quat('Z','Y').to_euler()
    return cam
sc.frame_start=1;sc.frame_end=240
rig=build(data['robot'],sc.collection)
rig.scale=(.001,)*3;rig.rotation_quaternion=Quaternion((1,0,0),math.pi/2)
cam=setup(sc,(2.2,-2.8,1.85),(0,0,.4),1.45)
for frame,h,w in [(1,0,1.45),(32,0,1.45),(112,.29,2.94),(151,.29,2.94),(231,0,1.45),(240,0,1.45)]:
    cam.location.z=1.85+h;cam.data.ortho_scale=w;cam.keyframe_insert('location',frame=frame);cam.data.keyframe_insert('ortho_scale',frame=frame)
sc.frame_set(1)
for i,node in enumerate(data['hospital']['children'][:2]):
    scene=bpy.data.scenes.new(f'0{i+2}  Hospital  |  L{i+1}')
    item=build(dict(data['hospital'],children=[node]+data['hospital']['children'][2:]),scene.collection)
    item.rotation_quaternion=Quaternion((1,0,0),math.pi/2)
    setup(scene,(23,-38,34),(19,-10,0),41)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            sp=a.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(here.parents[1]/'ARIC-Assembly.blend'),compress=True)
print('ARIC scenes',len(bpy.data.scenes),'objects',len(bpy.data.objects))
