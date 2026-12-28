from data import *
import re
def attributes(f):
 a=collections.defaultdict(dict)
 for t,k,d,i in f:
  if t=='ATTR':a[d['parentId']][d['key']]=d['value']
 return a
pin={};wire=collections.defaultdict(list);labels=[];matches=collections.defaultdict(list)
for f in docs.values():
 if f[0][2]['docType']!='SCH_PAGE':continue
 att=attributes(f)
 def pt(x,y):return round(x,1),round(y,1)
 points=collections.defaultdict(list)
 for t,k,d,i in f:
  if t!='COMPONENT':continue
  r=att[k].get('Designator')
  if not r:
   if (att[k].get('Name') or '').isdigit():labels.append((att[k]['Name'],i,k))
   continue
  sym=docs[att[k]['Symbol']];sa=attributes(sym)
  for typ,key,p,j in sym:
   if typ!='PIN' or p['partId']!=d['partId']:continue
   pn=sa[key]['Pin Number'];name=sa[key]['Pin Name']
   x,y=p['x'],p['y'];ang=-math.radians(d['rotation'])
   if d["isMirror"]:x=-x;ang=-ang
   pos0=pt(d['x']+x*math.cos(ang)-y*math.sin(ang),d['y']+x*math.sin(ang)+y*math.cos(ang))
   n=nets[r].get(pn)
   if n:
    points[pos0].append(n);pin[r,pn]=name;matches[n].append((r,pn,name))
 for t,k,d,i in f:
  if t=='LINE' and d:
   for side in ['start','end']:
    p=pt(d[side+'X'],d[side+'Y'])
    wire[d['lineGroup']].extend(points[p])

# Prefer an input over an output on the same wire. Pin numbers distinguish
# repeated names, e.g. two independent channels of the optocoupler.
from pathlib import Path
import hashlib
out=Path('v3/named')
def rank(item):
 r,p,s=item
 if r.startswith('Q') and s=='G':return 0
 if r.startswith('U') and re.fullmatch(r'IN.*|[1-6]A[0-3]?|RIN[12]|IpkSense|VB',s):return 1
 if r.startswith('U') and not s.isdigit():return 2
 if r.startswith(('CN','D','LED','TH')):return 3
 if r.startswith('U'):return 4
 return 5

def destination(v):
 r,p,s=min(v,key=rank)
 inputs=sorted(a for b,c,a in v if b==r and a in ('1A','3A'))
 if len(inputs)==2:s='_'.join(inputs)
 s={'G':'GATE','A':'ANODE','#XRS':'XRS_N','#TRST':'TRST_N',
    'ComparatorInvertingInput':'COMP_IN_MINUS','SwitchEmitter':'SW_EMITTER',
    'TimingCapacitor':'TIMING_CAP','IpkSense':'IPK_SENSE'}.get(s,s)
 s=s.upper().replace('+','_PLUS').replace('-','_MINUS').replace('/','_').replace(' ','')
 if s.isdigit():s='PIN'+p
 if r=='U34' or s=='VDD':s+='_P'+p
 return r+'_'+s,r+'.'+p

mapping={}
with (out/'nets.csv').open('w',newline='') as file:
 writer=csv.writer(file,lineterminator='\n')
 writer.writerow(['Original','Net','Reference pin','Connected pins'])
 for n,v in sorted(matches.items()):
  if not (n.startswith('$') or n.isdigit()):continue
  mapping[n],ref=destination(v)
  writer.writerow([n,mapping[n],ref,' '.join(r+'.'+p for r,p,s in v)])
assert len(set(mapping.get(n,n).upper() for n in matches))==len(matches)==213
assert all(len(set(v))<=1 for v in wire.values())
groups={k:v[0] for k,v in wire.items() if v and v[0].startswith('$')}
assert collections.Counter(groups.values())==collections.Counter(n for n in mapping if n.startswith('$'))
ports={k:n for n,i,k in labels if n in mapping}
assert collections.Counter(ports.values())=={n:2 for n in mapping if n.isdigit()}

def encode(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':'))
def records(raw):
 for line in raw:
  if '||' not in line:yield {},{};continue
  a,b=line.rstrip().split('||',1)
  yield json.loads(a),json.JSONDecoder().raw_decode(b)[0] if b.startswith('{') else {}
src=zipfile.ZipFile('v3/DRIVER-V3.1.epro2')
raw=src.read('DRIVER.epru').decode().split('\n')
rows=list(records(raw))
ticket=max(h.get('ticket',0) for h,d in rows)
needed=set(groups)-{d['parentId'] for h,d in rows if h.get('type')=='ATTR' and d.get('key')=='NET'}
assert len(needed)==4
template=next(d for h,d in rows if d.get('key')=='NET' and d.get('parentId') in groups)
result=[];seen=set();counts=collections.Counter()
def rename_board(h,d,m):
 t=h['type']
 if t=='NET':
  key,n=json.loads(h['id'])
  if n in m:h['id']=encode([key,m[n]]);return True
 field={'PAD_NET':'padNet','LINE':'netName','VIA':'netName','FILL':'netName'}.get(t)
 if field and d.get(field) in m:d[field]=m[d[field]];return True
 return False
for line,(header,body) in zip(raw,rows):
 h=header.copy();d=body.copy();t=h.get('type')
 if t=='DOCHEAD':active=d['docType']
 if active=='PCB' and t and rename_board(h,d,mapping):counts[t]+=1
 if active=='SCH_PAGE':
  parent=d.get('parentId')
  if t=='ATTR' and d['key']=='NET' and parent in groups:
   assert not d['value']
   d.update(value=mapping[groups[parent]],valueVisible=False);seen.add(parent)
  if t=='ATTR' and d['key']=='Name' and parent in ports:
   assert d['value']==ports[parent]
   d.update(value=mapping[ports[parent]]);seen.add(parent)
  if t=='LINE' and d.get('lineGroup') in needed:
   k=d['lineGroup'];needed.remove(k);seen.add(k);ticket+=1
   new_id=hashlib.sha256(('driver-net-'+k).encode()).hexdigest()[:16]
   attr=dict(template,parentId=k,x=d['startX'],y=d['startY'],value=mapping[groups[k]],valueVisible=False)
   result.append(encode(dict(type='ATTR',ticket=ticket,id=new_id))+'||'+encode(attr)+'|')
 result.append(line if (h,d)==(header,body) else encode(h)+'||'+encode(d)+'|')
assert seen==set(groups)|set(ports)
target=out/'DRIVER-V3.2.epro2'
with zipfile.ZipFile(target,'w') as dst:
 for item in src.infolist():
  dst.writestr(item,'\n'.join(result).encode() if item.filename=='DRIVER.epru' else src.read(item))
# Reverse the serialized PCB names and compare every record, including geometry.
def board(rows,reverse):
 active=None
 for h,d in rows:
  if h.get('type')=='DOCHEAD':active=d['docType']
  if active=='PCB' and h:
   rename_board(h,d,reverse)
   yield h,d
with zipfile.ZipFile(target) as dst:
 assert dst.testzip() is None
 check=list(records(dst.read('DRIVER.epru').decode().split('\n')))
 assert list(board(rows,{}))==list(board(check,{v:k for k,v in mapping.items()}))
 names={(d['parentId'],d['key']):d['value'] for h,d in check if h.get('type')=='ATTR'}
 for k,n in groups.items():assert names[k,'NET']==mapping[n]
 for k,n in ports.items():assert names[k,'Name']==mapping[n]
 assert counts['NET']==len(mapping)
 print(counts,len(groups),len(ports))
