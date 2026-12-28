"""Read the actual exported project, including the device-defined test pads."""
from data import *
import shapely as sh
from shapely import Point,LineString,box,Polygon,STRtree
import sys
archive=zipfile.ZipFile(sys.argv[1] if len(sys.argv)>1 else 'v3/DRIVER-V3.1.epro2')
assert archive.testzip() is None
raw=archive.read('DRIVER.epru').decode().split('\n')
report='v3/connectivity.csv'
if len(sys.argv)>2:
 from pathlib import Path
 with open(sys.argv[2]) as f:
  mapping={r['Original']:r['Net'] for r in csv.DictReader(f)}
 report=Path(sys.argv[1]).with_name('connectivity.csv')
 for pins in nets.values():
  for pin,n in pins.items():pins[pin]=mapping.get(n,n)
 def expected(line):
  if not line.startswith(('{"type":"NET"','{"type":"PAD_NET"')):return line
  a,b=line.split('||',1)
  h=json.loads(a)
  def encode(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
  if h['type']=='NET':
   key,n=json.loads(h['id'])
   if n in mapping:
    h['id']=encode([key,mapping[n]])
    return encode(h)+'||'+b
  elif b.startswith('{'):
   d=json.loads(b[:-1])
   if d.get('padNet') in mapping:
    d['padNet']=mapping[d['padNet']]
    return a+'||'+encode(d)+'|'
  return line
 lines=list(map(expected,lines))
for typ in ('PAD_NET','NET','PAD'):
 def records(src):return [line for line in src if line.startswith('{"type":"'+typ+'"')]
 assert records(lines)==records(raw)
parts={};objects=[];kind=collections.Counter()
active=False
for line in raw:
 if line.startswith('{"type":"DOCHEAD"'):active='"docType":"PCB"' in line
 if not active or not line.startswith(('{"type":"COMPONENT"','{"type":"LINE"','{"type":"VIA"','{"type":"FILL"')):continue
 a,b=line.split('||',1);h=json.loads(a);d=json.loads(b[:-1]);t=h['type'];kind[t]+=1
 if t=='COMPONENT':
  parts[attrs[h['id']]['Designator']]=d
 else:objects.append((t,d))
assert parts.keys()==refs.keys()
def geometry(fill,shrink=0):
 shapes=[];layers=[];names=[];ids=[]
 def add(g,l,n,r):
  assert g.is_valid
  shapes.append(g.buffer(-shrink) if shrink else g);layers.append(l);names.append(n);ids.append(r)
 for r,c in parts.items():
  f=fp[r] if r in fp else docs[docs[attrs[refs[r]]['Device']][1][2]['attributes']['Footprint']]
  assert c['angle']%90==0 and (c['layerId']==1 or c['angle']==180)
  for t,k,d,i in f:
   if t!='PAD':continue
   dx,dy=d['centerX'],d['centerY']
   if c['layerId']==2:dy=-dy
   for _ in range(int(c['angle']/90)%4):dx,dy=-dy,dx
   x=(c['x']+dx)*mm
   y=-(c['y']+dy)*mm
   pad=d['defaultPad'];w=pad['width']*mm/2;h=pad['height']*mm/2
   if (d['padAngle']+c['angle'])%180:w,h=h,w
   if pad['padType']=='RECT':g=box(x-w,y-h,x+w,y+h)
   elif pad['padType']=='OVAL' and w!=h:
    a=w-min(w,h);b=h-min(w,h)
    g=LineString([(x-a,y-b),(x+a,y+b)]).buffer(min(w,h))
   else:g=sh.affinity.scale(Point(x,y).buffer(1),w,h)
   add(g,3 if d['layerId']==12 else c['layerId'],nets[r].get(d['num'],''),r+'.'+d['num'])
 count=len(shapes)
 for i,(t,d) in enumerate(objects):
  if t=='LINE':g=LineString([(d[p+'X']*mm,-d[p+'Y']*mm) for p in ('start','end')]).buffer(d['width']*mm/2)
  elif t=='VIA':g=Point(d['centerX']*mm,-d['centerY']*mm).buffer(d['diameter']*mm/2)
  elif fill:
   a=d['path'][0].copy();a.remove('L');g=Polygon([(x*mm,-y*mm) for x,y in zip(a[::2],a[1::2])])
  else:continue
  add(g,3 if t=='VIA' else d['layerId'],d['netName'],t+str(i))
 return shapes,layers,names,ids,count

def audit(fill,shrink=0):
 shapes,layers,names,ids,count=geometry(fill,shrink)
 parent=list(range(len(shapes)))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 shorts=[];near=[]
 for i,j in zip(*STRtree(shapes).query(shapes,predicate='dwithin',distance=.18)):
  if j<=i or not layers[i]&layers[j]:continue
  dist=shapes[i].distance(shapes[j])
  if names[i]==names[j]:
   if dist==0:parent[root(i)]=root(j)
  elif dist==0:shorts.append((ids[i],ids[j]))
  elif dist<.17999:near.append((ids[i],ids[j],dist))
 groups=collections.defaultdict(lambda:collections.defaultdict(list))
 for i in range(count):
  if names[i]:groups[names[i]][root(i)].append(ids[i])
 detached=[ids[i] for i in range(count,len(shapes)) if root(i) not in groups[names[i]]]
 opened={n:list(v.values()) for n,v in groups.items() if len(v)>1}
 print('fills',fill,'pads',count,'nets',len(groups),'open',len(opened),str(opened)[:220],'shorts',len(shorts),shorts[:3],'detached',len(detached),detached[:8],'under 0.18',len(near),near[:4])
 if fill and not shrink:
  with open(report,'w') as f:
   w=csv.writer(f,lineterminator='\n');w.writerow(['Net','Pads','Copper groups','References'])
   for n,v in sorted(groups.items()):w.writerow([n,sum(map(len,v.values())),len(v),' | '.join(' '.join(g) for g in v.values())])
 return not opened and not shorts and not detached and len(groups)==213
if __name__=='__main__':
 widths=[d['width']*mm for t,d in objects if t=='LINE']
 print(kind, min(widths),max(widths))
 assert all(.127<=w<=2.54 for w in widths)
 assert all([audit(False),audit(True),audit(False,.025)])
