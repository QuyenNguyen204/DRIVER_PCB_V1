from data import *
from pathlib import Path
from shapely import box,Point,LineString,STRtree
out=Path('v36')
original=pos.copy()
ang={}
def put(r,x,y,a=0):
 pos[r]=(x,y);ang[r]=a
put('U5',12,22)
put('C25',7.1,37.64,270)
put('C26',18.6,34)
put('C24',29,29)
put('R4',56.2,47)
put('C23',21,38.5)
put('C2',73,62.9)
put('P1',75,51.2)
put('D3',77,63)
put('TP17',52,55.5)
put('TP18',54.5,55.5)
put('TP2',74.1,70.05)
put('TP3',71.4,70.05)
put('TP4',58.4,65.5)
put('D4',72.6,64.9,180)
put('D5',77.1,65)
put('D1',79.9,53.6)
put('TP1',57.5,68.3)
put('DA1',77.3,67.8)
put('RA2',73,67.25)
rc=[]
for i,(r,c,p) in enumerate([(12,5,9),(27,27,11),(24,16,12),(14,6,14),(20,15,15)]):
 x=60.6+2.1*i
 put('C'+str(c),x,65.3,90)
 put('R'+str(r),x,69,270 if r==12 else 90)
 rc.append((r,c,p))
for i,(r,c,p) in enumerate([(18,7,24),(10,3,19),(11,4,18)]):
 y=56.4+2.2*i
 put('C'+str(c),72.5,y,180)
 put('R'+str(r),76.3,y,180)
 rc.append((r,c,p))
for i,(r,c,p) in enumerate([(72,52,62),(69,50,63)]):
 y=57.9+i*2
 put('C'+str(c),55.5,y,180)
 put('R'+str(r),52.3,y)
 rc.append((r,c,p))
for r in ang:
 if ang[r]%180:size[r]=size[r][::-1]
for r in pos:
 for q in pos:
  if r>=q or (r not in ang and q not in ang) or ((r in bottom)!=(q in bottom) and not any(d['layerId']==12 for a in [r,q] for t,_,d,_ in fp.get(a,[]) if t=='PAD')):continue
  if all(abs(pos[r][i]-pos[q][i])<size[r][i]+size[q][i]+.33 for i in (0,1)):print('near',r,q)
