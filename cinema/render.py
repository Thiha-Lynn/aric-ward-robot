"""ARIC render manager. Standard Python 3.10+, Blender 5.2, FFmpeg and FFprobe."""
from __future__ import annotations
import argparse,hashlib,json,os,shutil,struct,subprocess,sys,tempfile,zlib
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parent
OUT=ROOT/'render-output'
MOVIE=D/'ARIC-Film.blend'
AUDIO=D/'audio/One-Round.m4a'
TOTAL=11520

def tool(name):
    exe=os.environ.get('ARIC_'+name.upper()) or shutil.which(name)
    if not exe and name=='blender':
        if sys.platform=='darwin':exe='/Applications/Blender.app/Contents/MacOS/Blender'
        if os.name=='nt':
            base=Path(os.environ.get('ProgramFiles',r'C:\Program Files'))/'Blender Foundation'
            exe=next(iter(sorted(base.glob('Blender 5.2*/blender.exe'),reverse=True)),None)
    if not exe or not Path(exe).is_file():raise SystemExit(f'Cannot find {name}. See cinema/README.md or set ARIC_{name.upper()} to its executable.')
    return str(exe)

def probe(file):
    return json.loads(subprocess.check_output([tool('ffprobe'),'-v','error','-show_streams','-show_format','-show_chapters','-print_format','json',str(file)]))
def key(width,samples):
    # Device-independent job identity permits disjoint chapter assignments.
    sha=hashlib.sha256(f'5.2-{width}-{samples}'.encode())
    for name in [MOVIE,D/'worker.py']:
        sha.update(name.read_bytes().replace(b'\r\n',b'\n') if name.suffix=='.py' else name.read_bytes())
    return sha.hexdigest()[:12]
