"""Keep a conflict-free subset of complete connections, never partial crossings."""
from data import *
from shapely import box,Point,LineString,STRtree
import sys
s=open(sys.argv[1]).read()
geo=[];layer=[];name=[];net=[];edges=[]
def add(shape,l,n,desc,idx=-1):
 geo.append(shape);layer.append(l);net.append(n);name.append(desc);edges.append(idx)
for n,r,x,y,w,h,l in pads:add(box(x-w/2,y-h/2,x+w/2,y+h/2),l,n,r)
for x,y in holes:add(Point(x,y).buffer(3.25),3,'NA','hole')
for x,y,h,w in [(139,61,1.75,5),(46.5,24.5,.92,2.45),(110.5,24.5,.92,2.45)]:
 add(box(x-w,y-h,x+w,y+h),3,'NA','slot')
def seg(row,idx):
 t,n,l,w,x,y,a,b=row.split()
 x,y,a,b=[float(k)*.1 for k in (x,y,a,b)]
 g=Point(x,y) if t=='V' else LineString([(x,y),(a,b)])
 add(g.buffer(float(w)/2),int(l),n,row,idx)
fixed=open('v3/fixed.txt').read()
for row in fixed.splitlines():seg(row,-1)
blocks=s.split('# ')[1:]
for idx,block in enumerate(blocks):
 for row in block.splitlines()[1:]:seg(row,idx)
tree=STRtree(geo)
cross=collections.defaultdict(set)
fatal=[]
for i,j in zip(*tree.query(geo,predicate='dwithin',distance=.18)):
 if i>=j or not layer[i]&layer[j] or net[i]==net[j]:continue
 d=geo[i].distance(geo[j])
 if d>=.17999 or ('slot' in [name[i],name[j]] and d>0):continue
 a,b=edges[i],edges[j]
 if a<0 and b<0:fatal.append((name[i],name[j],d));continue
 if a>=0:cross[a].add(b)
 if b>=0:cross[b].add(a)
kill=set()
while cross:
 a=max(cross,key=lambda i:(-1 in cross[i],len(cross[i]),-len(blocks[i])))
 kill.add(a)
 for b in cross.pop(a):
  if b<0:continue
  cross[b].discard(a)
  if not cross[b]:del cross[b]
print(len(kill),'skipped',len(fatal),'fixed issues',fatal[:6])
print([blocks[i].splitlines()[0] for i in sorted(kill)][:8])
with open('v3/routes.txt','w') as f:
 f.write(fixed)
 for idx,block in enumerate(blocks):
  if idx not in kill:
   for row in block.splitlines()[1:]:print(row,file=f)
