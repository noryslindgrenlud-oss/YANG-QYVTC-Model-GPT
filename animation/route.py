"""Fronts are keyed to the displayed V6 model, not geographic coordinates."""
import numpy as np, math, csv,json
from pathlib import Path
stations=[]
def add(name,eye,target,kind='楼栋',seconds=4):
 stations.append((name,eye,target,kind,seconds))
add('庆职与南湖 · 全景',(-160,-330,243),(83,61,5),'全景',5)
add('庆职双拱校门',(-9,-173,10),(0,-137,5),'校门')
add('校门门卫室东',(21,-152,6),(23,-136,2.5))
add('校门门卫室西',(-21,-152,6),(-23,-136,2.5))
add('前院左横厅',(-74,-128,7),(-75,-116,4))
add('前院左楼',(-46,-78,12),(-64,-74,6))
add('前院左内厅',(-74,-19,15),(-69,-36,5))
add('臻善楼',(-14,-63,14),(0,-12,11))
add('湖边木亭',(15,-90,7),(29,-90,3),'配景')
add('知行楼临湖翼',(41,-76,14),(59,-73,6))
add('前院外厅',(84,-88,8),(84,-104,5))
add('前院右后翼',(82,-73,14),(93,-74,4.8))
add('前院右连廊',(82,-62,10),(84,-43,6))
add('东院前翼',(79,9,10),(80,-6,5.5))
add('东院长翼',(71,19,10),(93,19,7))
add('东院后翼',(81,25,10),(80,44,7))
add('臻善楼 · 北门',(-.3,18.65,4.3),(0,11.6,1.65),'补充立面')
add('林带侧阅读厅',(2,50,8),(0,33,3))
add('西侧长楼',(-66,14,11),(-85,14,7))
add('生活区左侧低楼',(-82,58,13),(-77,69,4.2))
add('生活区左前楼',(-77,125,13),(-79,106,7))
add('生活区左外翼',(-71,122,14),(-93,124,7))
add('生活区左后楼',(-79,120,14),(-80,141,7))
add('蓝色球场',(-28,75,27),(0,116,0),'运动区')
add('林带侧横楼',(78,121,14),(78,103,7))
add('球场侧长楼',(84,132,14),(65,132,7))
add('外侧长楼',(73,128,14),(93,132,7))
add('第二餐厅 · 小吃街',(0,141,8),(0,160,3))
add('第二餐厅 · 档口长廊',(18,151,3.2),(15,160,2.2),'补充立面')
add('食堂侧超市',(87,173.2,5.3),(96,175,3))
add('食堂圆厅',(56,168,10),(73,179,6))
add('第一餐厅',(52,207,10),(74,207,6))
add('运动场附房',(70,224,7),(65,221,2.8))
add('在建裙房',(54,239,13),(78,242,9))
add('在建高层',(32,265,27),(78,262,22))
add('田径场看台',(-27,250,15),(-28,295,8))
add('跑道与球场',(-91,229,11),(-9,236,1),'运动区',5)
add('南湖湖岸',(120,143,31),(181,90,5),'配景')
add('湖西副楼',(142,68,13),(161,73,7))
add('湖西连廊',(181,63,10),(182,79,5))
add('湖畔实训楼',(204,119,16),(209,97,8))
add('西实训楼前厅',(205,43,12),(207,61,6))
add('外侧配套楼',(193,-99,13),(192,-72,8))
add('天窗辅楼',(288,-2,8),(292,15,3))
add('公共实训西翼',(232,33,11),(234,56,7))
add('公共实训主楼',(251,49,13),(249,79,8))
add('公共实训东翼',(275,47,12),(284,67,8))
add('室外高处作业实训院',(274,44,8.7),(277,61,4),'实训院')
add('入口塔楼及主门',(261,33,8.4),(263,58,5))
add('晚自习 · 教学楼',(-24,-42,15),(-20,-11,12),'夜景',5)
add('夜间运动场',(-95,185,28),(-12,248,1),'夜景',5)
add('两区夜色',(155,407,235),(74,50,4),'全景',6)
FPS=30
def smooth(z):
 u=np.clip(z,0,1);return u*u*u*(10+u*(-15+6*u))
def gauss(x,t):
 m=int(3*t*FPS);v=np.arange(-m,m+1)/(t*FPS);k=np.exp(-.5*v*v);k/=k.sum()
 return np.convolve(np.pad(x,m,mode='edge'),k,mode='valid')
