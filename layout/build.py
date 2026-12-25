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
pos={}
holes=[(x,y) for x in (5,155) for y in (5,105)]
def gap(r):
 return 2.1 if r.startswith('CN') or r=='U5' else .65
def fits(r,x,y):
 w,h=size[r]
 if min(x-w,160-x-w,y-h,110-y-h)<1:return False
 if any(abs(x-a)<w+4 and abs(y-b)<h+4 for a,b in holes):return False
 for q,(a,b) in pos.items():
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
for j in range(8):put('Q'+str(j+2),20+16*j,4)
for r,x,y in [('U5',10,24),('CN5',151,19),('C25',27,28),('C29',91,28),('C26',15,36),('C24',7,37),('TH1',76,6)]:put(r,x,y)
for row,y in [([2,3,4,6,1,8,9,10,12],104),([7,11,13],93)]:
 x=10 if y==104 else 53
 for n in row:
  r='CN'+str(n);w=size[r][0];put(r,x+w,y);x+=2*w+2.6
for j in range(4):
 x=27+j*32
 for r,dx,y in [(('U9','U13','U18','U22')[j],0,16),(('C28','C34','C39','C44')[j],-1,9.5),(('C30','C35','C40','C81')[j],-2,21.5),(('U7','U12','U17','U21')[j],-7,17.5),(('U6','U11','U16','U20')[j],-7,21),(('U8','U14','U19','U23')[j],0,37),('RN'+str([1,3,4,5][j]),0,44)]:
  put(r,x+dx,y)
 for m in range(2):
  n=j*2+m;gx=20+16*n-2.5
  for k,r in enumerate(['D'+str(6+n),'R'+str([33,34,42,43,51,52,58,59][n]),'R'+str([31,35,40,44,49,53,56,60][n])]):
   put(r,gx+[0,3.8,3.8][k],[10,9,12][k])
for r,x,y in [('U10',57,26),('U15',137,25),('U1',64,75),('U3',48,84),('U24',16,49),('U25',16,67),('U27',6.5,48),('U28',6.5,67),('D14',12,43),('D15',12,61),('C53',6,56),('C55',6,76),('U29',30,67),('U26',31,55),('Q1',19,87),('U2',39,78),('U4',34,87),('U34',141,84),('U35',124,82),('U36',110,79),('U33',101,89),('U31',106,69),('SW1',37,94),('SW2',151,92),('C48',19,52),('C49',19,70),('C32',55,20),('C36',138,19)]:put(r,x,y)
for j in range(4):
 put('C'+str([31,38,41,45][j]),28+32*j,31)
for j,x,y in [(17,55,76),(18,55,78.5),(19,61,66),(20,65,66),(21,60,84),(22,64,84),(10,73,73),(12,69,84),(14,55,73),(23,16,35),(1,40,82),(8,36,85)]:
 put('C'+str(j),x,y)
for j in range(1,24):
 r='C'+str(j)
 if r in refs and r not in pos:
  a=math.pi*2*j/23
  put(r,64+10*math.cos(a),75+10*math.sin(a))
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
  if 47<=num<=60:return (28,60)
  if num<46:return (80,40)
 return (103,71)
while len(pos)<len(refs):
 r=max((r for r in refs if r not in pos),key=lambda r:(any(members[n]&pos.keys() and len(members[n])<16 for n in nets[r].values()),max(size[r])))
 put(r,*target(r))
