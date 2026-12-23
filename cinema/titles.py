import json
from pathlib import Path
from textwrap import wrap
D=Path(__file__).resolve().parent
shots=json.loads((D/'plan.json').read_text(encoding='utf8'))['shots']
def stamp(t):
    return '00:%02d:%02d,%03d'%(t//60,t%60,(t*1000)%1000)
sub=[];meta=[';FFMETADATA1','title=ARIC | One Round']
for j,(t,title,kind,words,*_) in enumerate(shots):
    if j==16:words='Follow the amber ring as the robot heads to the lift lobby. It marks the robot’s recorded position on this floor.'
    # Chapter-level caption blocks remain readable during timing pauses.
    sub.append(f'{j+1}\n{stamp(t+.8)} --> {stamp(t+14.3)}\n'+'\n'.join(wrap(words,width=66)))
    meta.extend(['[CHAPTER]','TIMEBASE=1/1000','START='+str(t*1000),'END='+str((t+15)*1000),'title='+title])
(D/'One-Round.srt').write_text('\n\n'.join(sub)+'\n',encoding='utf8')
(D/'chapters.txt').write_text('\n'.join(meta)+'\n',encoding='utf8')
