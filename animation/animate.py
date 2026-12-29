"""Create the native Blender glider animation using our combined, editable scene."""
from pathlib import Path
import sys,math,csv
from math import sin,cos,pi,radians
import bpy as b
from mathutils import Vector,Quaternion
import numpy as np
w=Path(__file__).resolve().parent
sys.path.insert(0,str(w))
from route import generate,FPS
test='draft' in sys.argv
source=w/'evening.blend'
b.ops.wm.open_mainfile(filepath=str(source))
s=b.context.scene
s.name='一架纸飞机 · 庆职与南湖'
v=Vector
# The same handmade plane as the short preview
from origami import sheet,link,bind
collection=b.data.collections.new('01 · 纸飞机巡游 | 展开编辑')
s.collection.children.link(collection)
bind(collection)
pos,yaw,pitch,bank,heading,look,rows=generate()
count=len(pos)
s.render.fps=FPS;s.render.fps_base=1
s.frame_start=1;s.frame_end=count;s.use_preview_range=False;s.sync_mode='FRAME_DROP'
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.filepath='//静帧/纸飞机_';s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB';s.render.film_transparent=False
s.timeline_markers.clear()
for k,label,kind,a,e,*_ in rows:s.timeline_markers.new('%02d · '%k+label,frame=a)
lighttimes=(1,rows[21][4],rows[31][3],rows[36][4],rows[47][3],count)
for act in list(b.data.actions):
 for layer in act.layers:
  for st in layer.strips:
   for bag in st.channelbags:
    for fc in bag.fcurves:
     pts=[(k.co.x,k.co.y) for k in fc.keyframe_points]
     if len(pts)!=3 or any(abs(k-i-1)>.01 for i,(k,val) in enumerate(pts)):continue
     for i,k in enumerate(fc.keyframe_points):k.co=(lighttimes[[0,2,4][i]],pts[i][1])
     for i,ti in enumerate(lighttimes[1::2]):fc.keyframe_points.insert(ti,pts[i][1],options={'FAST'})
     for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
     fc.update()
s.frame_set(1)
pathdata=b.data.curves.new('航线 · 庆职至南湖','CURVE');pathdata.dimensions='3D';pathdata.use_path=True;pathdata.twist_mode='Z_UP'
sp=pathdata.splines.new('BEZIER')
ids=np.unique(np.r_[np.arange(0,count,9),count-1])
sp.bezier_points.add(len(ids)-1);vel=np.gradient(pos,axis=0)
for j,(k,cp) in enumerate(zip(ids,sp.bezier_points)):
 cp.co=pos[k];cp.handle_left_type='FREE';cp.handle_right_type='FREE'
 cp.handle_left=pos[k]-vel[k]*(k-ids[j-1] if j else 9)/3
 cp.handle_right=pos[k]+vel[k]*(ids[j+1]-k if j+1<len(ids) else 9)/3
pathdata.resolution_u=10;pathdata.path_duration=count
path=link('航线 | Tab 编辑路线',pathdata)
path.hide_render=True
rig=link('飞行控制 | 曲线编辑器调整速度')
rig.empty_display_size=.23
fol=rig.constraints.new('FOLLOW_PATH');fol.name='沿航迹变速飞行';fol.target=path;fol.use_fixed_location=True;fol.use_curve_follow=False
plane=sheet(rig)
camdata=b.data.cameras.new('稳定镜头 | 后上方跟飞');cam=link('跟随相机 | 纸飞机',camdata,rig)
camdata.type='PERSP';camdata.sensor_width=36;camdata.sensor_fit='HORIZONTAL';camdata.lens=27
camdata.clip_start=.031;camdata.clip_end=3250;camdata.passepartout_alpha=1;camdata.show_passepartout=True
s.camera=cam
for j,name,kind,start,end,*_ in rows:
 if j in [6,10,11,12,14,15,16,17,19,20,21,22,23,25,26,27,30,33,34,35,40,42,47,49]:
  for t,lens in [(start-60,27),(start,18.5 if j==35 else 22.5),(end,18.5 if j==35 else 22.5),(end+60,27)]:
   camdata.lens=lens;camdata.keyframe_insert('lens',frame=t)
cam.rotation_mode='QUATERNION';plane.rotation_mode='QUATERNION'
arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pos,axis=0),axis=1))]
ix=np.unique(np.r_[np.arange(0,count,5),count-1])
print('ANIM',count,len(ix),round(arc[-1],1),lighttimes,flush=True)
def keys(ob,path,values,group):
 data=np.array(values)
 if data.ndim==1:data=data[:,None]
 ob.keyframe_insert(path,frame=1,group=group)
 myslot=ob.animation_data.action_slot
 fs=[fc for layer in ob.animation_data.action.layers for strip in layer.strips for bag in strip.channelbags if bag.slot_handle==myslot.handle for fc in bag.fcurves]
 assert len([fc for fc in fs if fc.data_path==path])==data.shape[1]
 for fc in fs:
  if fc.data_path!=path:continue
  fc.keyframe_points.add(len(ix)-1)
  array=np.column_stack((ix+1,data[:,fc.array_index])).astype(np.float32)
  fc.keyframe_points.foreach_set('co',array.flatten())
  for k in fc.keyframe_points:
   k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
  fc.update()
def quat(ls,q):
 if ls and q.dot(ls[-1])<0:q.negate()
 ls.append(q)
pq=[];cq=[];offset=[]
slide=np.zeros(count)
for j,name,kind,start,end,*_ in rows:
 if kind in ['全景','运动区','夜景']:continue
 reach=72
 for f in range(max(0,start-reach),min(count,end+reach)):
  blend=max(0,min(1,(f-start+reach)/reach,(end+reach-f)/reach))
  slide[f]=(.86 if j in [2,8,49] else .67)*blend*blend*(3-2*blend)

