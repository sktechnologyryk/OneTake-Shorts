from engine import *
from math import acos
dark='1B111D';black='201628';brown='602D1C';gold='F6AB35';ivory='FFF0C8';blue='233665';red='C12D26';green='457050';steel='83899E'
def rod(b,a,z,r,col,gl=0):
 x,y,w=np.array(z)-a
 b.cyl(*((np.array(a)+z)*.5),r,max(.001,sqrt(x*x+y*y+w*w)+.003),r,col,gl,yaw=atan2(x,w),ax=atan2(sqrt(x*x+w*w),y))
def ring(b,x,y,z,r,th,c):
 for j in range(14):
  t=(j+.5)*pi/7
  b.cyl(x+r*cos(t),y+r*sin(t),z,th,r*.48,th,c,az=t)
def letter(b,x,y,z,angle=0,scale=1,front=True,cover=0,held=False):
 with b.pose(x,y,z,az=angle,scale=scale):
  b.b(0,0,0,.57,.346,.026,'FFE6AB',.35)
  if front:
   for j in [0,1]:b.b(-.058,-.02-.046*j,.016,.215-.05*j,.014,.005,'78594C')
   panel(b,'stamp',.19,.086,.017,.146,depth=.002)
   b.ball(.19+.066*cover,.084+cover*.202,.055,.176,.19,.099,dark,az=.46)
   if not held:rod(b,(.227+.06*cover,.115+.195*cover,.049),(1.36,.46+cover*.1,.034),.094,dark)
  else:
   for k in [-1,1]:rod(b,(k*.278,.158,.018),(0,-.03,.018),.009,'9E6035')
   b.ball(0,-.03,.018,.074,.074,.023,red)
def snips(b,x,y,z,a,op):
 with b.pose(x,y,z,az=a):
  for k in [-1,1]:
   with b.pose(0,.198,0,az=k*(op*.31+.05)):
    ring(b,.051*k,-.173,0,.058,.025,'E6AE50')
    rod(b,(.05*k,-.12,0),(0,0,0),.031,steel)
    b.cone(0,.143,0,.056,.30,.026,'EAEDF7',.3)
  b.ball(0,.2,.02,.06,.06,.03,gold)
def curl(b,x,y,z,k,a=0):
 with b.pose(x,y,z,az=a*k):
  b.ball(.135*k,-.024,.0,.305,.115,.122,'622818',az=-.22*k)
  p=[(.21,-.044),(.264,-.052),(.315,-.044),(.36,-.021),(.381,.016),(.371,.053),(.342,.068),(.316,.058),(.31,.038)]
  for i,((u,v),(h,j)) in enumerate(zip(p,p[1:])):
   r=.078-i*.009
   rod(b,(k*u,v,0),(k*h,j,0),r,'622818')
   b.ball(k*u,v,0,r,r,r,'622818')
  b.ball(.112*k,.002,.05,.154,.013,.012,'AF6041',az=-k*.25)
