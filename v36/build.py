"""Generate V3.6 from V3.5 MCU with fixed power and negotiated signals."""
import sys,math,zipfile,json,collections,csv
from pathlib import Path
import shapely as sh
from shapely import Point,LineString,Polygon,box,STRtree
import numpy as np
version={'--v37':'3.7','--v38':'3.8'}.get(sys.argv[1] if len(sys.argv)>1 else '', '3.6')
out=Path('v'+version.replace('.',''))
src='v3/sync/MCU/DRIVER-V3.5-MCU.epro2'
sys.argv=[sys.argv[0],src,'v3/sync/MCU/nets.csv']
import audit as au
mm=au.mm
def fmt(o):return json.dumps(o,separators=(',',':'),ensure_ascii=False)
def mil(x):return round(x/mm,5)
def encode(h,d):return fmt(h)+'||'+fmt(d)+'|'
def parse(row):
 a,b=row.split('||',1);return json.loads(a),json.loads(b[:-1])
positions={r['Ref']:(float(r['X']),float(r['Y']),int(r['Angle'])) for r in csv.DictReader(open(out/'moves.csv'))}
for r,(x,y,angle) in positions.items():
 assert au.parts[r]['layerId']==1
 au.parts[r].update(x=mil(x),y=mil(-y),angle=angle)
original=au.objects;au.objects=[]
g,l,n,ids,P=au.geometry(False)
oldfills=[]
for t,d in original:
 if t!='FILL' or d['netName']=='+85V':continue
 a=d['path'][0].copy();a.remove('L')
 q=Polygon([(x*mm,-y*mm) for x,y in zip(a[::2],a[1::2])])
 if q.bounds[0]>32:oldfills.append((q,d))
routes=[];seen=set()
def add(row,fix):
 t,net,layer,width,*v=row.split()
 x,y,a,b=[int(p)/10 for p in v]
 key=(net,t,layer,tuple(sorted([(x,y),(a,b)])))
 if key in seen:return
 seen.add(key)
 if t=='L' and (x,y)==(a,b):return
 w=float(width) if fix or t=='V' else .16
 if net=='GND' and w==1.8 and int(layer)==2:w=2.5
 name=au.mapping.get(net,net)
 geom=Point(x,y) if t=='V' else LineString([(x,y),(a,b)])
 routes.append([t,name,int(layer),w,x,y,a,b,geom,fix])
 g.append(geom.buffer(w/2));l.append(int(layer));n.append(name);ids.append(row.strip())
for row in open('v38/fixed' if version=='3.8' else 'v36/fixed'):add(row,True)
limit=len(g)
for row in open(out/'solution'):
 if not row.startswith('#'):add(row,False)
# Prune duplicate branches using actual rotated pads. Keep at least 25 um of overlap.
adj=[set() for _ in g];strong=[set() for _ in g]
for i,j in zip(*STRtree(g).query(g,predicate='intersects')):
 if i>=j or n[i]!=n[j] or not l[i]&l[j]:continue
 adj[i].add(j);adj[j].add(i)
 if g[i].buffer(-.026).intersects(g[j].buffer(-.026)):
  strong[i].add(j);strong[j].add(i)
removed=set()
for rep in range(5):
 for i in sorted(range(limit,len(g)),key=lambda i:(l[i]!=3,-g[i].area)):
  if i in removed:continue
  todo=adj[i].copy()
  if len(todo)>1:
   q=[todo.pop()];used={i,q[0]}
   while todo and q:
    v=q.pop()
    for k in (strong[v]&adj[v])-used:
     used.add(k);todo.discard(k);q.append(k)
   if todo:continue
  for v in adj[i]:adj[v].discard(i)
  adj[i].clear();removed.add(i)