for k in ix:
 t=k/FPS
 # Sideslip is slight. Bank follows the signed turn rate. Heading is smoothed independently.
 h=heading[k]+.035*sin(.62*t)
 pitch0=pitch[k]+.02+.016*sin(2.9*t)
 roll=bank[k]+.029*sin(2.42*t)
 quat(pq,Quaternion((0,0,1),-yaw[k]) @ Quaternion((1,0,0),pitch0) @ Quaternion((0,1,0),roll))
 elev=radians(8.65)-look[k]
 follow=2.81+.065*sin(.62*t)
 off=Vector((-sin(h)*cos(elev),-cos(h)*cos(elev),sin(elev)))*follow
 off-=Vector((cos(h),-sin(h),0))*slide[k]
 offset.append(off)
 quat(cq,Quaternion((0,0,1),-h-.038*sin(t*.46)) @ Quaternion((1,0,0),pi/2+look[k]) @ Quaternion((0,0,1),roll*.065))
keys(rig,fol.path_from_id('offset_factor'),arc[ix]/arc[-1],'速度 · 弧长进度')
keys(plane,'rotation_quaternion',pq,'纸飞机 · 机头与转弯')
keys(cam,'location',offset,'稳定跟飞')
keys(cam,'rotation_quaternion',cq,'稳定跟飞')
rig['路线总长（米）']=float(arc[-1]);rig['操作']='选中航线后 Tab 编辑路径。飞行控制的偏移系数控制进度，曲线越陡速度越快。'
s.frame_set(1)
for obj in s.objects:
 if obj.type=='MESH' and obj.name.startswith('远景 | 示意'):
  for face in obj.data.polygons:face.use_smooth=True
# Enable daylight and dusk in solid/material viewport without compiling all Cycles shaders on open.
for m in list(b.data.materials):
 if not m.users or m.name.startswith('纸张') or m.animation_data:continue
 col=np.array(m.diffuse_color[:3]); c=m.name.lower()
 lit=any(wd in c for wd in ['lumen','窗灯','场灯','透光窗','灯片','档口灯','windowlight','夜窗','沿街照明'])
 if '夜窗' in m.name:pal=[np.array([.105,.19,.265]),col*.7,col*1.14]
 elif '天空 | ' in c:pal=[col,col*np.array([1.2,.61,.38]),col*np.array([.045,.095,.235])]
 elif lit:pal=[col,col*.54+np.array([.51,.27,.12]),np.array([1,.63,.27])]
 else:pal=[col,col*np.array([.87,.59,.46]),col*np.array([.125,.185,.29])]
 for i,t in enumerate(lighttimes):
  m.diffuse_color=tuple(np.clip(pal[i//2],0,1))+(1,)
  m.keyframe_insert('diffuse_color',frame=t)
def solid(sh):
 sh.type='SOLID';sh.light='STUDIO';sh.color_type='MATERIAL';sh.studio_light='paint.sl'
 sh.background_type='VIEWPORT';sh.background_color=(.25,.44,.68)
 sh.show_cavity=True;sh.cavity_type='WORLD';sh.cavity_ridge_factor=.66;sh.cavity_valley_factor=1.2
 sh.show_specular_highlight=False;sh.show_shadows=False
for sc in b.data.screens:
 for a in sc.areas:
  space=a.spaces.active
  if a.type=='VIEW_3D':
   space.clip_end=3250;space.clip_start=.03;space.camera=cam;space.region_3d.view_perspective='CAMERA'
   space.region_3d.view_camera_zoom=0;space.region_3d.view_camera_offset=(0,0);space.show_gizmo=False
   space.overlay.show_overlays=False;solid(space.shading)
  if a.type=='DOPESHEET_EDITOR':space.show_markers=True
solid(s.display.shading)
for ob in b.context.selected_objects:ob.select_set(False)
rig.select_set(True);b.context.view_layer.objects.active=rig
s.frame_set(1);b.context.view_layer.update()
for area in b.context.screen.areas:
 if area.type=='DOPESHEET_EDITOR':
  reg=next(x for x in area.regions if x.type=='WINDOW')
  with b.context.temp_override(area=area,region=reg):
   try:b.ops.action.view_all()
   except Exception as e:print('timeline',e)
t=b.data.texts.new('先读我 · 纸飞机')
t.write("""一架纸飞机 · 庆阳职业技术学院和南湖基地
鼠标指向三维视图，空格播放或暂停。键盘数码区 0 切换相机。时间轴上有中文标记，拖动帧指针查看各楼。
实体模式用材质色表现昼夜，渲染视图或 F12 查看真实光照和阴影。
展开 01 · 纸飞机巡游。选择航线，Tab 编辑曲线。选中飞行控制，在曲线编辑器修改偏移系数调节速度。
纸飞机为独立网格。姿态及相机保留独立关键帧。大幅修改路径需对应调整飞行姿态和镜头。
各建筑的名称和位置依照现有示意模型。工程里光照与相机关键帧可直接使用，无需另外运行 Python。
""")
for r in rows:t.write('%02d  %s    %d – %d\n'%(r[0],r[1],r[3],r[4]))
with (w/'飞行站点.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wr=csv.writer(f);wr.writerow(['编号','名称','类型','慢飞开始帧','慢飞结束帧','位置X','位置Y','位置Z','目标X','目标Y','目标Z']);wr.writerows(rows)
s.render.use_persistent_data=False
s.cycles.samples=40
b.ops.wm.save_as_mainfile(filepath=str(w/('draft.blend' if test else '纸飞机校园巡游.blend')),compress=True)
