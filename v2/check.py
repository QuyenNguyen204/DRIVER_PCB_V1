from data import *
from shapely import box,LineString,Point,STRtree
from pathlib import Path
import csv
def routes(num):
 for row in open(f'v2/routes{num}.txt'):
  t,n,l,w,x,y,a,b=row.split()
  yield t,n,int(l),float(w),int(x)/10,int(y)/10,int(a)/10,int(b)/10
def check(num):
 g=[];ns=[];ls=[];labels=[];length=via=0
 def add(n,l,label,shape):
  ns.append(n);ls.append(l);labels.append(label);g.append(shape)
 for n,r,x,y,w,h,l in pads:add(n,l,r,box(x-w/2,y-h/2,x+w/2,y+h/2))
 for j,(t,n,l,w,x,y,a,b) in enumerate(routes(num)):
  if t=='V':shape=Point(x,y);via+=1
  else:shape=LineString([(x,y),(a,b)]);length+=shape.length
  add(n,l,t+str(j),shape.buffer(w/2,quad_segs=12))
 parent=list(range(len(g)))
 def find(i):
  while i!=parent[i]:parent[i]=parent[parent[i]];i=parent[i]
  return i
 tree=STRtree(g);shorts=[];warnings=[]
 for i,j in zip(*tree.query(g,predicate='dwithin',distance=.81)):
  if i>=j or not ls[i]&ls[j]:continue
  if ns[i]==ns[j]:
   if g[i].intersects(g[j]):parent[find(i)]=find(j)
  else:
   d=g[i].distance(g[j])
   if d==0:shorts.append((labels[i],labels[j]))
   if d+.0001<max(spec(ns[i])[2],spec(ns[j])[2]):
    warnings.append((labels[i],labels[j],ns[i],ns[j],round(d,3)))
 groups=collections.defaultdict(lambda:collections.defaultdict(list))
 for i in range(len(pads)):
  if ns[i]!='-':groups[ns[i]][find(i)].append(labels[i])
 print(num,len(groups),sum(len(v)-1 for v in groups.values()),sum(len(v)>1 for v in groups.values()),via,round(length),len(shorts),shorts[:4],len(warnings),[n for n in hv if len(groups[n])>1])
 with open(f'v2/open{num}.csv','w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['Net','Missing','Connected islands'])
  for n,v in sorted(groups.items()):
   if len(v)>1:w.writerow([n,len(v)-1,' | '.join(' '.join(a) for a in v.values())])
 with open(f'v2/gaps{num}.csv','w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['A','B','NetA','NetB','gap_mm']);w.writerows(warnings)
if __name__=='__main__':
 for num in range(1,4):check(num)