def actor(b,n,t,x,y,z,yaw,act,emo='grin',gaze=(0,0),u=0,lip=0,turn=0,tilt=0,lean=0,scale=1):
 E=n==0;F=n==1
 bob=.018*sin(6*t+n)+.027*lip
 def bump(c,d=.09):return exp(-((u-c)/d)**2)
 def step(c,d=.105):return smooth((u-c)/d)
 nod=.074*sin(11*t)*lip+.049*sin(5*t+n)
 cheer=act=='yay'
 jump=(abs(sin(7*u))* .343 if cheer else .0)
 if act in ('wait','kick'):bob+=.012*sin(43*t)
 bend=.063*sin(6*u+n)+.094*bump(.25)-.077*bump(.6)+lean
 if act=='bag':bend+=.12*sin(4*u)
 if act=='afraid':bend=.15+.064*sin(17*t)
 if act=='hide':bend=-.094*step(.22)
 if act=='kick':bend=.22*bump(.52,.23)
 if act=='curl':bend+=.15*bump(.27)-.11*bump(.52)
 with b.pose(x,y+jump,z,yaw=yaw*.54,scale=scale):
  for k in [-1,1]:
   kick=step(.29,.235)*(1-step(.62,.28)) if act=='kick' and k==1 else 0
   foot=(k*(.162+.097*jump+.105*(n==2))+kick*.165,.07+kick*.88,.065+kick*.78)
   knee=(k*(.145+.10*jump)+.046*bend,.331+bob+kick*.288,.047+kick*.503)
   rod(b,(.113*k,.672+bob,0),knee,.056,black);rod(b,knee,foot,.057,black)
   b.ball(*knee,.061,.061,.061,black)
   b.ball(foot[0]+k*.04,foot[1],foot[2],.226,.132,.282,'281821',ax=-kick*.975,yaw=.41*k)
   b.b(foot[0]+k*.04,foot[1]-.046,foot[2],.22,.046,.266,dark,ax=-kick*.975,yaw=.41*k)
  with b.pose(0,.60+bob,0,az=bend):
   panel(b,['uniform','vest','olive'][n],-.054 if E else 0,.293 if E else .284 if F else .32,.086,.902 if E else .987 if F else .823,depth=.123)
   if act=='hide':
    drop=step(.38,.35)
    letter(b,0,.411-.231*drop,.35-.189*drop,-.06,.54*(1-.99*step(.59,.101)),False)
   elif act=='show':
    drop=step(.12,.375)
    letter(b,.408*drop,.184+.544*drop,.216+.306*drop,.06,.58+.437*drop,True,0,True)
   for k in [-1,1]:
    hand=(k*.329,.351+.028*sin(5*t),.221);el=(k*.531,.535,.05)
    if act=='curl' and k==1:
     reach=step(.025,.165)-step(.58,.27)
     hand=(.604-.244*reach+.031*sin(9*t),.448+.462*reach+.047*sin(10*t),.404);el=(.628,.412+.154*reach,.238)
     rod(b,hand,(hand[0]-.12,hand[1]+.078,hand[2]-.07),.058,dark)
    if act=='point' and k==1:
     f=step(.11,.21)-.55*step(.695,.19)
     hand=(.40+.31*f,.281+.624*f+.054*sin(8*t),.273);el=(.46+.107*f,.361+.32*f,.162)
     rod(b,hand,(hand[0]+.137,hand[1]+.088,.285),.058,dark)
    if act=='think' and k==-1:hand=(-.12,.708+.095*sin(5*t),.38);el=(-.447,.256,.31)
    if act in ('snip','tease') and k==-1:
     h=step(.21,.15);hand=(-.546-.067*sin(t*5),.48+.392*h+.052*sin(5*t),.37);el=(-.507,.326,.266)
     snips(b,*hand,-.11+.27*sin(6*t),.52+.48*cos(14*t))
    if act=='hide' and k==1:hand=(.057,.474-.241*drop,.409-.119*drop);el=(.488,.31,.22)
    if act=='show' and k==1:hand=(.103+.502*drop,.238+.576*drop,.297+.286*drop);el=(.548+.194*drop,.284+.115*drop,.246)
    if act=='bag':
     hand=(k*(.35-.23*step(.15,.22)+.046*sin(11*t)),.335+.029*sin(t*11),.755);el=(k*.501,.26,.388)
    if act=='afraid':hand=(.307*k,.544+.271*step(.06)+.056*sin(21*t),.407);el=(.507*k,.33,.165)
    if cheer:hand=(.539*k,.432+.554*step(.12)+.23*sin(12*t),.283);el=(.523*k,.631+.077*sin(12*t),.186)
    if act in ('wait','kick'):
     hand=(.584*k,.526+.142*sin(6*u),.359);el=(k*.491,.266,.204)
     if act=='wait' and k==1:hand=(.589,.684-.28*step(.455,.26),.405+.251*step(.455,.26))
    if act=='lost':
     hand=(k*(.21+.146*step(.01,.45)),.16+.325*step(.01,.314),.48)
     curl(b,.164*k,hand[1]+.091,.493,k,-.084+.24*sin(7*t))
    if n==2 and k==-1:
     el=(-.249,.339,.259);hand=(.111,.499+.015*sin(t*11),.258)
    shoulder=(.176*k,.625,.061)
    rod(b,shoulder,el,.057,dark);b.ball(*el,.062,.062,.062,dark)
    if not E:
     rod(b,shoulder,mix(shoulder,el,.676),.155,ivory)
     rod(b,shoulder,mix(shoulder,el,.676),.163,'F4D5A2')
     rod(b,mix(shoulder,el,.49),mix(shoulder,el,.667),.196,ivory)
    rod(b,el,hand,.055,dark);b.ball(*hand,.138,.139,.121,'2A1916')
   head=['Eddie','Finn','Lou'][n]
   if E:
    if act=='lost':head='lost'
    elif emo=='nervous':head='E1'
    elif emo in ['laugh','joy']:head='E2' if u<.69 or cheer else 'Eddie'
    elif act=='point':head='E0' if u>.23 else 'Eddie'
    elif act=='bag':head='E1' if u<.67 else 'Eddie'
    elif act=='curl' and .366<u<.77:head='E0'
   if F:
    if act=='snip':head='F0' if u<.69 else 'F1'
    if act=='hide':head='F2' if u<.28 else 'F1'
    if act=='think':head='F1' if emo!='joy' else 'Finn'
    if act in ('show','tease'):head='F2' if u>.43 else 'F1'
   if n==2:head='L1' if emo=='nervous' and u>.23 else 'L0' if act!='kick' or u>.255 else 'Lou'
   h=.916 if head in ['Eddie','Finn','lost'] else .829
   with b.pose(0,.69,.113,az=nod+.082*sin(8*u+n)-.105*bump(.39)+turn*.43,yaw=turn*.53,ax=tilt*.47):
    panel(b,head,0,h*.456+.011*lip,.05,h,depth=.157)

