"""OneTake GPU renderer, adapted from the pilot for the Falkirk Wheel episode. Y up, right handed."""
import os,sys,random,subprocess as sp,collections,json,bisect,time

import numpy as np, moderngl as gl
from math import sin,cos,pi,tan,sqrt,atan2,exp
from functools import lru_cache
from contextlib import contextmanager
from PIL import Image,ImageFont,ImageDraw,ImageFilter
V=lambda *a:np.array(a,'f')
def unit(v):return v/(np.linalg.norm(v)+1.e-9)
def lim(f):return max(0.,min(1.,f))
def smooth(t):
 t=lim(t);return t*t*(3-2*t)
def mix(a,b,t):return np.array(a)*(1-t)+np.array(b)*t
def view(eye,at):
 z=unit(np.array(eye)-at);x=unit(np.cross((0.,1.,0.),z));y=np.cross(z,x)
 q=np.eye(4);q[:3,:3]=[x,y,z];q[:3,3]=-q[:3,:3]@eye
 return q
@lru_cache(1024)
def rot(ay=0,ax=0,az=0):
 a,b,c,d,e,f=cos(ay),sin(ay),cos(ax),sin(ax),cos(az),sin(az)
 return V((a*e+b*d*f,-a*f+b*d*e,b*c),(c*f,c*e,-d),(-b*e+a*d*f,b*f+a*d*e,a*c))
@lru_cache(None)
def color(h):
 if type(h)!=str:return h
 return tuple(i/255 for i in bytes.fromhex(h))
class Batch:
 def __init__(self):
  self.data=collections.defaultdict(list);self.o=V(0,0,0);self.r=rot();self.s=1
 @contextmanager
 def pose(self,x=0,y=0,z=0,yaw=0,ax=0,az=0,scale=1):
  a,b,c=self.o,self.r,self.s
  self.o=a+b@V(x*c,y*c,z*c);self.r=b@rot(yaw,ax,az);self.s*=scale
  try:yield
  finally:self.o,self.r,self.s=a,b,c
 def put(self,k,x,y,z,w,h,d,col,glow=0,yaw=0,ax=0,az=0):
  r,s=self.r,self.s;p=self.o+r@V(x*s,y*s,z*s)
  if yaw or ax or az:r=r@rot(yaw,ax,az)
  self.data[k].append((*p,w*s,h*s,d*s,*r[:,0],*r[:,1],*r[:,2],*color(col),glow))
 def b(self,*a,**kw):self.put('box',*a,**kw)
 def q(self,*a,**kw):self.put('cube',*a,**kw)
 def ball(self,*a,**kw):self.put('ball',*a,**kw)
 def cyl(self,*a,**kw):self.put('cyl',*a,**kw)
 def cone(self,*a,**kw):self.put('cone',*a,**kw)
 def star(self,*a,**kw):self.put('star',*a,**kw)
 def freeze(self):return {k:np.asarray(v,'f') for k,v in self.data.items() if len(v)}
HERE=os.path.dirname(os.path.abspath(__file__))
parts=json.load(open(os.path.join(HERE,'parts.json')))
def panel(b,k,x,y,z,h,yaw=0,ax=0,az=0,w=None,depth=.07):
 b.put('@'+k,x,y,z,w if w else h*parts['@'+k],h,depth,'FFFFFF',0,yaw,ax,az)