def check_png(file,width):
    try:
        with file.open('rb') as f:
            if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
            image=False
            while True:
                size,typ=struct.unpack('>I4s',f.read(8))
                if size>67108864:return False
                buf=f.read(size)
                if len(buf)!=size or zlib.crc32(typ+buf)!=struct.unpack('>I',f.read(4))[0]:return False
                if typ==b'IHDR' and struct.unpack('>II',buf[:8])!=(width,width*9//16):return False
                if typ==b'IDAT':image=True
                if typ==b'IEND':return image
    except (OSError,struct.error):return False
def checked(folder,seq,width):
    for i in seq:
        p=folder/f'{i:05}.png'
        if not check_png(p,width):raise SystemExit(f'Missing or damaged frame {i} in {folder}. Resume the same job before encoding.')
def prepare(folder,seq,width):
    folder.mkdir(exist_ok=True,parents=True)
    for i in seq:
        p=folder/f'{i:05}.png'
        if p.exists() and not check_png(p,width):
            print('Quarantining invalid frame',i)
            p.replace(p.with_suffix('.bad'))
def validate(file):
    data=probe(file)
    streams={st['codec_type']:st for st in data['streams'] if st['codec_type']!='data'}
    if not {'video','audio','subtitle'}<=streams.keys() or len(data['chapters'])!=32:raise RuntimeError('Incomplete output streams or chapter markers')
    if int(streams['video']['nb_frames'])!=TOTAL or max(abs(float(streams[k]['duration'])-480) for k in ['audio','video'])>.06:raise RuntimeError('Expected 11,520 frames and 480 seconds')
    print('Verified 11,520 frames, 32 chapters, 480 s, AAC and selectable captions',flush=True)
def encode(folder,review=False):
    target=folder/('ARIC-Storyboard.mp4' if review else 'ARIC-One-Round.mp4')
    if target.exists():
        print('Output exists. Move it before re-encoding.');validate(target);return
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        partial=Path(tmp)/'mux.mp4'
        cmd=[tool('ffmpeg'),'-hide_banner','-loglevel','error','-stats']
        if review:
            for j in range(32):shutil.copyfile(folder/f'{j*360+181:05}.png',Path(tmp)/f'{j+1:05}.png')
        cmd+=['-framerate','1/15' if review else '24','-start_number','1','-i',str(Path(tmp if review else folder)/'%05d.png'),'-i',str(AUDIO),'-i',str(D/'One-Round.srt'),'-f','ffmetadata','-i',str(D/'chapters.txt'),'-map','0:v','-map','1:a','-map','2:s','-map_metadata','3','-map_chapters','3']
        if review:cmd+=['-vf','fps=24']
        cmd+=['-c:v','libx264','-preset','veryfast' if review else 'medium','-crf','22' if review else '16','-pix_fmt','yuv420p','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=eng','-movflags','+faststart',str(partial)]
        subprocess.run(cmd,check=True);validate(partial);partial.replace(target)
    print('Saved',target)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['check','test','render','assemble','full','proof','review'])
    p.add_argument('--device',choices=['OPTIX','CUDA','CPU','METAL'],default='OPTIX')
    p.add_argument('--width',type=int,choices=[640,1280,1920,3840],default=1920)
    p.add_argument('--samples',type=int,default=48)
    p.add_argument('--chapters',type=int,nargs=2,metavar=('FIRST','LAST'),default=(1,32))
    a=p.parse_args()
    lo,hi=a.chapters
    if not 1<=lo<=hi<=32 or not 1<=a.samples<=4096:p.error('Invalid chapter range or sample count')
    if a.mode!='render' and tuple(a.chapters)!=(1,32):p.error('Use render for partial jobs')
    if a.mode in ('proof','review'):a.width,a.samples=640,6
    if a.mode not in ('assemble','review'):
        version=subprocess.check_output([tool('blender'),'--version'],text=True)
        print(version.splitlines()[0])
        if 'Blender 5.2.' not in version:raise SystemExit('Use Blender 5.2 LTS to match the baked project.')
    if a.mode not in ('render','proof'):
        if 'libx264' not in subprocess.check_output([tool('ffmpeg'),'-hide_banner','-encoders'],text=True):raise SystemExit('FFmpeg needs libx264')
        if abs(float(probe(AUDIO)['format']['duration'])-480)>.06:raise SystemExit('Invalid audio duration')
    first=(lo-1)*360+1;last=hi*360
    folder=OUT/key(a.width,a.samples)
    if a.mode in ('review','proof'):folder=folder/'proof'
    if a.mode=='test':folder=folder/('test-'+a.device)
    print('Output',folder,flush=True)
    if a.mode=='check':return
    frames=range(first,last+1)
    if a.mode in ('review','proof'):frames=[i*360+181 for i in range(32)]
    if a.mode=='test':frames=[181,541,1621,2701,3061,4141,7021,9181]
    if a.mode not in ('assemble','review'):
        prepare(folder,frames,a.width)
        if a.mode=='test':
            # Device checks must run even if another GPU or earlier test has populated its cache.
            folder=Path(tempfile.mkdtemp(prefix='trial-',dir=folder))
        left=sum(not (folder/f'{i:05}.png').exists() for i in frames)
        print('Remaining frames',left,'Free GiB',round(shutil.disk_usage(folder).free/2**30,1),flush=True)
        if left:
            cmd=[tool('blender'),'-b',str(MOVIE),'--python-exit-code','1','-P',str(D/'worker.py'),'--',str(folder),a.device,str(a.width),str(a.samples),a.mode,str(first),str(last)]
            subprocess.run(cmd,check=True)
    checked(folder,frames,a.width)
    if a.mode in ('full','assemble','review'):encode(folder,a.mode=='review')
    elif a.mode=='test':
        print('Estimated PNG storage at these settings, GiB',round(sum(p.stat().st_size for p in folder.glob('*.png'))/len(frames)*TOTAL/2**30,2))
    else:print('Verified',len(frames),'PNG frames')
if __name__=='__main__':main()
