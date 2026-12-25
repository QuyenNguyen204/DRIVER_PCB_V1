"""Correct V2.2 bottom resistor orientation without regenerating any tracks."""
from data import *
import re,sys
from shapely import box,LineString
source=zipfile.ZipFile('v2/DRIVER-V2-2.epro2')
dst='v2/DRIVER-V2-2-padfix.epro2'
raw=source.read('DRIVER.epru').decode().split('\n')
changed={}
for idx,line in enumerate(raw):
 if not line.startswith('{"type":"COMPONENT"'):continue
 a,b=line.split('||',1)
 k=json.loads(a)['id']
 if k not in attrs:continue
 r=attrs[k].get('Designator')
 if r not in bottom:continue
 d=json.loads(b[:-1])
 assert d['layerId']==2 and d['angle']==0
 land=[p for t,_,p,_ in fp[r] if t=='PAD']
 assert len(land)==2 and all(p['centerY']==0 for p in land)
 assert land[0]['centerX']==-land[1]['centerX']
 raw[idx]=a+'||'+b.replace('"angle":0,','"angle":180,',1)
 changed[r]=idx
assert set(changed)==bottom
with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as out:
 for f in source.namelist():
  out.writestr(f,'\n'.join(raw).encode() if f=='DRIVER.epru' else source.read(f))
with zipfile.ZipFile(dst) as out:
 assert out.testzip() is None
 original=source.read('DRIVER.epru').decode().split('\n')
 final=out.read('DRIVER.epru').decode().split('\n')
 assert len(original)==len(final)
 assert {i for i,(a,b) in enumerate(zip(original,final)) if a!=b}==set(changed.values())
 for i in changed.values():assert final[i].replace('"angle":180,','"angle":0,',1)==original[i]
if len(sys.argv)<2:sys.exit()
tracks=[]
for line in final:
 if not line.startswith('{"type":"LINE"') or '"id":"c202000000' not in line:continue
 d=json.loads(line.split('||')[1][:-1])
 tracks.append((d['netName'],d['layerId'],LineString([(d[p+'X']*mm,-d[p+'Y']*mm) for p in ('start','end')]),d['width']*mm/2))
rows=[]
for f in sys.argv[1:]:
 for id,n,e,p,r,num,g in re.findall(r'(\d+)\s+Clearance Error\s+SMD Pad to Track\s+copperThickness1oz\s+Track \((.*?)\): e(\d+)\s+SMD Pad \((.*?)\): (\w+)_(\d+)\s+Bottom Layer\s+Object 1 to object 2 distance is ([.\d]+)mm',open(f).read()):
  assert r in bottom and nets[r][num]==p and n!=p
  t,l,line,rad=tracks[int(e)]
  assert t==n and l==2,(id,t,n)
  d=json.loads(final[changed[r]].split('||')[1][:-1])
  pad=next(a for typ,_,a,_ in fp[r] if typ=='PAD' and a['num']==num)
  w,h=[pad['defaultPad'][k]*mm/2 for k in ('width','height')]
  def gap(angle):
   x=(d['x']+math.cos(math.radians(angle))*pad['centerX'])*mm;y=-d['y']*mm
   return max(0,line.distance(box(x-w,y-h,x+w,y+h))-rad)
  rows.append([int(id),r,num,p,n,e,g,round(gap(0),4),round(gap(d['angle']),4)])
last=max(a[0] for a in rows)
assert last in (400,489) and sorted(a[0] for a in rows)==list(range(302,last+1))
print(len(rows),len(set(a[1] for a in rows)),min(a[-1] for a in rows),max(abs(float(a[-3])-a[-2]) for a in rows))
with open(f'v2/drc302-{last}.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Error','Component','Pin','PadNet','TrackNet','TrackID','EasyEDA_mm','OriginalModel_mm','CorrectedModel_mm']);w.writerows(sorted(rows))
assert all(abs(float(a[-3])-a[-2])<=.001 and a[-1]>=.152 for a in rows)
