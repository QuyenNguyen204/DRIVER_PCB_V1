"""Run from repository root with PYTHONPATH=v3 python v3/sync/restore.py."""
import copy
from data import *
from pathlib import Path
out=Path('v3/sync')
src=zipfile.ZipFile('v3/power/DRIVER-V3.4-TEST.epro2')
key='DRIVER.epru'
trial=src.read(key).decode().split('\n')
def split(raw):
 i=next(i for i,l in enumerate(raw) if l.startswith('{"type":"DOCHEAD"') and '"docType":"PCB"' in l)
 return raw[:i],raw[i:]
def parse(line):
 a,b=line.split('||',1)
 return json.loads(a),json.JSONDecoder().raw_decode(b)[0] if b.startswith('{') else {}
def fmt(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def line(h,d):return fmt(h)+'||'+fmt(d)+'|'
original,board=split(lines)
sch,routed=split(trial)
lookup={r['Original']:r['Net'] for r in csv.DictReader(open('v3/mcu/nets.csv'))}
assert len(set(lookup.values()))==len(lookup)
pins=list(csv.DictReader(open('v3/mcu/pins.csv')))
# Keep only signals from the MCU table, plus separate nets on the far side of CN7.
signals={r['V3.3'] for r in pins if r['Excel'] not in ('','NGUON','GND')}
keep={a:b for a,b in lookup.items() if b in signals or b.endswith('_CN7')}
assert len(keep)==54
def attributes(raw):
 return {h['id']:d for l in raw if l.startswith('{"type":"ATTR"') for h,d in [parse(l)]}
def sheets(raw):
 active=False
 for l in raw:
  if l.startswith('{"type":"DOCHEAD"'):active=parse(l)[1]["docType"]=="SCH_PAGE"
  if active:yield l
labels=attributes(sheets(sch))
components={k:d for t,k,d,i in pcb if t=='COMPONENT'}
def check_ids(s,b):
 groups=collections.defaultdict(dict)
 for d in attributes(sheets(s)).values():
  if d.get('key') in ('Unique ID','Designator'):groups[d['parentId']][d['key']]=d['value']
 pairs=collections.Counter((v['Designator'],v['Unique ID']) for v in groups.values() if v.get('Designator'))
 tags={d['parentId']:d['value'] for d in attributes(b).values() if d.get('key')=='Designator'}
 assert tags=={v:k for k,v in refs.items()}
 found={}
 for l in b:
  if not l.startswith('{"type":"COMPONENT"'):continue
  h,d=parse(l);cid=h['id']
  assert d['attrs']==components[cid]['attrs']
  found[tags[cid]]=d['attrs']['Unique ID']
 assert len(found)==len(pairs)==298 and set(found.items())==set(pairs)
 return pairs
expected=check_ids(original,board)
assert check_ids(sch,routed)==expected
with (out/'designators.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Designator','Unique ID','Schematic units','PCB ID'])
 for (ref,uid),qty in sorted(expected.items()):w.writerow([ref,uid,qty,refs[ref]])
def transform(b,m):
 result=[]
 for l in b:
  if l.startswith(('{"type":"NET"','{"type":"PAD_NET"','{"type":"LINE"','{"type":"FILL"','{"type":"VIA"')):
   h,d=parse(l)
   if h['type']=='NET':
    typ,n=json.loads(h['id'])
    if n in m:
     h['id']=fmt([typ,m[n]]);l=line(h,d)
   else:
    field='padNet' if h['type']=='PAD_NET' else 'netName'
    if d.get(field) in m:
     d[field]=m[d[field]];l=line(h,d)
  result.append(l)
 return result
base=transform(routed,{v:k for k,v in lookup.items()})
assert transform(base,lookup)==routed
for t in ('NET','PAD_NET'):
 def select(b):return [l for l in b if l.startswith('{"type":"'+t+'"')]
 assert select(base)==select(board)
for folder,m in [('MCU',keep),('Original',{})]:
 dest=out/folder;dest.mkdir(exist_ok=True)
 result=original.copy()
 counts=collections.Counter()
 for i,l in enumerate(original):
  if not l.startswith('{"type":"ATTR"'):continue
  h,d=parse(l)
  if h["id"] not in labels:continue
  new=labels[h['id']]
  if d.get('key')=='Name' and d['value'] in m:
   value=m[d['value']]
  elif d.get('key')=='NET' and not d['value'] and new['value'] in m.values():
   value=new['value']
  else:continue
  assert value==new['value']
  d['value']=value;counts[value]+=1
  result[i]=line(h,d)
 assert counts=={v:1 if k.startswith('$') else 2 for k,v in m.items()}
 with (dest/'nets.csv').open('w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['Original','Net']);w.writerows(sorted(m.items()))
 target=dest/('DRIVER-V3.5-'+folder+'.epro2')
 payload='\n'.join(result+transform(base,m)).encode()
 with zipfile.ZipFile(target,'w') as dst:
  for item in z.infolist():dst.writestr(copy.copy(item),payload if item.filename==key else z.read(item))
 with zipfile.ZipFile(target) as dst:
  assert dst.testzip() is None
  s,b=split(dst.read(key).decode().split('\n'))
  assert check_ids(s,b)==expected and transform(b,{v:k for k,v in m.items()})==base
  assert s==result and (m or s==original)
  for p in pins:
   n=nets['U1'].get(p['U1'],'')
   if m:assert m.get(n,n)==(p['V3.3'] if p['V3.3'] in signals else n)
 print(target,len(m),sum(counts.values()),len(expected))