def mesh(k):
 rows=[]
 def tri(a,b,c,ns=None):
  if ns is None:ns=[unit(np.cross(b-a,c-a))]*3
  rows.extend([(*q,*n)for q,n in zip([a,b,c],ns)])
 def quad(a,b,c,d):tri(a,b,c);tri(a,c,d)
 if k.startswith('@'):
  def pt(i,j):
   x=i/20-.5;y=j/18-.5
   return x,y,1-4*x*x-1.1*y*y,0,0,1
  for j in range(18):
   for i in range(20):
    a,b,c,d=pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)
    rows+= [a,b,c,a,c,d]
 if k in ['box','cube']:
  # Edge bevels represented by face-offset directions in the vertex shader
  for i in range(3):
   for sign in (-1,1):
    n=np.eye(3)[i]*sign;u=np.roll(n,1);v=np.roll(n,2)
    for a,b in [(1,1),(-1,1),(-1,-1),(1,1),(-1,-1),(1,-1)]:rows.append((*((n+u*a+v*b)*.5),*n))
    if k=='cube':continue
    for j in (-1,1):
     for f,g in [(1,n),(-1,n),(-1,j*u),(1,n),(-1,j*u),(1,j*u)]:rows.append((*((n+j*u+f*v)*.5),*g))
  if k=='box':
   for i in (-1,1):
    for j in (-1,1):
     for l in (-1,1):
      for n in np.diag([i,j,l]):rows.append((i*.5,j*.5,l*.5,*n))
 if k in ['cyl','cone','ball','star']:
  N={'star':10,'ball':24,'cyl':28,'cone':9}[k]
  for i in range(N):
   a=i*pi*2/N;b=(i+1)*pi*2/N
   if k=='star':
    def point(j,t):
     r=.5 if j%2==0 else .221
     return V(sin(t)*r,cos(t)*r,0)
    u=point(i,a);v=point(i+1,b);z=V(0,0,.5)
    tri(z,u+z,v+z);tri(-z,u-z,v-z);quad(u+z,u-z,v-z,v+z)
   if k=='ball':
    def sph(t,h):return V(cos(t)*cos(h),sin(h),sin(t)*cos(h))*.5
    for j in range(-8,8):
     u=j*pi/16;v=u+pi/16
     p=[sph(a,u),sph(a,v),sph(b,v),sph(b,u)]
     for idx in [(0,1,2),(0,2,3)]:
      ps=[p[r] for r in idx];n=unit(sum(ps));tri(*ps,[unit(.001*n+g) for g in ps])
   if k in ['cyl','cone']:
    y=V(0,.5,0);u=V(cos(a),0,sin(a))*.5;v=V(cos(b),0,sin(b))*.5
    tri(-y,u-y,v-y)
    if k=='cone':tri(u-y,y,v-y)
    else:quad(u-y,u+y,v+y,v-y);tri(y,v+y,u+y)
 return np.array(rows,'f')
