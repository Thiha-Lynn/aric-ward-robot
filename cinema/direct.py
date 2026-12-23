"""Bake the complete film into native Blender keys. Run on ARIC-Assembly.blend."""
import bpy,json,csv,math,bisect
from pathlib import Path
from mathutils import Vector,Quaternion
from math import sin,cos,pi
D=Path(__file__).resolve().parent
s=bpy.context.scene
assert bpy.app.background and len(bpy.data.scenes)==3
plan=json.loads((D/'plan.json').read_text(encoding='utf8'))
spec=plan['parts']
parts={o['id']:o for o in s.objects if o.get('id')}
rig=parts['body'].parent
s.name='ARIC  |  One round'
s.frame_start=1;s.frame_end=11520;s.render.fps=24
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=True;s.cycles.max_bounces=5
s.render.use_persistent_data=True
s.render.use_motion_blur=False
cam=s.camera;cam.name='CAM_OneRound';cam.animation_data_clear();cam.data.animation_data_clear()
cam.data.type='PERSP';cam.data.sensor_width=36;cam.data.clip_start=.001;cam.data.clip_end=65
cam.rotation_mode='QUATERNION'
for o in parts.values():o.animation_data_clear()
studio=Vector((0,50,0))
def link(name,data=None,parent=None):
    o=bpy.data.objects.new(name,data);s.collection.objects.link(o);o.parent=parent;return o