def unit(x):return x/np.linalg.norm(x)
def generate():
 # slow glides at the facades and arc-shaped ascent/descent between locations
 camera=[];frames=[];rows=[]
 previous=None;clock=0
 for i,(name,pt,tar,kind,hold) in enumerate(stations):
  P=np.array(pt,float);T=np.array(tar,float)
  f=unit((T-P)[:2]);delta=np.linalg.norm(T-P)
  h=math.atan2(T[2]-P[2],np.linalg.norm((T-P)[:2]))
  speed=np.clip(delta*.047,.48,2.9)
  vec=np.r_[f,0]*speed
  start=P-vec*(hold*.5);end=P+vec*(hold*.5)
  if previous is not None:
   D=start-previous;L=np.linalg.norm(D[:2]);A=unit(D[:2]);N=np.array([A[1],-A[0]])
   # Choose an arc that leaves the current facade and approaches the next one cleanly.
   dur=round(2*(7.2+.047*L+max(0,abs(D[2])-16)*.018))/2
   n=int(dur*FPS)
   t=np.arange(n)/n
   u=smooth(t)
   base=previous[None,:]+D[None,:]*u[:,None]
   q=np.linalg.norm(velocity)
   a1=velocity[:2];a2=vec[:2]
   # Out and in splines, limiting advance into an obstacle while accelerating up.
   k1=dur*t*np.exp(-((t*dur/2.4)**2))
   k2=dur*(1-t)*np.exp(-(((1-t)*dur/2.4)**2))
   base[:,:2]+=k1[:,None]*a1[None,:]-k2[:,None]*a2[None,:]
   best=None
   for sign in [-1,1]:
    for bend in [2.8,5.8,9,14,20]:
     side=sign*bend*(np.sin(math.pi*t)**3)
     xx=base[:,:2]+side[:,None]*N[None,:]
     hd=np.unwrap(np.arctan2(*np.gradient(xx,axis=0).T))
     amp=np.abs(np.diff(hd))*FPS
     score=amp.max()+np.mean(amp)*.72+bend*.04
     if best is None or score<best[0]:best=(score,xx)
   base[:,:2]=best[1]
   # Fly over the roofs even for the closely spaced courtyards.
   ceiling=40 if L>35 else 29
   if i in (34,35,36):ceiling=62
   if L>115:ceiling=60
   if L>200:ceiling=85
   if i in (11,17,18,19):ceiling=48
   if i in (0,1,len(stations)-1):ceiling=62
   lift=max(7,ceiling-min(previous[2],P[2]))
   arch=np.sin(math.pi*t)**2
   base[:,2]+=lift*arch
   viewdim=smooth(np.minimum(t,1-t)*dur/2.45)
   level=priorH*(1-u)+h*u
   # Look ahead during cruise while keeping the glider within the lower third.
   sl=np.gradient(base[:,2])*FPS
   level=level*(1-viewdim)+viewdim*np.clip(-.25+sl*.014,-.57,-.075)
   frames.append(base);camera.append(level);clock+=n
  n=int(hold*FPS)
  frames.append(start+vec[None,:]*(np.arange(n)[:,None]/FPS));camera.append(np.full(n,h))
  rows.append([i+1,name,kind,clock+1,clock+n,*pt,*tar]);clock+=n
  previous=end;velocity=vec;priorH=h
 arr=np.concatenate(frames);look=np.concatenate(camera)
 pos=np.stack([gauss(row,.20) for row in arr.T],axis=1)
 vel=np.gradient(pos,axis=0)*FPS
 yaw=np.unwrap(np.arctan2(vel[:,0],vel[:,1]));yaw=gauss(yaw,.57)
 # Use moderate pitch with a small paper-like float and coordinated bank.
 pitch=gauss(np.arctan2(vel[:,2],np.maximum(np.linalg.norm(vel[:,:2],axis=1),6.8)),.42)
 pitch=np.clip(.49*pitch,-.39,.49)
 yawrate=np.gradient(yaw)*FPS
 bank=.49*np.tanh(gauss(yawrate,.24)*1.24)
 heading=gauss(yaw,.62)-.16*yawrate
 return pos,yaw,pitch,bank,heading,gauss(look,.38),rows
if __name__=='__main__':
 *nums,rows=generate()
 print('FRAMES',len(nums[0]),len(rows),'seconds',round(len(nums[0])/FPS),'buildings',sum(r[2]=='楼栋' for r in rows))
 print('max turn angular speed',np.max(np.abs(np.diff(nums[4])))*FPS)
 print([(r[0],r[1],r[3]) for r in rows[::7]])