vs=r'''#version 330
in vec3 in_p,in_n,ori,sz,X,Y,Z;
in vec4 tint;
uniform mat4 vp, sunVP;
uniform int bevel;
out vec3 wp,N,coord,lc;
out vec4 cc;
void main(){
 mat3 R=mat3(X,Y,Z);
 float b=bevel==1?min(.049,.115*min(sz.x,min(sz.y,sz.z))):0.;
 wp=ori+R*(in_p*(sz-2.*b)+b*in_n);
 N=R*in_n;cc=tint;coord=in_p;
 lc=(sunVP*vec4(wp,1.)).xyz*.5+.5;
 gl_Position=vp*vec4(wp,1.);
}'''
fs=r'''#version 330
in vec3 wp,N,coord,lc;
in vec4 cc;
uniform sampler2D atlas;uniform int art;
uniform vec3 eye,key,amb,sun,L0,C0,L1,C1,L2,C2,fog;
uniform float mist,time;
uniform sampler2DShadow shadowTex;
out vec4 px;
vec3 lamp(vec3 pos,vec3 col,vec3 n){
 vec3 l=pos-wp;
 float r2=dot(l,l)+.05;
 return col*(.25+.75*max(0.,dot(normalize(l),n)))/(1.+.40*r2);
}
void main(){
 if(art>0){
  vec2 tc=vec2(coord.x+.5,.5-coord.y);
  vec4 ink=texture(atlas,tc);if(ink.a<.46)discard;
  vec3 c=ink.rgb;
  if(art==3){
   vec3 n3=normalize(N);
   float nd3=max(dot(n3,sun),0.);
   px=vec4(c*(amb*.95+key*nd3*.55+.18),0.);return;
  }
  if(art==1){
   float rim=1.-smoothstep(.48,.86,texture(atlas,tc+vec2(-.009,-.005)).a);
   c*=vec3(1.035,.987,.992)*(.95+.12*(1.-tc.y));
   c+=vec3(1.,.46,.075)*rim*.75;
   c+=vec3(.115,.042,.008)*pow(1.-tc.x,4.);
   px=vec4(c,rim*.9);
  }else{
   c*=vec3(.906,.879,.929);
   px=vec4(c,smoothstep(.62,.93,c.g)*.72);
  }
  return;
 }
 vec3 n=normalize(N),v=eye-wp;
 float dist=length(v);
 v/=dist;
 if(dot(n,v)<-.005)n=-n;
 float nd=max(dot(n,sun),0.);
 float shadow=1.;
 if(max(abs(lc.x-.5),abs(lc.y-.5))<.499 && lc.z<1.){
  vec3 c=lc-vec3(0,0,.00024+.00048*(1.-nd));vec2 e=vec2(.00042,0.);
  shadow=.25*(texture(shadowTex,c+e.xxy)+texture(shadowTex,c-e.xxy)+texture(shadowTex,c+e.xyy)+texture(shadowTex,c-e.xyy));
 }
 vec3 lights=amb*(.83+.17*n.y)+key*nd*(.13+.87*shadow);
 lights+=lamp(L0,C0,n)+lamp(L1,C1,n)+lamp(L2,C2,n);
 vec3 base=cc.rgb;
 if(cc.w<-2.5){
  vec2 q=wp.xz;
  vec3 wn=n;
  if(n.y>.5)wn=normalize(vec3(.07*sin(q.x*2.3+time*1.9)+.05*sin(q.x*4.1-q.y*2.7+time*2.6)+.03*sin(q.y*9.+q.x*3.+time*4.),1.,.07*cos(q.y*1.7+time*1.4)+.05*sin(q.y*4.6+q.x*1.9-time*2.2)+.03*cos(q.x*8.-time*3.7)));
  float fr=.18+.82*pow(1.-max(dot(wn,v),0.),4.);
  vec3 sky=mix(vec3(.55,.66,.86),vec3(1.,.82,.58),.35);
  vec3 refl=mix(sky,fog,.3);
  float sp=pow(max(0.,dot(reflect(-sun,wn),v)),90.)*shadow;
  vec3 deep=base*(amb*.9+key*nd*.4);
  vec3 col=mix(deep,refl,fr)+key*sp*2.2;
  if(cc.w<-3.5)col=mix(col,vec3(1.),.55+.3*sin(wp.y*9.+time*14.));
  col=mix(col,fog,1.-exp(-mist*dist));
  px=vec4(col,sp*.6);return;
 }
 if(cc.w<-.1){
 vec3 a=wp*vec3(18.,290.,31.);
 float st=sin(a.y+2.*sin(a.x*.17)+1.4*sin(a.z*.6))+sin(a.y*.42+.6*sin(a.x*.21));
 if(cc.w<-1.5)st=sin(wp.x*106.)+sin(wp.y*82.);
 base*=1.+st*.026;
 }
 
 vec3 col=base*lights;
 float rim=pow(1.-clamp(dot(n,v),0.,1.),3.);
 col+=smoothstep(.29,.94,rim)*vec3(.23,.098,.046)*max(0.,-n.x)+rim*(.035+max(n.y,0.)*.115)*vec3(.45,.82,1.)+.066*key*pow(max(0.,dot(n,normalize(sun+v))),24.)*shadow;
 col=mix(col,base*(1.+max(0.,cc.w-1.)*.45),clamp(cc.w,0.,1.));
 col=mix(col,fog,1.-exp(-mist*dist));
 px=vec4(col,max(0.,cc.w-.83));
}'''
quadvs='''#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}'''
skyfs='''#version 330
in vec2 uv;
out vec4 px;
uniform mat4 inv;
uniform vec3 eye,fog,sundir;
uniform float day,t;
float h(vec2 v){vec3 p=fract(v.xyx*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float noise(vec2 v){vec2 f=fract(v),b=floor(v);f=f*f*(3.-2.*f);return mix(mix(h(b),h(b+vec2(1,0)),f.x),mix(h(b+vec2(0,1)),h(b+1.),f.x),f.y);}
void main(){
 vec4 w=inv*vec4(uv*2.-1.,1.,1.);vec3 d=normalize(w.xyz/w.w-eye);
 float e=clamp(d.y,0.,1.);
 vec3 c=mix(fog,mix(vec3(.031,.061,.258),vec3(.25,.45,.82),day),1.-exp(-e*3.2));
 vec2 s=vec2(atan(d.x,-d.z),asin(d.y));
 vec2 g=s*58.;float k=h(floor(g));
 float st=smoothstep(.065,.0,length(fract(g)-.17-.64*vec2(k,h(floor(g)+34.))))*step(.855,k)*(.7+.28*sin(k*422.+t*2.));
 c+=st*(1.-day)*smoothstep(0.,.23,e);
 float f=noise(s*5.+t*.006)*.56+noise(s*13.+t*.01)*.28+noise(s*33.)*.16;
 c+=smoothstep(.43,.84,f)*mix(vec3(.11,.09,.20),vec3(.45,.30,.17),day)*smoothstep(.01,.21,e)*(1.-smoothstep(.76,.998,e));
 float r=length(d-sundir);
 c+=vec3(1.,.86,.62)*(1.-smoothstep(.040,.046,r))*1.2+vec3(1.,.62,.3)*(.30*exp(-5.*r)+.35*exp(-22.*r));
 px=vec4(c,0.);
}'''
postfs=r'''#version 330
in vec2 uv;
uniform sampler2D pic,caption,Zbuf;
uniform vec2 csize;
uniform float fade,flash;
uniform vec4 shift;
uniform mat4 shutter;
uniform float motion;
out vec4 px;
void main(){
 vec2 u=vec2(uv.x,1.-uv.y),p=1./vec2(textureSize(pic,0));
 vec2 dir=shift.xy; vec2 axis=u-.5;
 u=.5+(u-.5)*(1.-.185*shift.z)+dir;
 u=1.-abs(1.-abs(u));
 vec3 c=textureLod(pic,u,0).rgb;
 vec3 n=textureLod(pic,u+vec2(0,p.y),0).rgb,s=textureLod(pic,u-vec2(0,p.y),0).rgb;
 vec3 w=textureLod(pic,u-vec2(p.x,0),0).rgb,e=textureLod(pic,u+vec2(p.x,0),0).rgb;
 vec3 l=vec3(.27,.59,.14);
 vec2 gd=vec2(dot(n-s,l),dot(w-e,l));
 if(length(gd)>.10){
  vec2 q=normalize(gd)*p*.55;
  c=mix(c,.5*(textureLod(pic,u+q,0).rgb+textureLod(pic,u-q,0).rgb),.62);
 }
 float fd=textureLod(Zbuf,u,0).r;
 if(fd<.99985){
  float z=.05/(1.000225-fd),occ=0.;
  vec2 ray=vec2(.75,.66);
  for(int i=0;i<12;i++){
   vec2 offset=ray*vec2(1.778,1.)*(float(i)+2.)*.0045;
   float l=textureLod(Zbuf,u+offset,0).r;
   float r=textureLod(Zbuf,u-offset,0).r;
   float dl=(fd-l)/(1.000225-l),dr=(fd-r)/(1.000225-r);
   float ww=float(i+2)*.0045;
   float o=(dl/max(ww,abs(dl)))*(1.-smoothstep(.014,.115,abs(dl)))+(dr/max(ww,abs(dr)))*(1.-smoothstep(.014,.115,abs(dr)));
   occ+=max(0.,o);
   ray=mat2(-.739,.674,-.674,-.739)*ray;
  }
  c*=1.-min(.37,.058*occ);
 float edge=0.;
 for(int i=0;i<8;i++){
 vec2 r=vec2(cos(float(i)*.7854),sin(float(i)*.7854));
 float z2=textureLod(Zbuf,u+r*vec2(.00195,.00110),0.).r;
 edge=max(edge,smoothstep(.028,.095,abs(z2-fd)/max(.00001,1.000225-fd)));
 }
 c=mix(c,vec3(.048,.026,.064),edge*.72*(1.-smoothstep(3.8,12.,z)));
 
 }
 vec4 a=textureLod(pic,u,3.5),b=textureLod(pic,u,5.5);
 c+=a.rgb*a.a*.62+b.a*b.rgb*.95;
 c+=max(a.rgb-.82,0.)*.23;
 if(shift.z>.001){
 vec3 acc=vec3(0);
 for(int k=-6;k<=6;k++){
 vec2 uv2=u+float(k)/6.*(dir*.89+axis*shift.w);
 acc+=textureLod(pic,1.-abs(1.-abs(uv2)),1.05).rgb;
 }
 c=mix(c,acc/13.,shift.z*.95);
 }
 if(motion>.001){
 vec4 q=shutter*vec4(u*2.-1.,fd*2.-1.,1.);
 vec2 speed=(u-(q.xy/max(.1,q.w)*.5+.5));
 speed=speed*min(1.,.21/max(.00001,length(speed)))*.255;
 float amount=motion*smoothstep(.001,.009,length(speed));
 vec3 a2=vec3(0);
 for(int i=-6;i<=6;i++)a2+=textureLod(pic,clamp(u+speed*float(i)/6.,.001,.999),.48).rgb;
 c=mix(c,a2/13.,amount*.86);
 }
 c*=1.04-.36*dot(uv-.5,uv-.5);
 c=mix(vec3(dot(l,c)),c,1.075);
 c+=.015*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5); c=clamp(c*fade+flash*vec3(.72,.89,1.),0.,1.);
 if(csize.y>.001){
 vec2 tc=(uv-vec2(.5,.702))/csize+.5;
 if(max(abs(tc.x-.5),abs(tc.y-.5))<.499){
 vec4 word=textureLod(caption,tc,log2(float(textureSize(caption,0).x)*p.x/csize.x));c=mix(c,word.rgb,word.a);}
 }
 px=vec4(c,1.);
}'''
def writeM(p,k,m):p[k].write(np.ascontiguousarray(m.T,'f').tobytes())
class Engine:
 def __init__(self,width):
  self.W=width;self.H=width*16//9
  self.ctx=c=gl.create_standalone_context(require=330)
  self.p=c.program(vertex_shader=vs,fragment_shader=fs)
  self.sh=c.program(vertex_shader=vs,fragment_shader='#version 330\nvoid main(){}')
  self.sky=c.program(vertex_shader=quadvs,fragment_shader=skyfs)
  self.post=c.program(vertex_shader=quadvs,fragment_shader=postfs)
  self.skyva=c.vertex_array(self.sky,[]);self.postva=c.vertex_array(self.post,[])
  self.vs={};self.vbs={}
  self.art={};self.p['atlas'].value=4
  for k in ['cube','box','ball','star','cyl','cone']+list(parts):
   if k in parts:
    im=Image.open(os.path.join(HERE,'parts',k[1:]+'.png')).convert('RGBA')
    z=self.art[k]=c.texture(im.size,4,im.tobytes());z.build_mipmaps();z.repeat_x=z.repeat_y=False
   v=c.buffer(mesh(k));ib=self.vbs[k]=c.buffer(reserve=76*(60000 if k in ('box','cube','ball','cyl','cone') else 2000),dynamic=True)
   self.vs[k]=[c.vertex_array(p,[(v,'3f 3f','in_p','in_n'),(ib,'3f 3f 3f 3f 3f 4f /i','ori','sz','X','Y','Z','tint')],skip_errors=True)for p in [self.p,self.sh]]
  size=(self.W,self.H);self.pic=c.texture(size,4,dtype='f1');self.depth=c.depth_texture(size);self.depth.compare_func="";self.depth.repeat_x=self.depth.repeat_y=False
  self.scene=c.framebuffer([self.pic],self.depth);self.result=c.simple_framebuffer(size,components=4)
  self.shadow=c.depth_texture((2048,2048));self.shadow.repeat_x=self.shadow.repeat_y=False;self.sf=c.framebuffer(depth_attachment=self.shadow)
  self.p['shadowTex'].value=1;self.post['Zbuf'].value=3;self.post['pic'].value=0;self.post['caption'].value=2
  self.word=None;self.ctex=None
 def title(self,w):
  if not w:return
  if self.word==w:return
  self.word=w
  f=ImageFont.truetype(os.path.join(HERE,'Poppins-ExtraBold.ttf'),91)
  x,y,r,b=f.getbbox(w);im=Image.new('RGBA',(r-x+80,b-y+80))
  d=ImageDraw.Draw(im)
  d.text((40-x,47-y),w,font=f,fill='black',stroke_width=14,stroke_fill='black')
  im=im.filter(ImageFilter.GaussianBlur(6));d=ImageDraw.Draw(im)
  d.text((40-x,38-y),w,font=f,fill='#FFFFFF',stroke_width=10,stroke_fill='#080808')
  if self.ctex:self.ctex.release()
  self.ctex=self.ctx.texture(im.size,4,im.tobytes());self.ctex.build_mipmaps();self.ctex.use(2)
 def render(self,fixed,dy,cam,style,t,word,scale,fade=1,flash=0):
  c=self.ctx;p=self.p
  counts={}
  for k in set(fixed)|set(dy):
   offset=0
   if k in fixed:
    a=fixed[k];self.vbs[k].write(a);offset=a.nbytes
   if k in dy:
    a=dy[k];self.vbs[k].write(a,offset=offset);offset+=a.nbytes
   counts[k]=offset//76
  eye,at,fov=cam;eye=np.array(eye);at=np.array(at)
  f=1/tan(fov*pi/360)
  vp=V((f*16/9,0,0,0),(0,f,0,0),(0,0,-1.00045,-.10002),(0,0,-1,0))@np.block([[rot(0,0,-style["bank"]),np.zeros((3,1))],[np.zeros((1,3)),np.ones((1,1))]])@view(eye,at)
  sun=unit(np.array(style['sun']))
  rad=style['rad'];center=np.array(style.get('center',at))
  sm=np.diag([1/rad,1/rad,-1/100,1.]);sm[2,3]=-1
  sv=sm@view(center+sun*100,center)
  self.sf.use();self.sf.clear(depth=1)
  c.enable(gl.DEPTH_TEST);writeM(self.sh,'vp',sv)
  c.polygon_offset=(1.,1.)
  for k,n in counts.items():
   if k in parts:continue
   self.sh['bevel'].value=int(k=='box');self.vs[k][1].render(instances=n)
  c.polygon_offset=(0,0);self.shadow.use(1)
  self.scene.use();self.scene.clear(depth=1)
  c.disable(gl.DEPTH_TEST)
  writeM(self.sky,'inv',np.linalg.inv(vp));self.sky['eye'].value=tuple(eye)
  self.sky['t'].value=t;self.sky['sundir'].value=tuple(unit(np.array(style['sun'])));self.sky['day'].value=style['day'];self.sky['fog'].value=style['fog'];self.skyva.render(vertices=3)
  writeM(p,'vp',vp);writeM(p,'sunVP',sv);p['eye'].value=tuple(eye);p['time'].value=float(t);p['sun'].value=tuple(sun)
  for k in ['amb','key','mist','fog','L0','L1','L2','C0','C1','C2']:p[k].value=style.get(k,(0.,0.,0.))
  c.enable(gl.DEPTH_TEST)
  for k,n in counts.items():
   p['art'].value=3 if k in parts else 0
   if k in parts:self.art[k].use(4)
   p['bevel'].value=int(k=='box');self.vs[k][0].render(instances=n)
  self.result.use();c.disable(gl.DEPTH_TEST);self.pic.build_mipmaps(max_level=6);self.pic.use(0);self.depth.use(3)
  self.title(word)
  if not word:size=(0.,0.)
  else:
   w,h=self.ctex.size;sc=min(1.,960/w)*scale;size=(w/1080*sc,h/1920*sc)
  self.post['csize'].value=size;self.post['fade'].value=fade;self.post['flash'].value=flash
  self.post['shift'].value=(0.,0.,0.,0.)
  writeM(self.post,'shutter',getattr(self,'prevVP',vp)@np.linalg.inv(vp))
  self.prevVP=vp
  self.post['motion'].value=style.get('motion',0.)
  self.postva.render(vertices=3)
  return self.result.read(components=4)

