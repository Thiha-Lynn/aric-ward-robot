"""Blender-side worker. Run via render.py, never on the live edit file."""
from pathlib import Path
import bpy,sys,time,os
dest,device,width,samples,mode,first,last=sys.argv[sys.argv.index('--')+1:]
dest=Path(dest);dest.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
if s.frame_end!=11520 or s.render.fps!=24 or len(s.timeline_markers)!=32:raise RuntimeError('Unexpected film timeline')
s.render.resolution_x=int(width);s.render.resolution_y=int(width)*9//16
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=20
s.cycles.samples=int(samples);s.cycles.device='CPU'
s.render.use_persistent_data=True;s.cycles.use_denoising=True
if device!='CPU':
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type=device;prefs.refresh_devices()
    names=[]
    for dev in prefs.devices:
        dev.use=dev.type==device
        if dev.use:names.append(dev.name)
    if not names:raise RuntimeError('No '+device+' GPU visible in Blender. Check driver or request a compatible backend.')
    print('ARIC enabled devices',names,flush=True);s.cycles.device='GPU'
else:print('ARIC explicit CPU mode',flush=True)
frames=range(int(first),int(last)+1)
if mode=='proof':frames=[i*360+181 for i in range(32)]
if mode=='test':frames=[181,541,1621,2701,3061,4141,7021,9181]
total=0;started=time.monotonic()
for f in frames:
    file=dest/f'{f:05}.png'
    if file.exists():continue
    s.frame_set(f)
    if s.camera is None:raise RuntimeError('Missing camera')
    tmp=dest/f'.{f:05}-{os.getpid()}.png'
    s.render.filepath=str(tmp)
    t=time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):raise RuntimeError('Render cancelled')
    tmp.replace(file);total+=1
    print('ARIC rendered',f,'in',round(time.monotonic()-t,2),'s',flush=True)
if total:
    avg=(time.monotonic()-started)/total
    print('ARIC seconds per frame',round(avg,2),'rough 11520-frame hours at these settings',round(avg*3.2,2),flush=True)
