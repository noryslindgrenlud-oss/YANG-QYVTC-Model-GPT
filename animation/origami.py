import bpy as b
from mathutils import Vector as v
def bind(c):
 global collection
 collection=c
def link(n,d=None,parent=None):
 o=b.data.objects.new(n,d);collection.objects.link(o);o.parent=parent
 return o
def newmat(n,c,e=0):
 m=b.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 sh=m.node_tree.nodes.get('Principled BSDF')
 sh.inputs['Base Color'].default_value=(*c,1);sh.inputs['Roughness'].default_value=.78
 sh.inputs['Emission Color'].default_value=(*c,1);sh.inputs['Emission Strength'].default_value=e
 return m
def sheet(rig):
 # Local forward +Y. All folds and color bands belong to the actual flying mesh.
 mats=[newmat('纸张 | 暖白棉纸',(.94,.934,.879),.22),newmat('纸张 | 折面',(.74,.81,.85),.17),
       newmat('纸张 | 山脊',(.38,.515,.635),.115),newmat('纸张 | 靛青',(.013,.099,.29),.18),
       newmat('纸张 | 朱砂',(.97,.093,.023),.21),newmat('纸张 | 翼缘',(.05,.36,.53),.15)]
 verts=[];faces=[];ids=[];keys={}
 def vid(q):
  key=tuple(round(k,6) for k in q)
  if key not in keys:keys[key]=len(verts);verts.append(q)
  return keys[key]
 def poly(q,i):
  f=[vid(p) for p in q]
  faces.append(f);ids.append(i)
 tip=v((0,.568,.04));keel=v((0,-.403,-.156))
 for side in [1,-1]:
  # A narrow central folded spine, a flat wing, a tucked crease, a colored tip.
  pts=[keel,v((side*.028,-.403,-.036)),v((side*.032,-.403,.014)),v((side*.047,-.4,.009)),
       v((side*.068,-.4,.015)),v((side*.177,-.405,.026)),v((side*.183,-.406,.027)),
       v((side*.313,-.414,.043)),v((side*.34,-.415,.048)),v((side*.353,-.415,.05)),
       v((side*.377,-.414,.056)),v((side*.418,-.411,.079))]
  for i,style in enumerate([2,1,0,1,0,1,0,1,0,3,4]):
   row=[tip,pts[i],pts[i+1]]
   if side<0:row.reverse()
   poly(row,style)
  a=pts[-1];c=pts[3];mid=tip.lerp(a,.74)+v((0,0,-.006))
  row=[tip,c+v((0,.009,-.013)),mid]
  if side>0:row.reverse()
  poly(row,1)
  a=pts[4];c=pts[7]
  # Two fine trailing-edge inlays; the small asymmetric folded bird marks the port wing.
  def uv(x,y):return tip.lerp(a.lerp(c,x),y)+v((0,0,.0017))
  for k,t,m in [(.958,.969,3),(.975,.981,5)]:
   band=[uv(.03,k),uv(.03,t),uv(.97,t),uv(.97,k)]
   poly(band if side==1 else band[::-1],m)
  if side<0:
   for tri,style in [([(.49,.88),(.04,.777),(.48,.817)],4),([(.49,.88),(.48,.817),(.96,.756)],3),([(.49,.88),(.53,.844),(.9,.838)],5)]:
    poly([uv(x,y) for x,y in tri],style)
 mesh=b.data.meshes.new('折纸 • 主翼与中脊');mesh.from_pydata(verts,[],faces);mesh.update()
 for m in mats:mesh.materials.append(m)
 for p,i in zip(mesh.polygons,ids):p.material_index=i
 ob=link('纸飞机 | 双翼、折脊与翼尖',mesh,rig)
 mod=ob.modifiers.new('薄纸厚度','SOLIDIFY');mod.thickness=.00064;mod.offset=0
 be=ob.modifiers.new('折边高光','BEVEL');be.width=.00019;be.segments=2;be.limit_method='ANGLE'
 return ob
