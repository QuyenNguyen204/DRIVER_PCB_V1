from check import *
import sys,re
report='\n'.join(open(f).read() for f in sys.argv[1:])
rows=re.findall(r'(?m)^(\d+)\s*\n([^\n]*Error[^\n]*)',report)
assert sorted(int(i) for i,l in rows)==list(range(1,491))
con=collections.Counter(re.search(r'Common\s+.*?\((.*?)\):',l)[1] for i,l in rows if int(i)<=301)
def simulate(old):
 geom=[];ns=[];layers=[];names=[]
 def add(n,l,g,r):
  ns.append(n);layers.append(l);geom.append(g);names.append(r)
 for n,r,x,y,w,h,l in pads:
  ref=r.split('.')[0]
  if old and ref in bottom:x=2*pos[ref][0]-x
  if not old and ref=='R16':x+=1.3
  add(n,l,box(x-w/2,y-h/2,x+w/2,y+h/2),r)
 for i,(t,n,l,w,x,y,a,b) in enumerate(routes(2)):
  if not old:
   if i in (835,1244,1453):x+=1.3
   if i in (1243,1244,1452,1453):a+=1.3
  g=Point(x,y) if t=='V' else LineString([(x,y),(a,b)])
  add(n,l,g.buffer(w/2),t+str(i))
 parent=list(range(len(ns)))
 def root(i):
  while parent[i]!=i:i=parent[i]
  return i
 cross=0
 for i,j in zip(*STRtree(geom).query(geom,predicate='dwithin',distance=.181)):
  if i>=j or not layers[i]&layers[j]:continue
  d=geom[i].distance(geom[j])
  if ns[i]==ns[j]:
   if d==0:parent[root(i)]=root(j)
  elif d<.17999:
   cross+=1
   if not old:print(names[i],names[j],d)
 groups=collections.defaultdict(set)
 for i,n in enumerate(ns):
  if n!='-':groups[n].add(root(i))
 return {n:len(v) for n,v in groups.items() if len(v)>1},cross
before,_=simulate(True)
after,cross=simulate(False)
print('before/after/remaining gaps <.18',len(before),len(after),cross)
print('difference',set(before)^set(con),set(after)-set(con))
print('reported objects on predicted closed nets',sum(con[k] for k in con if k not in after))
with open('v2/connections301.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Net','EasyEDA_objects','Original_groups','Repaired_groups'])
 for n in sorted(set(before)|set(after)|set(con)):w.writerow([n,con[n],before.get(n,1),after.get(n,1)])
