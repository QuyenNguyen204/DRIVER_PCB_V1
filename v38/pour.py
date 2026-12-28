import sys
sys.argv=['pour','v38/base.epro2','v3/sync/MCU/nets.csv']
from audit import *
from pathlib import Path
g,l,n,ids,P=geometry(True)
# Reserve the outer edge for the parallel return. Keep all phase tracks intact.
trim={}
for i in range(P,len(g)):
 if n[i]=="$2N95" and l[i]==2 and ids[i].startswith("FILL") and g[i].bounds[1]<3.9:
  g[i]=g[i] & box(0,3.9,150,90)
  assert g[i].geom_type=="Polygon"
  trim[i]=g[i]
hv=set('+85V PM_B+ PM_B- $2N72 $2N95 $2N96 $2N97 $1N295 $1N296 $1N299 200VDET'.split())|{'$2N'+str(k) for k in [89,90,91,92,*range(98,110)]}
power=set('U5.4 U5.6 C25.2 C26.2 C29.2 Q3.3 Q5.3 Q7.3 Q9.3'.split())
pads=[i for i in range(P) if n[i]=='GND']
vias=[i for i in range(P,len(g)) if n[i]=='GND' and l[i]==3]
fixed=[i for i in range(P,len(g)) if n[i]=='GND' and ids[i].startswith('LINE') and objects[i-P][1]['width']*mm>1]
U=sh.union_all
board=box(.5,.5,149.5,89.5)-U([Point(x,y).buffer(3.75) for x in [5,145] for y in [5,85]]+[box(134,59,144,63),box(44,23.5,49,25.5),box(108,23.5,113,25.5)])
star=LineString([(31.54,29),(33.5,29)]).buffer(1.4)
def clean(q,r=.09):
 return q.buffer(-r,quad_segs=6).buffer(r,quad_segs=6).simplify(.003)
def zone(k):
 others=[i for i in range(len(g)) if l[i]&k and n[i]!='GND']
 b=board-U([g[i].buffer(.816 if n[i] in hv and n[i]!='200VDET' else .187,quad_segs=8) for i in others])
 p=U([g[i] for i in fixed if l[i]==k]+[g[i] for i in pads if ids[i] in power])
 if k==2:p=p|LineString([(37.54,7.5),(37.54,1.8),(133.54,1.8),(133.54,7.5)]).buffer(1.35)|U([LineString([(x,1.8),(x,7.5)]).buffer(1.35) for x in (69.54,101.54)])
 c=U([g[i] for i in pads if ids[i] not in power and l[i]&k and ids[i]!='C24.2'])
 pg=clean((p.buffer(1.1 if k==2 else .74)&b)-c.buffer(1.03))
 pg=U([a for a in sh.get_parts(pg) if a.area>.5 and a.intersects(p)])
 cg=clean(b-pg.buffer(1.02),.078)
 return pg,cg
zones=[zone(k) for k in [1,2]]
def groups(bridge):
 G=[];L=[];I=[]
 for i in pads+vias:
  G.append(g[i]);I.append(ids[i]);L.append(l[i])
 for k,(pg,cg) in enumerate(zones,1):
  for t,z in [('p',pg),('c',cg)]:
   for j,a in enumerate(sh.get_parts(z)):
    if a.area>.035:G.append(a);L.append(k);I.append(t+str(k)+'_'+str(j))
  if bridge and k==1:G.append(star&board);L.append(k);I.append('star')
 parent=list(range(len(G)))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 for i,j in zip(*STRtree(G).query(G,predicate='intersects')):
  if i<j and L[i]&L[j] and G[i].intersection(G[j]).area>.001:parent[root(i)]=root(j)
 D=collections.defaultdict(list)
 for i,r in enumerate(I):D[root(i)].append(i)
 for a in D.values():
  refs=[I[i] for i in a if i<len(pads)]
  if refs:print(len(refs),set(refs)&power, [s for s in refs if s not in power][:8])
 return G,L,I,D
pg=U([z[0] for z in zones])
vias=[i for i in vias if g[i].distance(pg)>1.01]
c24=ids.index('C24.2')
pads.remove(c24)
G,L,I,D=groups(False)
import numpy as np
# Candidate stitching sites with clearance to all pads and existing vias.
keepout=U([g[i].buffer(.49 if i<P else .56) for i in range(len(g)) if i<P or l[i]==3])
safe=(zones[0][1]&zones[1][1])-keepout
safe=safe-pg.buffer(1.32)
safe=safe&zones[0][1].buffer(-.31)&zones[1][1].buffer(-.31)
sites=[]
for a in sh.get_parts(safe):
 if a.area<.003:continue
 sites.append(a.representative_point())
 if a.area>1:
  x,y,X,Y=a.bounds
  xx,yy=np.meshgrid(np.arange(x,X,1),np.arange(y,Y,1))
  sites.extend(sh.points(xx,yy)[sh.contains_xy(a,xx,yy)])
tree=STRtree(G)
parent=list(range(len(G)))
def root(i):
 while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
 return i
for a in D.values():
 for i in a:parent[i]=a[0]
edges=[]
for p in sites:
 a=[i for i in tree.query(p,predicate='intersects') if I[i].startswith('c')]
 if len(a)==2:edges.append((p,*a))
target=root(I.index('U1.28'))
def todo():
 return [i for i in range(len(pads)) if I[i] not in power and root(i)!=root(target)]
