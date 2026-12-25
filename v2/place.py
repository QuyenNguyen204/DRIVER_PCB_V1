import zipfile,json,glob,collections,math
z=zipfile.ZipFile(glob.glob('Pro*.epro2')[0])
lines=z.read('DRIVER.epru').decode().split('\n')
docs={}
for i,l in enumerate(lines):
 if '||' not in l:continue
 a,b=l.rstrip().split('||',1)
 h=json.loads(a);d=json.JSONDecoder().raw_decode(b)[0] if b.startswith('{') else {};t=h['type']
 if t=='DOCHEAD':
  doc=docs[d['uuid']]=[]
  if d['docType']=='PCB':pcb=doc
 doc.append((t,h.get('id'),d,i))
attrs=collections.defaultdict(dict)
for t,k,d,i in pcb:
 if t=='ATTR':attrs[d['parentId']][d['key']]=d['value']
refs={v['Designator']:k for k,v in attrs.items() if 'Designator' in v}
fp={r:docs[attrs[k]['Footprint']] for r,k in refs.items() if 'Footprint' in attrs[k]}
nets=collections.defaultdict(dict)
for t,k,d,i in pcb:
 if t=='PAD_NET':
  _,c,num,p=json.loads(k)
  if not d or c not in refs.values():continue
  nets[attrs[c]['Designator']][num]=d['padNet']
mm=.0254
def bounds(r):
 pts=[(-30,-30),(30,30)]
 for t,k,d,i in fp.get(r,[]):
  if t=='PAD':
   p=d['defaultPad'];w=p['width']/2;h=p['height']/2
   if d['padAngle']%180:w,h=h,w
   for s in [-1,1]:pts.append((d['centerX']+s*w,d['centerY']+s*h))
  if t=='POLY' and d['layerId'] in (3,48):
   a=d['path']
   if a[0]=='CIRCLE':
    _,x,y,rad=a[:4];pts.extend([(x-rad,y-rad),(x+rad,y+rad)])
   elif a[0]=='R':
    _,x,y,w,h=a[:5];pts.extend([(x,y),(x+w,y-h)])
   elif type(a[0])!=str:
    pts.append(a[:2])
    if a[2]=='L':
     for j in range(3,len(a)-1,2):
      if type(a[j])==str or type(a[j+1])==str:break
      pts.append(a[j:j+2])
 x,y=zip(*pts)
 return max(map(abs,x))*mm,max(map(abs,y))*mm
size={r:bounds(r) for r in refs}
# Coordinates in mm from the upper left, viewed from above.

bottom={'U6','U11','U16','U20'}|{'R'+str(n) for n in [1,2,3,5,6,7,8,9,31,32,33,34,35,40,41,42,43,44,49,50,51,52,53,56,57,58,59,60,61,62,63,64,65,66,70,71]}
th={r for r in fp if any(t=='PAD' and d['hole'] for t,k,d,i in fp[r])}
assert not bottom&th
pos={}
holes=[(x,y) for x in (5,145) for y in (5,85)]
def gap(r):
 return 2.1 if r.startswith('CN') or r=='U5' else .52
def fits(r,x,y):
 w,h=size[r]
 if min(x-w,150-x-w,y-h,90-y-h)<1:return False
 if any(abs(x-a)<w+4 and abs(y-b)<h+4 for a,b in holes):return False
 for q,(a,b) in pos.items():
  if (q in bottom)!=(r in bottom) and not {r,q}&th:continue
  u,v=size[q];g=max(gap(q),gap(r))
  if abs(x-a)<w+u+g and abs(y-b)<h+v+g:return False
 return True
def put(r,x,y):
 assert r in refs and r not in pos,r
 for dx,dy in offsets:
  if fits(r,x+dx,y+dy):
   pos[r]=(x+dx,y+dy)
   return
 raise ValueError(r)
offsets=sorted(((i/2,j/2) for i in range(-64,65) for j in range(-64,65)),key=lambda p:p[0]**2+p[1]**2)

for j in range(8):put('Q'+str(j+2),19+16*j,7.5)
for r,x,y in [('U5',10,23),('CN5',75,27),('C25',29,29),('C29',95,29),('C26',19,31),('C24',8,37),('TH1',75,8)]:put(r,x,y)
for row,y,x in [([2,3,4,6,1,8,9,10],84,10),([7,11,12,13],74,44)]:
 for n in row:
  r='CN'+str(n);w=size[r][0];put(r,x+w,y);x+=2*w+2.35
for j in range(4):
 x=26+32*j
 for r,dx,y in [(('U9','U13','U18','U22')[j],0,19),(('C28','C34','C39','C44')[j],-1,12.8),(('C30','C35','C40','C81')[j],-2,24.5),(('U7','U12','U17','U21')[j],-7,19),(('U6','U11','U16','U20')[j],-6,22),(('U8','U14','U19','U23')[j],6,39),('RN'+str([1,3,4,5][j]),6,46),('R'+str([32,41,50,57][j]),0,26)]:
  put(r,x+dx,y)
 for m in range(2):
  n=j*2+m;gx=19+16*n-2.5
  for k,r in enumerate(['D'+str(6+n),'R'+str([33,34,42,43,51,52,58,59][n]),'R'+str([31,35,40,44,49,53,56,60][n])]):
   put(r,gx,13 if not k else 9+3*k)
for r,x,y in [('U10',48,23),('U15',112,23),('U1',64,56),('U3',46,64),('U24',16,48),('U25',16,62),('U27',7,49),('U28',7,63),('D14',15,42),('D15',12,56),('C53',6,56),('C55',6,73),('U29',29,61),('U26',90,56),('Q1',19,72),('U2',40,55),('U4',34,69),('U34',139,61),('U35',120,60),('U36',110,57),('U33',96,66),('U31',107,45),('SW1',38,75),('SW2',140,75),('C48',19,51),('C49',19,65),('C32',48,18),('C36',112,18)]:put(r,x,y)
for j in range(4):put('C'+str([31,38,41,45][j]),28+32*j,33)
for j,x,y in [(17,55,57),(18,55,59.5),(19,61,47),(20,65,47),(21,60,65),(22,64,65),(10,73,54),(12,69,65),(14,55,54),(23,16,35),(1,40,63),(8,36,66)]:
 put('C'+str(j),x,y)
for j in range(1,24):
 r='C'+str(j)
 if r in refs and r not in pos:
  a=math.pi*2*j/23
  put(r,64+10*math.cos(a),56+10*math.sin(a))
members=collections.defaultdict(set)
for r,nn in nets.items():
 for n in nn.values():
  if n:members[n].add(r)
def target(r):
 points=[]
 for n in nets[r].values():
  for q in sorted(members[n]):
   if q in pos and len(members[n])<16:points.append(pos[q])
 if points:return tuple(round(sum(a)/len(a)*2)/2 for a in zip(*points))
 if r.startswith('C'):
  num=int(r[1:])
  if 47<=num<=60:return (28,56)
  if num<46:return (80,40)
 return (102,60)
while len(pos)<len(refs):
 r=max((r for r in refs if r not in pos),key=lambda r:(any(members[n]&pos.keys() and len(members[n])<16 for n in nets[r].values()),max(size[r])))
 put(r,*target(r))


import csv
with open('v2/placement.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Ref','X_mm','Y_mm','Layer'])
 for r,(x,y) in pos.items():w.writerow([r,x,y,2 if r in bottom else 1])
