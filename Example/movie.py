from depot import *
from pathlib import Path
s=json.load(open("edit.json"));words=json.load(open("finalwords.json"))
cuts=[r[0] for r in s]+[s[-1][1]]
N=round(cuts[-1]*60)
def facecam(aim,d,a=0,h=0,f=43):
 return (np.array(aim)+V(d*sin(a),h,d*cos(a)),np.array(aim),f)
import wave
with wave.open('voice.wav','rb') as f:
 voice=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('f')/32768.
 rate=f.getframerate()
def fore(v):
 return (v[:,2]<.75)&(v[:,2]>-4.5)&(v[:,1]>.01)
trainshots=(5,9,10,12,13,14)
def environment(fixed,i):
 if i not in trainshots:return fixed
 return {k:np.ascontiguousarray(v[~fore(v)]) for k,v in fixed.items() if (~fore(v)).any()}
def style(cam,i,t):
 eye,at,fov=cam
 p=at+unit(eye-at)*1.908+V(-1,.623,0)
 lights=dict(day=.17,fog=(.412,.33,.649),mist=.024,sun=(-.625,.776,.48),amb=(.55,.57,.808),key=(.743,.543,.361),rad=5.34 if i!=5 else 12.,L0=tuple(p),C0=(.549,.265,.118),L1=(-1.68,2.45,-1.518),C1=(1.163,.45,.108),L2=(1.74,2.29,-1.32),C2=(1.15,.527,.16))
 if i in [5,9,10,12,13,14]:
  lights.update(L1=tuple(at+V(.0,1.,.05)),C1=(.82,.382,.083),L2=tuple(at+V(1.91,1.28,-1.1)),C2=(.195,.263,.487))
 return lights
def subtitle(t):
 for i,g in enumerate(words):
  for j,(w,a,z) in enumerate(g):
   if a-.037<=t<min(z+.124,g[j+1][1]-.037 if j+1<len(g) else cuts[i+1]):
    return s[i][3].split()[j].strip('“”'),.89+.151*exp(-((t-a-.048)/.064)**2)
 return '',0.