keep=[i for i in range(len(g)) if i not in removed]
routes=[routes[i-P] for i in keep[P:]]
g,l,n,ids=([seq[i] for i in keep] for seq in (g,l,n,ids))
print('pruned',len(removed))
# Use available room for signals and supplies, keeping the narrowest sections only on escapes.
tree=STRtree(g)
for i in sorted(range(P,len(g)),key=lambda i:au.spec(next((a for a,b in au.mapping.items() if b==n[i]),n[i]))[0]):
 t,name,layer,w,x,y,a,b,core,fix=routes[i-P]
 if t=='V' or fix:continue
 target={'+24V':1.2,'+15V':.6,'+5V':.8,'+3.3V':.35,'GND':.5,'$3N17':1,'$3N18':1,'$3N25':1,'$3N26':1}.get(name,.25 if name.startswith(('GSDA','CBD','INPUT','CBND','200VDET','ENCODER')) else .2)
 room=target
 for j in tree.query(core,predicate='dwithin',distance=1.65):
  if l[j]&layer and name!=n[j]:
   room=min(room,2*(core.distance(g[j])-(.8 if n[j]=='+85V' else .181)))
 width=max(w,math.floor(room*100+.00001)/100)
 if width>w:g[i]=core.buffer(width/2);routes[i-P][3]=width
bad=[]
tree=STRtree(g)
for i,j in zip(*tree.query(g,predicate='dwithin',distance=.18)):
 if i>=j or n[i]==n[j] or not l[i]&l[j]:continue
 gap=g[i].distance(g[j])
 if gap<.17999:bad.append((round(gap,5),ids[i],ids[j]))
print('gaps',len(bad),sorted(bad)[:5])
(out/'gaps.txt').write_text(''.join(str(x)+'\n' for x in sorted(bad)))
ticket=max(json.loads(row.split('||')[0])['ticket'] for row in au.raw if row.startswith('{"type"'))
new=[]
def emit(t,d):
 j=len(new)+1
 new.append(encode(dict(type=t,id=f'c306{j:012x}',ticket=ticket+j),d))
def fill(name,layer,p):
 path=[]
 for x,y in p.exterior.coords:
  path.extend([mil(x),mil(-y)])
  if len(path)==2:path.append('L')
 emit('FILL',dict(partitionId='',groupId=0,netName=name,layerId=layer,width=.2,fillStyle='SOLID',path=[path],locked=False,zIndex=-1,isBridgingCopper=False,networkList=[],refs=[]))
for t,name,layer,w,x,y,a,b,core,fix in routes:
 d=dict(partitionId='',groupId=0,netName=name,locked=False,zIndex=-1,specialColor=None)
 if t=='V':
  d.update(centerX=mil(x),centerY=mil(-y),viaDiameter=mil(w),diameter=mil(w),holeDiameter=mil(w/2),innerDiameter=mil(w/2),viaInnerDiameter=mil(w/2),viaType='NORMAL',startLayer=1,endLayer=2,topSolderExpansion=None,bottomSolderExpansion=None)
  emit('VIA',d)
 else:
  d.update(layerId=layer,startX=mil(x),startY=mil(-y),endX=mil(a),endY=mil(-b),width=mil(min(w,2.5)))
  emit('LINE',d)
  if w>2.54:fill(name,layer,core.buffer(w/2-.00254,quad_segs=32))
for q,d in oldfills:
 name=d['netName'];layer=d['layerId']
 idx=[i for i in tree.query(q,predicate='dwithin',distance=.85) if l[i]&layer]
 if any(n[i]!=name and g[i].distance(q)<.8 for i in idx):continue
 if any(n[i]==name and g[i].intersection(q).area>.2 for i in idx):emit('FILL',d)
result=[];active=False;inserted=False
for row in au.raw:
 if row.startswith('{"type":"DOCHEAD"'):active='"docType":"PCB"' in row
 if active:
  if row.startswith(('{"type":"LINE"','{"type":"FILL"','{"type":"VIA"')):
   if not inserted:result.extend(new);inserted=True
   continue
  if row.startswith('{"type":"COMPONENT"'):
   h,d=parse(row);r=au.attrs[h['id']]['Designator']
   if r in positions:row=encode(h,au.parts[r])
  if row.startswith('{"type":"ATTR"'):
   h,d=parse(row);r=au.attrs[d['parentId']].get('Designator')
   if r in positions and d.get('x') is not None:
    x,y,angle=positions[r]
    d.update(x=mil(x-1.25),y=mil(-(y+(.7 if angle%180 else 1.55))),fontSize=30)
    row=encode(h,d)
 result.append(row)
assert inserted
assert not bad, 'copper clearance below 0.18 mm'
with zipfile.ZipFile(out/('base.epro2' if version=='3.8' else f'DRIVER-V{version}-MCU.epro2'),'w') as dst:
 for item in au.archive.infolist():dst.writestr(item,'\n'.join(result).encode() if item.filename=='DRIVER.epru' else au.archive.read(item))
