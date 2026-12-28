import sys,math
sys.argv=['check','v38/DRIVER-V3.8-MCU.epro2','v3/sync/MCU/nets.csv']
from audit import *
assert audit(True) and audit(True,.025)
g,l,n,ids,P=geometry(True)
assert not any(t=='LINE' and d['netName']=='GND' for t,d in objects)
def stats(rows):
 result=collections.defaultdict(lambda:[0,0,0.])
 active=False
 for row in rows:
  if row.startswith('{"type":"DOCHEAD"'):active='"docType":"PCB"' in row
  if not active or not row.startswith(('{"type":"LINE"','{"type":"VIA"')):continue
  d=json.loads(row.split('||')[1][:-1]);r=result[d['netName']]
  if 'centerX' in d:r[1]+=1
  else:r[0]+=1;r[2]+=math.hypot(d['startX']-d['endX'],d['startY']-d['endY'])*mm
 return result
old=stats(zipfile.ZipFile('v37/DRIVER-V3.7-MCU.epro2').read('DRIVER.epru').decode().splitlines())
new=stats(raw)
with open('v38/routes.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['Net','Segments before','Vias before','mm before','Segments after','Vias after','mm after'])
 for name in sorted(old):w.writerow([name,*[round(x,3) for x in old[name]+new[name]]])
for a in [old,new]:print('excluding GND', [sum(b[i] for m,b in a.items() if m!='GND') for i in range(3)],'GND',a['GND'])
print('longer',[(s,round(new[s][2]-old[s][2],2)) for s in old if new[s][2]>old[s][2]+.1])
hv=set('+85V PM_B+ PM_B- $2N72 $2N95 $2N96 $2N97 $1N295 $1N296 $1N299 200VDET'.split())|{'$2N'+str(k) for k in [89,90,91,92,*range(98,110)]}
with open('v38/exceptions.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['Rule','Net1','Object1','Net2','Object2','mm','Required mm'])
 for i,j in zip(*STRtree(g).query(g,predicate='dwithin',distance=1.25)):
  if i>=j or not l[i]&l[j]:continue
  via=ids[i].startswith('VIA') and ids[j].startswith('VIA')
  if n[i]==n[j] and not via:continue
  d=g[i].distance(g[j])
  if n[i]!=n[j]:assert d>=.17999
  if via and d<(.19999 if n[i]==n[j] else .24999):w.writerow(['via',n[i],ids[i],n[j],ids[j],round(d,4),.2 if n[i]==n[j] else .25])
  if n[i]!=n[j] and {n[i],n[j]}&hv:
   limit=1.25 if j<P else .8
   if d<limit-.00001:w.writerow(['HV',n[i],ids[i],n[j],ids[j],round(d,4),limit])
for k,refs in [(1,['U5.4','C25.2','C26.2','Q3.3']),(2,['Q3.3','Q5.3','Q7.3','Q9.3'])]:
 z=sh.union_all([a for a,b,c in zip(g,l,n) if b&k and c=='GND'])
 for r in [.5,.8,1.,1.25]:
  print(k,r,any(all(a.distance(g[ids.index(i)])<r for i in refs) for a in sh.get_parts(z.buffer(-r))))
# Remove the C24 bridge on Top and test for unintended second links between the two domains.
cut=LineString([(31.54,29),(33.5,29)]).buffer(1.405)
domains=[]
for k in (1,2):
 z=sh.union_all([a for a,b,c in zip(g,l,n) if b&k and c=='GND'])
 domains.append(list(sh.get_parts(z-cut if k==1 else z)))
A,B=domains
parent=list(range(len(A+B)))
def root(i):
 while parent[i]!=i:i=parent[i]
 return i
for a,b,c in zip(g,l,n):
 if c!='GND' or b!=3:continue
 touches=[j for j,t in enumerate(A+B) if t.intersects(a)]
 for j in touches:parent[root(j)]=root(touches[0])
groups=collections.defaultdict(list)
for i in range(P):
 if n[i]=='GND' and ids[i]!='C24.2':
  j=next(j for j,t in enumerate(A+B) if (1 if j<len(A) else 2)&l[i] and t.intersects(g[i]))
  groups[root(j)].append(ids[i])
print('GND cut',[(len(a),a[:10]) for a in groups.values()])
assert sorted(map(len,groups.values()))==[9,154]
