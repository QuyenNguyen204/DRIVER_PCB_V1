"""Apply a 1.3 mm X offset to R16 and its local fanout on top of the pad fix."""
from data import *
from pathlib import Path
base='v2/DRIVER-V2-2-padfix.epro2'
target='v2/DRIVER-V2-2-repair490.epro2'
source=zipfile.ZipFile(base)
raw=source.read('DRIVER.epru').decode().split('\n')
moves={835:['startX'],1243:['endX'],1244:['startX','endX'],1452:['endX'],1453:['startX','endX']}
seen=set()
for idx,line in enumerate(raw):
 if not line.startswith(('{"type":"COMPONENT"','{"type":"ATTR"','{"type":"LINE"')):continue
 a,b=line.split('||',1)
 h=json.loads(a);k=h.get('id','')
 fields=[]
 if k.startswith('c202000000') and h['type']=='LINE':
  j=int(k[4:],16)-10
  if j not in moves:continue
  d=json.loads(b[:-1]);assert d['layerId']==1 and d['netName']==('$1N313' if j<=1244 else '$1N739')
  seen.add(j);fields=moves[j]
 elif refs['R16'] in line and b.startswith('{'):
  d=json.loads(b[:-1])
  if k==refs['R16'] or d.get('parentId')==refs['R16'] and d.get('x')!=None:fields=['x']
 if fields:
  for field in fields:d[field]=round(d[field]+1.3/mm,5)
  raw[idx]=a+'||'+json.dumps(d,separators=(',',':'),ensure_ascii=False)+'|'
assert seen==moves.keys()
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as out:
 for f in source.namelist():out.writestr(f,'\n'.join(raw).encode() if f=='DRIVER.epru' else source.read(f))
with zipfile.ZipFile(target) as out:
 assert out.testzip() is None
 changes=collections.Counter()
 for old,new in zip(source.read('DRIVER.epru').split(b'\n'),out.read('DRIVER.epru').split(b'\n'),strict=True):
  if old!=new:
   h,d=new.split(b'||',1);obj=json.loads(d[:-1]);changes[json.loads(h)['type']]+=1
   if json.loads(h)['type']=='COMPONENT':assert abs(obj['x']*mm-36.8)<.0001
 print(changes)
 assert changes=={'COMPONENT':1,'LINE':5,'ATTR':1}