def material(name,c,metal=0,rough=.42,glow=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    sh=m.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Base Color'].default_value=(*c,1);m.diffuse_color=(*c,1)
    sh.inputs['Roughness'].default_value=rough;sh.inputs['Metallic'].default_value=metal
    if glow:
        sh.inputs['Emission Color'].default_value=(*c,1);sh.inputs['Emission Strength'].default_value=glow
    return m
cube={}
def box(name,pos,dims,m,parent=None,bevel=0):
    if m not in cube:
        me=bpy.data.meshes.new(name)
        me.from_pydata([(x*.5,y*.5,z*.5) for x in [-1,1] for y in [-1,1] for z in [-1,1]],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
        me.materials.append(m);cube[m]=me
    o=link(name,cube[m],parent);o.location=pos;o.scale=dims
    if bevel:
        mod=o.modifiers.new('Edge','BEVEL');mod.width=bevel;mod.segments=3
    return o
def line(name,pts,r,m,parent):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2
    sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
    for p,v in zip(sp.points,pts):p.co=(*v,1)
    c.materials.append(m);return link(name,c,parent)
def light(pos,power,size,col,target):
    l=bpy.data.lights.new('Softbox','AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=col
    o=link('Softbox',l);o.location=pos;o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def key(o,k,v,f):
    setattr(o,k,v);o.keyframe_insert(data_path=k,frame=f)
def text(name,t,pos,size,m,rot=(pi/2,0,0)):
    f=bpy.data.curves.new(name,'FONT');f.body=t;f.size=size;f.align_x=f.align_y='CENTER';f.extrude=.002
    f.materials.append(m);o=link(name,f);o.location=pos;o.rotation_euler=rot;return o
ink=material('Deep ocean',(.006,.023,.041),.25,.3)
pearl=material('Snow',(.8,.87,.9),0,.23)
al=material('Satin steel',(.39,.48,.54),.7,.25)
jade=material('Signage',(.01,.24,.24))
aqua=material('Aqua',(.03,.83,.77),glow=2)
day=material('Clerestory',(.7,.89,1),glow=1.8)
warm=material('Linear lights',(1,.92,.8),glow=3)
for ob in s.objects:
    if ob.type=='LIGHT':ob.data.energy=.68
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.32
box('Reflective plinth',(0,50,-.065),(11,11,.12),ink)
for i in range(24):
    a=i*pi/12
    o=box('Gallery panel',(5*cos(a),50+5*sin(a),3),(.15,1.34,7),ink)
    o.rotation_euler.z=a
    box('Gallery light',(4.86*cos(a),50+4.86*sin(a),2),(.022,.022,4),aqua if i%3 else warm)
light((1.9,48.5,3.4),125,2,(1,.89,.76),(0,50,.4))
light((-1.8,50.8,2.4),165,1.4,(.55,.81,1),(0,50,.4))
light((0,51.4,1.3),35,1,(.84,.97,1),(0,50,.4))
# Link the two plan-derived floors and preserve their separate local coordinate systems.
doors=[]
for n in [1,2]:
    shift=(n-1)*50
    source=next(c for c in bpy.data.scenes if c.name.startswith('0'+str(n+1)))
    floor=next(o for o in source.objects if o.name.startswith('Hospital') and not o.parent)
    floor.location.x=shift
    for o in list(source.objects):
        if o.type in ['CAMERA','LIGHT']:continue
        # Omit static staff proxies when replaying measured navigation.
        par=o
        while par.parent and par.parent!=floor:par=par.parent
        if par.name.startswith('Staff'):continue
        s.collection.objects.link(o)
        if o.type=='MESH' and abs(o.location.z-6.57)<.01 and abs(o.location.y-1.03)<.01:
            doors.append((n,o,o.location.copy()))
    X=lambda a: a+shift
    box('Ceiling',(X(19),-9.8,3.21),(36,.0+17.6,.09),pearl)
    for i in range(2,37,3):
        for z in [3.5,8.4,12.5,16.5]:
            box('Recessed panel',(X(i),-z,3.15),(1.8,.58,.035),warm)
        for z in [8.4,12.5]:light((X(i),-z,3.09),42,2.45,(.91,.97,1),(X(i),-z,0))
        box('Daylight',(X(i+1),-1.18,1.55),(2.54,.04,1.53),day)
        for j in range(7):box('Blind',(X(i+1),-1.215,.92+j*.21),(2.61,.06,.015),al)
    for z in [4,16]:
        for x in [5,12,19,26,33]:light((X(x),-z,3),115,3.2,(1,.93,.8),(X(x),-z,0))
    # Ceramic finish and brushed handrails run between door openings.
    for b in json.loads((D.parent/'lab/scene.json').read_text(encoding='utf8'))['boxes']:
        if b['kind']!='wall':continue
        x,y,w,d=b['x'],b['y'],b['w'],b['d']
        if y==1:continue
        box('Wall extension',(X(x),-y,1.94),(w-.015,d-.015,2.41),pearl)
        if w>d:
            for sign in [-1,1]:
                box('Handrail',(X(x),-y+sign*.122,.96),(w,.065,.081),al,None,.22)
                box('Wayfinding ribbon',(X(x),-y+sign*.081,2.38),(w,.009,.12),jade)
    for x,z,t in [(9,6.58,'PHARMACY' if n==1 else 'WARD A'),(21,6.58,'LABORATORY' if n==1 else 'NURSES'),(15,14.42,'OUTPATIENTS' if n==1 else 'WARD B'),(26,14.42,'SUPPLIES' if n==1 else 'TREATMENT'),(4,14.42,'DOCK' if n==1 else 'STAFF')]:
        sign=1 if z<10 else -1
        box('Room sign',(X(x),-z,2.47),(2,.21,.42),jade)
        text('Department',t,(X(x),-z-sign*.11,2.47),.196,pearl,(pi/2,0,0 if sign==1 else pi))
        for q in [-1,1]:box('Frame',(X(x+q*.96),-z,1.19),(.09,.23,2.39),al)
    for i in [-1,1]:
        box('Lift stainless panel',(X(31+1.43*i),-4.83,1.51),(.055,3.25,3),al)
        box('Lift handrail',(X(31+1.36*i),-4.88,.97),(.065,3,.055),ink)
        box('Lift bar',(X(31+.93*i),-3.26,1.42),(.045,.08,2.54),warm)
    box('Landing plate',(X(31),-3.29,1.68),(1.4,.08,.68),ink)
    text('Verified level','L 0'+str(n),(X(31),-3.34,1.68),.39,aqua)
    box('Lift fascia',(X(31),-6.58,2.77),(2.4,.15,.76),pearl)
    # A thin polished finish below the floor grid.
    box('Porcelain',(X(19),-9.85,.009),(35.8,17.45,.006),material('Tile '+str(n),(.54,.65,.69),.12,.21))
    for x in range(2,37):box('Joint',(X(x),-9.85,.0125),(.005,17.42,.001),al)
    for y in range(2,19):box('Joint',(X(19),-y,.0125),(35.7,.005,.001),al)
assert len(doors)==4,len(doors)
# A second bench in the studio for the signal diagram.
boardIDs=['dock','bms','power','driver','safe','hmi','pi','hub','pico','cargo']
layout={id:Vector(((j%5-2)*.176, .131 if j<5 else -.131,.06)) for j,id in enumerate(boardIDs)}
harness=link('Signal stage');scan=link('Scan stage')
pulses=[]
palette={k:material(k,col,glow=1.3) for k,col in {'Power':(1,.05,.014),'Motor':(1,.53,.01),'Stop':(.65,.07,1),'Supply':(.06,.76,.2),'Data':(.01,.39,1)}.items()}
for j,(a,b,k) in enumerate(plan['routes']):
    v=layout[a];w=layout[b];u=Vector((v.x+(j%4-1.5)*.01,v.y,.078));z=Vector((w.x-(j%5-2)*.01,w.y,.078))
    side=u.y*z.y>0
    rail=(.22 if v.y>0 else -.22)+(j%4)*.009 if side else (j%5-2)*.013
    pts=[u,Vector((u.x,rail,.091)),Vector((z.x,rail,.091)),z]
    line(k,pts,.0022,palette[k],harness)
    pulse=box('Pulse '+k,(0,0,0),(.009,)*3,warm,harness,.43);pulses.append((pulse,pts))
for i in range(-32,33):
    a=i*pi/32
    line('LiDAR',[(0,-.175,.75),(.92*sin(a),-.175-.92*cos(a),.75)],.00053,aqua,scan)
    if abs(i)<=16:
        line('Floor sensing',[(.063,-.317,.115),(.063+.044*i,-1.41,.002)],.00085,palette['Motor'],scan)
rows=[]
with (D.parent/'reports/measured/0004-r0.csv').open() as file:
    for r in csv.DictReader(file):
        if r['request']=='state' and r['phase'] not in ('ready','reset','boot'):rows.append(r)
times=[float(r['elapsed']) for r in rows]
def get(t):
    j=bisect.bisect_right(times,t)
    a=rows[max(j-1,0)];b=rows[min(len(rows)-1,j)]
    u=0 if a['floor']!=b['floor'] else max(0,min(1,(t-float(a['elapsed']))/max(.00001,float(b['elapsed'])-float(a['elapsed']))))
    num=lambda k:float(a[k])*(1-u)+float(b[k])*u
    y=float(a['yaw']);dy=float(b['yaw'])-y
    return Vector((num('x')+(int(a['floor'])-1)*50,-num('y'),.014)),pi/2-y-u*math.atan2(sin(dy),cos(dy)),num('total'),a
def pose(f,pos,target,lens):
    direction=Vector(target)-Vector(pos)
    q=direction.to_track_quat('-Z','Y')
    if q.dot(cam.rotation_quaternion)<0:q.negate()
    key(cam,'location',pos,f);key(cam,'rotation_quaternion',q,f)
    key(cam.data,'lens',lens,f)
    key(cam.data.dof,'focus_distance',direction.length,f)
cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=8
off=Vector((0,155,0))
wheel=[p for p in parts if p.startswith('wheel')]
def initpose(k,expl=0):
    for id,o in parts.items():
        d=spec[id]
        v=Vector(d['home'])+Vector(d['delta'])*expl
        if k in parts:
            v=Vector((0,0,0)) if k==id else Vector((32000,0,0))
        if k=='network':
            v=Vector((layout[id].x,layout[id].z,-layout[id].y))*1000 if id in layout else Vector((32000,0,0))
        key(o,'location',v,f)
marker=link('Recorded location')
line('Location halo',[(.68*cos(a*pi/32),.68*sin(a*pi/32),0) for a in range(65)],.062,palette['Motor'],marker)
for j,shot in enumerate(plan['shots']):
    start=1+j*360;end=start+359;_,name,k,words,*travel=shot
    s.timeline_markers.new(name,frame=start)
    for f in [start,end]:
        initpose(k)
        if not travel:key(marker,'location',off,f)
        for obj,which in [(harness,'network'),(scan,'scan')]:key(obj,'location',studio if k==which else off,f)
    if k=='split':
        for f in [start+130,start+285]:initpose(k,1)
    if k=='network':
        for dot,points in pulses:
            for m in range(360):
                if m%3 and m!=359:continue
                z=m/90*3;h=int(z)%3
                key(dot,'location',points[h].lerp(points[h+1],z%1),start+m)
    if k=='scan':
        for i in range(7):key(scan,'rotation_euler',(0,0,.054*sin(i*pi/2)),start+round(i*359/6))
    for m in list(range(0,359,6 if travel else 24))+[359]:
        f=start+m;u=m/359
        if travel:
            t=travel[0]+u*(travel[1]-travel[0]);p,y,dist,r=get(t)
            # Step through relocation on adjacent frames. No interpolation through the other building.
            if m and (p-previous).length>20:
                for obj,prop in [(rig,'location'),(cam,'location'),(cam,'rotation_quaternion')]:obj.keyframe_insert(data_path=prop,frame=f-1)
            previous=p.copy()
            key(rig,'location',p,f)
            key(marker,'location',p+Vector((0,0,.034)) if k=='map' and j else off,f)
            key(rig,'rotation_quaternion',Quaternion((0,0,1),y)@Quaternion((1,0,0),pi/2),f)
            for id in wheel:key(parts[id],'rotation_quaternion',Quaternion((1,0,0),dist/.11),f)
            for n,o,v in doors:
                o.location=v.copy()
                if n==int(r['floor']) and r['phase'] in ['enter','exit']:o.location.x+=math.copysign(.94,v.x-31)
                o.keyframe_insert(data_path='location',frame=f)
            # Use an elevated cutaway for the floor plan, and corridor tracking for the other shots.
            if j==0:
                pose(f,(3.15+u*3.75,-8.38,1.62-.5*u),(14,-7.83,1.21),26)
            elif k=='map':
                center=Vector((19+(int(r['floor'])-1)*50,-9.85,0))
                pose(f,center+Vector((-3+6*u,-10,31-2*u)),center,28)
            else:
                inside=p.y>-6.7 or p.y<-14
                distcam=1.27 if inside else 1.78
                vec=Vector((.65 if j%2 else -.62,-1,.74)).normalized()*distcam
                if p.y>-6.7:vec.y=-.86
                if p.y<-14:vec.y=1.0
                if p.x%50>28 and p.y>-8.2:vec=Vector((.48,-1.04,1.2))
                if -8.35<p.y<-6.7:vec.y=-1.02
                if -14<=p.y<-12:vec.y=1.08
                if -12<=p.y<=-8.35:vec=Vector((.26,-.23,1.65))
                pose(f,p+Vector((0,0,.4))+vec,p+Vector((0,0,.4)),23 if inside else 26)
        else:
            if m in (0,359):
                key(rig,'location',studio,f);key(rig,'rotation_quaternion',Quaternion((1,0,0),pi/2),f)
                for id in wheel:key(parts[id],'rotation_quaternion',Quaternion((1,0,0),0),f)
            a=.51+u*.82;pitch=.34;lens=50;radius=3.22;aim=studio+Vector((0,0,.39))
            if k=='split':pitch=.42;radius=4.41;aim.z=.69;lens=37
            if k=='scan':pitch=.59;radius=4.18;aim.y-=.32
            if k=='network':pitch=1.25;a=.36*u-.18;radius=1.91;lens=50;aim.z=.06
            if k in parts:
                aim=studio+Vector((0,0,.19))
                key(rig,'location',aim,f)
                radius={'screen':.64,'driveL':1.04,'wheelLF':.887,'wheelRF':.887,'down':.32,'latch':.39}.get(k,.51)
                if k in boardIDs:pitch=1.17;a=.58*u-.29
                if k=='screen':a=pi-.36+.52*u
                if k.startswith('wheel') or k=='driveL':a=(1.13+.6*u)*(-1 if k=='wheelRF' else 1);pitch=.18
                if k in wheel:key(parts[k],'rotation_quaternion',Quaternion((1,0,0),u*4),f)
            pose(f,aim+Vector((sin(a)*cos(pitch),-cos(a)*cos(pitch),sin(pitch)))*radius*(1.04-.08*u),aim,lens)
# Hide the ceiling only in overhead views, like an architectural cutaway.
for o in [o for o in s.objects if o.name.startswith(('Ceiling','Recessed panel'))]:
    for j,shot in enumerate(plan['shots']):
        val=shot[2]=='map' and j!=0
        if j and val==(plan['shots'][j-1][2]=='map' and j>1):continue
        key(o,'hide_render',val,1+j*360);key(o,'hide_viewport',val,1+j*360)
for act in bpy.data.actions:
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for pt in curve.keyframe_points:pt.interpolation='LINEAR'
s.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'ARIC-Film.blend'),compress=True)
print('Baked',s.frame_end,len(s.timeline_markers),len(s.objects))
