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
