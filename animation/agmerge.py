from pathlib import Path
import sys,bpy as b
w=Path(__file__).resolve().parent
sys.path.insert(0,str(w))
import sky
folder=w/'integrated';folder.mkdir(exist_ok=True)
for f in ['纸飞机校园巡游.blend','evening.blend']:
 b.ops.wm.open_mainfile(filepath=str(w/f))
 s=b.context.scene
 before=(s.frame_start,s.frame_end,s.camera.name,len(s.timeline_markers))
 info=sky.apply_campus_day_night_enhancements(s)
 for ob in s.objects:
  if ob.name.startswith('远景 | 示意塬坡'):
   ob.scale.z=.62;ob.location.z=-.87
  if ob.name.startswith('AG · 远景大地衔接裙边'):
   ob.hide_viewport=True;ob.hide_render=True
  if ob.name.startswith('AG · 远景塬脊'):
   for p in ob.data.polygons:p.use_smooth=True
 assert (s.frame_start,s.frame_end,s.camera.name,len(s.timeline_markers))==before
 print('SUCCESS',info,flush=True)
 b.ops.wm.save_as_mainfile(filepath=str(folder/f),compress=True)