pins={}
for n,p,x,y,w,h,l in pads:
 r=p.split('.')[0]
 x-=original[r][0];y-=original[r][1]
 for _ in range(ang.get(r,0)//90):x,y=y,-x;w,h=h,w
 pins[p]=(n,pos[r][0]+x,pos[r][1]+y,w,h,l)
with (out/'pins').open('w') as f:
 for p,(n,*v) in pins.items():print(n,p,*v,file=f)
fixed=[]
for i,row in enumerate(open('v3/fixed.txt')):
 t,n,l,w,x,y,a,b=row.split()
 if n=='+85V' and float(w)>1:continue
 if n=='GND' and (max(int(x),int(a))<=315 or (l=='1' and int(x)>=1015 and int(y)<80 and int(b)<80)):continue
 fixed.append(row)
def track(n,l,w,*pts):
 for (x,y),(a,b) in zip(pts,pts[1:]):
  fixed.append('L %s %d %.3f %d %d %d %d\n'%(n,l,w,*[round(t*10) for t in (x,y,a,b)]))
# feed capacitors at their positive rail pads before leaving for MOSFETs
track('+85V',2,4,(7.8,19.5),(7.3,19.5),(3.2,23.6),(3.2,31.2),(7.1,35.1),(13.8,35.1),(14.9,34))
track('+85V',1,4,(14.9,34),(12.7,31.8),(5.4,31.8),(3.2,29.6),(3.2,14),(13.9,3.3),(115,3.3))
for x in [19,51,83,115]:
 track('+85V',1,4,(x,3.3),(x,4.1))
 track('+85V',1,2,(x,4.1),(x,7.5))
track('+85V',1,2,(83,7.5),(83,8.9),(84.2,10.1),(91.9,10.1),(93.5,11.7),(93.5,28),(92.5,29))
track('GND',1,2.5,(7.8,24.9),(10.3,27.4),(13.7,27.4),(16.2,24.9),(16.2,27.8),(22.4,34),(26.5,34),(31.5,29))
track('GND',1,2.5,(7.1,40.2),(9.5,40.2),(11.4,38.3),(18.1,38.3),(22.4,34))
track('GND',2,2.5,(101.5,7.5),(101.5,5),(104.6,1.9),(131.8,1.9),(133.5,3.6),(133.5,7.5))
for x,y in [(135,340),(162,340),(149,327),(149,353)]:fixed.append(f'V +85V 3 0.7 {x} {y} 0 0\n')
# RC filter pair: constrain the local signal path through C before U1
locked=set()
for r,c,p in rc:
 n=nets['U1'][str(p)]
 def pad(ref):return next(q for q,v in pins.items() if q.split('.')[0]==ref and v[0]==n)
 a=pad('R'+str(r));b=pad('C'+str(c));d='U1.'+str(p)
 locked.add((n,a,b,d))
def xy(p):return tuple(round(x,1) for x in pins[p][1:3])
for n,a,b,d in sorted(locked):
 x,y=xy(a);u,v=xy(b)
 if y>66:track(n,1,.25,(x,y),(x-.95,y-.95),(x-.95,v+.95),(u,v))
 elif x>70:track(n,1,.25,(x,y),(x-.9,y-.9),(u+.9,y-.9),(u,v))
 else:track(n,1,.25,(x,y),(x+.9,y-.9),(u-.9,y-.9),(u,v))
def check():
 records=[]
 for p,(n,x,y,w,h,l) in pins.items():records.append((p,n,l,box(x-w/2,y-h/2,x+w/2,y+h/2)))
 for i,row in enumerate(fixed):
  t,n,l,w,x,y,a,b=row.split();x,y,a,b=[int(t)/10 for t in (x,y,a,b)]
  records.append((i,n,int(l),(Point(x,y) if t=='V' else LineString([(x,y),(a,b)])).buffer(float(w)/2)))
 for i,j in zip(*STRtree([r[3] for r in records]).query([r[3] for r in records],predicate='dwithin',distance=.81)):
  p,n,l,g=records[i];q,m,k,h=records[j]
  if i>=j or n==m or not l&k:continue
  gap=g.distance(h)
  if gap<.17999 or (gap<.799 and '+85V' in (n,m) and (isinstance(p,int) or isinstance(q,int))):
   print(round(gap,3),p if type(p)==str else fixed[p].strip(),q if type(q)==str else fixed[q].strip())
check()
(out/'fixed').write_text(''.join(fixed))
# Keep the original spanning trees outside the local changes.
edges=collections.defaultdict(list)
for row in open('v3/optimized.txt'):
 if row.startswith('#'):
  _,n,a,b,*_=row.split();e=[a,b,[]];edges[n].append(e)
 else:e[2].append(row)
for n,a,b,d in locked:
 todo={p for p,v in pins.items() if v[0]==n}-{a,b,d}
 edges[n]=[[b,d,[]]]
 if n=='ADCINA3':edges[n].append([d,'U1.13',[]]);todo.remove('U1.13')
 while todo:
  p=min(todo,key=lambda p:(math.dist(xy(a),xy(p)),p));todo.remove(p)
  edges[n].append([b if p=='U1.21' else a,p,[]])
# Rebuild ground and logic supplies locally as the nearest connections have changed.
for n in ('GND','+3.3V','+24V'):
 allpins={p for a,b,_ in edges[n] for p in [a,b]}
 seed={'GND':'C24.2','+3.3V':'U29.2','+24V':'U5.3'}[n]
 if seed not in allpins:seed=min(allpins)
 allpins.remove(seed);seen={seed}
 old={frozenset([a,b]):r for a,b,r in edges[n]}
 edges[n]=[]
 while allpins:
  dist,a,b=min((math.dist(pins[a][1:3],pins[b][1:3])+(0 if pins[a][-1]&pins[b][-1] else 2),a,b) for a in seen for b in allpins)
  edges[n].append([a,b,old.get(frozenset([a,b]),[])])
  allpins.remove(b);seen.add(b)
with open('v36/seed','w') as f:
 for n in sorted(edges):
  for a,b,rows in edges[n]:
   assert pins[a][0]==pins[b][0]==n
   print('#',n,a,b,file=f)
   if not {a.split('.')[0],b.split('.')[0]}&set(ang):f.writelines(rows)
with open(out/'moves.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Ref','X','Y','Angle'])
 for r in sorted(ang):w.writerow([r,*pos[r],ang[r]])