stitch=[]
for step in range(10):
 missing=todo()
 if not missing:break
 near=STRtree([G[i] for i in missing])
 opts=[]
 for p,i,j in edges:
  a,b=root(i),root(j)
  if a==b or any(p.distance(q)<.9 for q in stitch):continue
  if root(target) not in (a,b) and min(a,b)>=len(pads):continue
  score=near.query_nearest(p,return_distance=True)[1][0]
  opts.append((score+10*(root(target) not in (a,b))+30*(min(a,b)>=len(pads)),p,i,j))
 if not opts:break
 _,p,i,j=min(opts,key=lambda v:v[0])
 stitch.append(p);parent[max(root(i),root(j))]=min(root(i),root(j))
print('stitched',len(stitch),'missing',[I[i] for i in todo()])
for i in todo()[:6]:
 print(I[i],sorted((round(G[u].distance(G[v]),3),I[u],I[v]) for u in range(len(G)) if root(u)==root(i) for v in range(len(G)) if root(v)==root(target) and L[u]&L[v])[:2])
print('star contacts',[(I[i],root(i)) for i in tree.query(star,predicate='intersects') if L[i]&1],root(target))
assert not todo()
pr=root(I.index('Q3.3'))
assert all((root(i)==pr)==(I[i] in power) for i in range(len(pads)))
assert root(target)!=pr
# Add short return paths near control pads where both sides have connected ground.
existing=[g[i].centroid for i in vias if root(I.index(ids[i]))==root(target)]+[g[i].centroid for i in pads if l[i]==3]
options=[p for p,i,j in edges if root(i)==root(j)==root(target)]
for i in sorted(range(len(pads)),key=lambda i:G[i].distance(Point(63,57))):
 if root(i)!=root(target) or L[i]==3:continue
 z=G[i].centroid
 if min(z.distance(p) for p in existing+stitch)<3:continue
 p=min(options,key=z.distance)
 if z.distance(p)<2.7 and min(p.distance(q) for q in existing+stitch)>1.1:stitch.append(p)
use={i for i in range(len(G)) if root(i) in [pr,root(target)]}
# Export only simple, solid paths. Tiles overlap so no copper gap at the seams.
def tiles(a):
 if a.geom_type!='Polygon':
  for b in sh.get_parts(a):
   if b.area>1e-5:yield from tiles(b)
  return
 if a.is_empty or a.area<.002:return
 if not a.interiors and len(a.exterior.coords)<950:
  yield a
  return
 x,y,X,Y=a.bounds
 if a.interiors:
  h=sorted((Polygon(r).representative_point() for r in a.interiors),key=lambda p:p.x if X-x>=Y-y else p.y)
  m=h[len(h)//2]
  dx,dy=m.x,m.y
  tol=min(.048,m.distance(a)*.45)
 else:dx,dy,tol=(x+X)/2,(y+Y)/2,.048
 rects=[box(x-1,y-1,dx+tol,Y+1),box(dx-tol,y-1,X+1,Y+1)] if X-x>=Y-y else [box(x-1,y-1,X+1,dy+tol),box(x-1,dy-tol,X+1,Y+1)]
 for r in rects:yield from tiles(a&r)
def mil(v):return round(v/mm,6)
def fmt(d):return json.dumps(d,separators=(',',':'),ensure_ascii=False)
ticket=max(json.loads(s.split('||')[0])['ticket'] for s in raw if s.startswith('{"type"'))
new=[]
def emit(t,d):
 j=len(new)+1
 new.append(fmt(dict(type=t,id=f'c308{j:012x}',ticket=ticket+j))+'||'+fmt(d)+'|')
for k in [1,2]:
 region=U([G[i] for i in use if I[i].startswith(('p','c')) and L[i]==k]+([star] if k==1 else []))
 print('area',k,region.area)
 for a in tiles(region):
  path=[]
  for x,y in a.exterior.coords:
   path.extend([mil(x),mil(-y)])
   if len(path)==2:path.append('L')
  emit('FILL',dict(partitionId='',groupId=0,netName='GND',layerId=k,width=.2,fillStyle='SOLID',path=[path],locked=False,zIndex=-1,isBridgingCopper=False,networkList=[],refs=[]))
for p in stitch:
 d=objects[vias[0]-P][1].copy()
 d.update(centerX=mil(p.x),centerY=mil(-p.y))
 emit('VIA',d)
active=insert=False
result=[];idx=P
for row in raw:
 if row.startswith('{"type":"DOCHEAD"'):active='"docType":"PCB"' in row
 if active and row.startswith(('{"type":"LINE"','{"type":"FILL"','{"type":"VIA"')):
  if not insert:result.extend(new);insert=True
  i=idx;idx+=1
  if i in trim:
   path=[]
   for x,y in trim[i].exterior.coords:
    path.extend([mil(x),mil(-y)])
    if len(path)==2:path.append("L")
   row=row.split("||")[0]+"||"+fmt(dict(objects[i-P][1],path=[path]))+"|"
  if n[i]=='GND' and not (i in vias and I.index(ids[i]) in use):continue
 result.append(row)
assert idx==len(g)
print('stitching',len(stitch),'new',len(new))
with zipfile.ZipFile('v38/DRIVER-V3.8-MCU.epro2','w') as dst:
 for item in archive.infolist():dst.writestr(item,'\n'.join(result).encode() if item.filename=='DRIVER.epru' else archive.read(item))
