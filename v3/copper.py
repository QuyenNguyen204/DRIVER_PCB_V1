"""Widen where room permits, then create solid, hole-free copper extensions."""
from check import *
import shapely as sh
from shapely import Polygon
import json
rows=open('v3/thin.txt').readlines()
open('v3/routes.txt','w').writelines(rows)
tr=list(routes(3))
geom=[];ns=[];ly=[];gap=[];typ=[]
def add(g,n,l,c,k):
 geom.append(g);ns.append(n);ly.append(l);gap.append(c);typ.append(k)
for n,r,x,y,w,h,l in pads:add(box(x-w/2,y-h/2,x+w/2,y+h/2),n,l,spec(n)[2],'P')
for x,y in holes:add(Point(x,y).buffer(3.25),'keep',3,1,'K')
for x,y,w,h in [(46.5,24.5,2.45,.92),(110.5,24.5,2.45,.92),(139,61,5,1.75)]:add(box(x-w,y-h,x+w,y+h),'keep',3,.22,'K')
base=len(geom);core=[]
for t,n,l,w,x,y,a,b in tr:
 g=Point(x,y) if t=='V' else LineString([(x,y),(a,b)])
 core.append(g);add(g.buffer(w/2),n,l,spec(n)[2],t)
tree=STRtree(geom)
for i in sorted(range(len(tr)),key=lambda i:spec(tr[i][1])[0]):
 t,n,l,w,x,y,a,b=tr[i]
 if t=='V':continue
 target=spec(n)[1]
 if n=='GND':target=.5 if w<1 else (w if i>=413 else 3)
 if n in hv:target=3 if w>=1 else .6
 if target<=w:continue
 g=core[i];space=min(x,a,150-max(x,a),y,b,90-max(y,b))-(1 if n in hv else .41)
 for j in tree.query(g,predicate='dwithin',distance=5):
  if not l&ly[j] or ns[j]==n:continue
  clearance=max(gap[j],gap[base+i])
  if (n in hv or ns[j] in hv) and typ[j]=='P':clearance=max(clearance,1.25)
  space=min(space,g.distance(geom[j])-clearance-.015)
  if space<=w/2:break
 width=min(target,math.floor(space*40)/20)
 if width>w+.001:
  geom[base+i]=g.buffer(width/2)
  parts=rows[i].split();parts[3]=str(width);rows[i]=' '.join(parts)+'\n'
open('v3/routes.txt','w').writelines(rows)
print('Widened',sum(a!=b for a,b in zip(rows,open('v3/thin.txt'))),flush=True)
def pieces(shape,depth=0):
 for p in sh.get_parts(shape):
  if p.geom_type!='Polygon' or p.area<.5:continue
  if len(p.interiors):
   if depth>15:continue
   x,y,X,Y=p.bounds;u,v,U,V=p.interiors[0].bounds
   k=(u+U)/2
   for mask in (box(x-1,y-1,k,Y+1),box(k,y-1,X+1,Y+1)):
    yield from pieces(p.intersection(mask),depth+1)
  else:yield p
fills=[]
for l in (1,2):
 for n in hv+['GND']:
  seed=[geom[i+base] for i,(t,name,layer,w,*_) in enumerate(tr) if name==n and layer==l and w>=.75 and i<413]
  if not seed:continue
  existing=sh.union_all(seed)
  area=existing.buffer(1.35,quad_segs=4).intersection(box(1.1,1.1,148.9,35))
  obstacles=[]
  idx=STRtree(geom).query(area,predicate='dwithin',distance=1.5)
  for j in idx:
   if not l&ly[j] or (ns[j]==n and not (n=='GND' and j>=base+413 and typ[j] in ('L','V'))):continue
   dist=1.32 if typ[j]=='P' else .88
   obstacles.append(geom[j].buffer(dist,quad_segs=6))
  mask=area.difference(sh.union_all(obstacles)).buffer(-.24,quad_segs=4).buffer(.24,quad_segs=4).simplify(.018)
  for p in pieces(mask):
   if p.intersection(existing).area<.25 or p.difference(existing).area<.25:continue
   assert p.is_valid
   for j in idx:
    if l&ly[j] and ns[j]!=n:assert p.distance(geom[j])>=(1.25 if typ[j]=='P' else .8)
   fills.append([n,l,list(p.exterior.coords)])
   add(p,n,l,.8,'F')
print('Fill pieces',len(fills))
json.dump(fills,open('v3/copper.json','w'))