def mil(x):return round(x/mm,5)
def encode(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def write(i,d):
 lines[i]=lines[i].split('||')[0]+'||'+encode(d)+'|'
delta={}
for t,k,d,i in pcb:
 if t=='COMPONENT':
  x,y=pos[attrs[k]['Designator']]
  delta[k]=(mil(x)-d['x'],mil(-y)-d['y'])
  d.update(x=mil(x),y=mil(-y));write(i,d)
 if t=='POLY' and d['polyType']=='BOARD_OUTLINE':
  d.update(path=['R',0,0,mil(160),mil(110),0,0],width=mil(.1));write(i,d)
  outline=i
for t,k,d,i in pcb:
 if t=='ATTR' and d['x'] is not None:
  dx,dy=delta[d['parentId']]
  d.update(x=round(d['x']+dx,5),y=round(d['y']+dy,5));write(i,d)
# Closed internal board contours, verify as milled cutouts in EasyEDA.
ticket=max(json.loads(l.split('||')[0]).get('ticket',0) for l in lines if l.startswith('{"type"') and '||' in l)
for j,(x,y) in enumerate(holes,1):
 h=dict(type='POLY',ticket=ticket+j,id=f'b04403000000000{j}')
 d=dict(partitionId='',groupId=0,netName='',layerId=11,width=mil(.1),path=['CIRCLE',mil(x),mil(-y),mil(1.6)],locked=False,zIndex=-1,polyType='BOARD_OUTLINE')
 lines[outline]+='\n'+encode(h)+'||'+encode(d)+'|'
out='layout/DRIVER-placement.epro2'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as w:
 for f in z.namelist():w.writestr(f,'\n'.join(lines).encode() if f=='DRIVER.epru' else z.read(f))
with zipfile.ZipFile(out) as w:
 assert w.testzip() is None
 original=z.read('DRIVER.epru').split(b'\n')
 new=w.read('DRIVER.epru').split(b'\n')
 for typ in [b'PAD_NET',b'NET',b'PAD']:
  assert [l for l in original if l.startswith(b'{"type":"'+typ+b'"')]==[l for l in new if l.startswith(b'{"type":"'+typ+b'"')]
 found={}
 for l in new:
  if l.startswith(b'{"type":"COMPONENT"'):
   a,b=l.split(b'||',1);key=json.loads(a)['id']
   if key in delta:
    d=json.loads(b[:-1]);found[key]=(d['x']*mm,-d['y']*mm)
 assert len(found)==len(refs)==298
 assert all(math.dist(found[refs[r]],p)<1e-5 for r,p in pos.items())
print('Verified',len(found),'positions')
import csv
with open('layout/positions.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Ref','X_mm_right','Y_mm_down','side','angle'])
 for r,(x,y) in pos.items():w.writerow([r,round(x,4),round(y,4),'Top',0])
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1488" viewBox="0 0 160 124" font-family="DejaVu Sans,sans-serif" text-anchor="middle">','<rect width="160" height="124" fill="#101c2d"/>','<text x="80" y="4.7" font-size="3" fill="white">DRIVER   /   160 × 110 mm   ·   TOP   /   BỐ TRÍ THỬ</text>','<g transform="translate(0 7)">','<rect width="160" height="110" fill="#164641" stroke="#71baa7" stroke-width=".4"/>']
for x,y in holes:
 svg.append(f'<circle cx="{x}" cy="{y}" r="3.25" stroke="#ccc" stroke-width=".12" fill="none"/><circle cx="{x}" cy="{y}" r="1.6" fill="#101c2d"/>')
for r,(x,y) in pos.items():
 w,h=size[r]
 color='#ffbe73' if y<32 else '#9ad4ff' if r.startswith('CN') else '#c5acf9' if x<40 else '#b4ebd4'
 svg.append(f'<g transform="translate({x:.3f} {y:.3f})"><title>{r}</title><rect x="{-w:.3f}" y="{-h:.3f}" width="{2*w:.3f}" height="{2*h:.3f}" rx=".24" stroke="{color}" stroke-width=".1" fill="#122834"/>')
 for t,k,d,i in fp.get(r,[]):
  if t!='PAD':continue
  p=d['defaultPad'];a=p['width']*mm;b=p['height']*mm
  svg.append(f"""<rect transform="translate({d['centerX']*mm:.3f} {-d['centerY']*mm:.3f}) rotate({-d['padAngle']})" x="{-a/2:.3f}" y="{-b/2:.3f}" width="{a:.3f}" height="{b:.3f}" rx="{min(a,b)*.45 if p['padType']=='ELLIPSE' else 0:.2f}" fill="#d3ac63" opacity=".65"/>""")
 fs=min(2,1.2*h,2.8*w/len(r))
 svg.append(f'<text y="{fs*.35}" font-size="{fs}" fill="{color}" stroke="#10202c" stroke-width=".23" paint-order="stroke">{r}</text></g>')
svg.append('</g><text x="80" y="121.6" fill="white" font-size="2.1">Hình bao ước tính   ·   Chưa đi dây   ·   Chưa duyệt chế tạo</text></svg>')
open('layout/preview.svg','w').write('\n'.join(svg))
