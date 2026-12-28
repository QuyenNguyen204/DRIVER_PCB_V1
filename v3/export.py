from check import *
import sys
num=3
fills=json.load(open("v3/copper.json"))
def mil(x):return round(x/mm,5)
def encode(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def write(i,d):
 lines[i]=lines[i].split('||')[0]+'||'+encode(d)+'|'
delta={}
for t,k,d,i in pcb:
 if t=='COMPONENT':
  x,y=pos[attrs[k]['Designator']]
  delta[k]=(mil(x)-d['x'],mil(-y)-d['y'])
  d.update(x=mil(x),y=mil(-y),angle=180 if attrs[k]['Designator'] in bottom else 0,layerId=2 if attrs[k]['Designator'] in bottom else 1);write(i,d)
 if t=='POLY' and d['polyType']=='BOARD_OUTLINE':
  d.update(path=['R',0,0,mil(150),mil(90),0,0],width=mil(.1));write(i,d)
  outline=i
for t,k,d,i in pcb:
 if t=='ATTR' and d['x'] is not None:
  if attrs[d['parentId']]['Designator'] in bottom:
   d.update(layerId=4,mirror=True)
   x,y=pos[attrs[d['parentId']]['Designator']]
   d.update(x=mil(x-1.3),y=mil(-y-1.8),fontSize=32)
   write(i,d);continue
  dx,dy=delta[d['parentId']]
  d.update(x=round(d['x']+dx,5),y=round(d['y']+dy,5));write(i,d)
# Closed internal board contours, verify as milled cutouts in EasyEDA.
ticket=max(json.loads(l.split('||')[0]).get('ticket',0) for l in lines if l.startswith('{"type"') and '||' in l)
for j,(x,y) in enumerate(holes,1):
 h=dict(type='POLY',ticket=ticket+j,id=f'b04403000000000{j}')
 d=dict(partitionId='',groupId=0,netName='',layerId=11,width=mil(.1),path=['CIRCLE',mil(x),mil(-y),mil(1.6)],locked=False,zIndex=-1,polyType='BOARD_OUTLINE')
 lines[outline]+='\n'+encode(h)+'||'+encode(d)+'|'
def physical_routes():
 # The project permits 5–100 mil tracks. Preserve the wider copper as a
 # same-net solid area, inset 3 µm to account for the 0.2 mil fill stroke.
 for t,n,l,w,x,y,a,b in routes(num):
  if t=='L':
   if w>2.54:
    area=LineString([(x,y),(a,b)]).buffer(w/2-.003,quad_segs=32)
    fills.append((n,l,list(area.exterior.coords)))
    w=2.50
   assert .127<=w<=2.54
  yield t,n,l,w,x,y,a,b

physical=list(physical_routes())
for j,(t,n,l,w,x,y,a,b) in enumerate(physical,10):
 h=dict(type='VIA' if t=='V' else 'LINE',ticket=ticket+j,id=f'c2{num:02x}{j:012x}')
 d=dict(partitionId='',groupId=0,netName=n,locked=False,zIndex=-1,specialColor=None)
 if t=='V':
  d.update(centerX=mil(x),centerY=mil(-y),viaDiameter=mil(w),diameter=mil(w),holeDiameter=mil(w/2),innerDiameter=mil(w/2),viaInnerDiameter=mil(w/2),viaType='NORMAL',startLayer=1,endLayer=2,topSolderExpansion=None,bottomSolderExpansion=None)
 else:d.update(layerId=l,startX=mil(x),startY=mil(-y),endX=mil(a),endY=mil(-b),width=mil(w))
 lines[outline]+='\n'+encode(h)+'||'+encode(d)+'|'
for m,(n,l,coords) in enumerate(fills,1):
 h=dict(type='FILL',ticket=ticket+j+m,id=f'f303{m:012x}')
 path=[mil(coords[0][0]),mil(-coords[0][1]),'L']
 for x,y in coords[1:]:path.extend([mil(x),mil(-y)])
 d=dict(partitionId='',groupId=0,netName=n,layerId=l,width=0.2,fillStyle='SOLID',path=[path],locked=False,zIndex=-1,isBridgingCopper=False,networkList=[],refs=[])
 lines[outline]+='\n'+encode(h)+'||'+encode(d)+'|'
out='v3/DRIVER-V3.1.epro2' 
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
 elements=[json.loads(l.split(b'||')[1][:-1]) for l in new if l.startswith((b'{"type":"VIA"',b'{"type":"LINE"')) and f'"id":"c2{num:02x}000000'.encode() in l]
 assert len(elements)==len(list(routes(num)))
print(num,len(elements))
for layer in (1,2):
 side='Top' if layer==1 else 'Bottom'
 svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1800" height="1212" viewBox="0 -6 150 101" font-family="DejaVu Sans,sans-serif" text-anchor="middle">','<rect y="-6" width="150" height="101" fill="#0e1b2e"/>',f'<text x="75" y="-2" fill="white" font-size="2.6">DRIVER   /   V3.1   ·   {side}   ·   150 × 90 mm   ·   Nhìn từ trên</text>','<rect width="150" height="90" fill="#112f36" stroke="#74baa2" stroke-width=".24"/>']
 for x,y in holes:svg.append(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#010c11" stroke="#76acb7" stroke-width=".12"/>')
 for n,l,coords in fills:
  if l==layer:
   points=' '.join(f'{x:.4f},{y:.4f}' for x,y in coords)
   color='#ff735d' if n=='+85V' else '#7fb0bb' if n=='GND' else '#ffbc50'
   svg.append(f'<polygon fill="{color}" opacity=".8" points="{points}"><title>{n}</title></polygon>')
 for t,n,l,w,x,y,a,b in physical:
  if not l&layer:continue
  color='#ff735d' if n=='+85V' else '#ffbc50' if n in hv else '#7fb0bb' if n=='GND' else '#ad96fa' if n.startswith('+') else '#59c997' if layer==1 else '#52bbf3'
  if t=='L':svg.append(f'<path d="M{x} {y}L{a} {b}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"><title>{n} · {w} mm</title></path>')
  else:svg.append(f'<circle cx="{x}" cy="{y}" r=".26" fill="#101e28" stroke="#f0d687" stroke-width=".17"/>')
 for n,r,x,y,w,h,l in pads:
  if l&layer:svg.append(f'<rect x="{x-w/2:.3f}" y="{y-h/2:.3f}" width="{w:.3f}" height="{h:.3f}" fill="#fae2af" stroke="#523b28" stroke-width=".05"><title>{r} {n}</title></rect>')
 for r,(x,y) in pos.items():
  if (r in bottom)!=(layer==2):continue
  w,h=size[r]
  fs=min(1.55,2.9*w/len(r))
  svg.append(f'<text x="{x:.2f}" y="{y+.35*fs:.2f}" font-size="{fs:.2f}" fill="white" stroke="#0e1b2e" stroke-width=".32" paint-order="stroke">{r}</text>')
 svg.append('<text x="75" y="93.4" fill="white" font-size="1.95">Đỏ +85 V  ·  Cam pha  ·  Xám GND  ·  Tím nguồn phụ  ·  Chờ DRC EasyEDA</text></svg>')
 open(f'v3/{side}.svg','w').write('\n'.join(svg))
