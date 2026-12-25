"""Prune redundant signal vias and tails while retaining each pad component."""
from check import *
from collections import defaultdict
import shapely as sh
rows=open('v3/routes.txt').readlines()
nf=len(open('v3/fixed.txt').readlines())
rows=list(dict.fromkeys(rows[:nf]+[row for row in rows[nf:]]))
open('v3/routes.txt','w').writelines(rows)
geo=[];nets0=[];layers=[];mandatory=set()
def add(g,n,l):
 geo.append(g);nets0.append(n);layers.append(l)
for n,r,x,y,w,h,l in pads:add(box(x-w/2,y-h/2,x+w/2,y+h/2),n,l)
P=len(geo)
data=list(routes(3))
for t,n,l,w,x,y,a,b in data:add((Point(x,y) if t=='V' else LineString([(x,y),(a,b)])).buffer(w/2),n,l)
robust=[set() for g in geo]
adj=[set() for g in geo]
for i,j in zip(*STRtree(geo).query(geo,predicate='intersects')):
 if i<j and nets0[i]==nets0[j] and layers[i]&layers[j]:
  adj[i].add(j);adj[j].add(i)
  if geo[i].intersection(geo[j]).area>=.006:robust[i].add(j);robust[j].add(i)
def remove(i):
 for j in adj[i]:adj[j].remove(i)
 adj[i].clear()
removed=set()
for rep in range(3):
 prev=len(removed)
 for i in sorted(range(P+nf,len(geo)),key=lambda i:(layers[i]!=3,-geo[i].area)):
  if i in removed:continue
  # Only remove redundant paths when remaining copper overlaps robustly.
  todo=set(adj[i])
  if len(todo)>1:
   q=[todo.pop()];seen={i,q[0]}
   while todo and q:
    v=q.pop()
    for k in adj[v]-seen:
     if k not in robust[v]:continue
     seen.add(k);todo.discard(k);q.append(k)
   if todo:continue
  remove(i);removed.add(i)
 if len(removed)==prev:break
print('Redundant vias/tracks',sum(layers[i]==3 for i in removed),len(removed))
open('v3/routes.txt','w').writelines(row for i,row in enumerate(rows) if i+P not in removed)
