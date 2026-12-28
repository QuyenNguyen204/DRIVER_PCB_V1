"""Run with PYTHONPATH=v3 python v3/power/review.py v3/mcu/DRIVER-V3.3.epro2 v3/mcu/nets.csv"""
from audit import *
from pathlib import Path
out=Path('v3/power')
shapes,layers,names,ids,count=geometry(True)
power=['+85V','GND','U9_VS','U10_IN_PLUS','U10_IN_MINUS','PM_B+','U15_IN_PLUS','PM_B-']
def copper(n,l):
 return sh.union_all([g for g,k,name in zip(shapes,layers,names) if k&l and name==n])
def width(amps,rise):
 return (amps/(.048*rise**.44))**(1/.725)*.0254**2/.035
for amps in (15,30):
 print(amps,[round(width(amps,t),2) for t in (10,20,30)])
# Each cut crosses the whole board. Summing both layers gives an optimistic
# upper bound on available metal, even counting pads as solid and ignoring holes.
cuts=[('+85V','x',10,17,30),('+85V','x',32,48,30),('+85V','x',54,80,15),
 ('GND','x',39,65,15),('U9_VS','x',38,70,15),('U10_IN_MINUS','x',50,70,15),
 ('PM_B+','y',11,22,15),('PM_B-','x',80,108,15),('U15_IN_PLUS','y',12,25,15)]
def measure(file):
 with (out/file).open('w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['Net','Axis','From_mm','To_mm','Cut_mm','Top_mm','Bottom_mm','Sum_mm','Scenario_A','IPC2221_single_20C_mm'])
  for n,axis,start,end,amps in cuts:
   planes=[copper(n,l) for l in (1,2)]
   def sample(x):
    cut=LineString([(x,0),(x,90)] if axis=='x' else [(0,x),(150,x)])
    a,b=[g.intersection(cut).length for g in planes]
    return round(a+b,3),x,round(a,3),round(b,3)
   total,x,a,b=min(sample(i/10) for i in range(start*10,end*10+1))
   print(n,axis,x,a,b)
   w.writerow([n,axis,start,end,x,a,b,total,amps,round(width(amps,20),2)])
measure('V3.3.csv')

# Test local reinforcement without changing footprints, tracks or the BOM.
# Keep all new metal away from the isolation strips and mounting hardware.
def simple(g,depth=0):
 for p in sh.get_parts(g):
  if p.geom_type!='Polygon' or p.area<1 or depth>16:continue
  if not p.interiors:
   yield p
   continue
  a,b,c,d=p.interiors[0].bounds
  for mask in (box(0,0,(a+c)/2,90),box((a+c)/2,0,150,90)):
   yield from simple(mask.intersection(p),depth+1)
def encode(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def mil(x):return round(x/mm,5)
ticket=max(json.loads(r.split('||')[0]).get('ticket',0) for r in raw if r.startswith('{"type"'))
extra=[]
for n in power:
 for l in (1,2):
  seed=sh.union_all([g for g,k,name,r in zip(shapes,layers,names,ids)
    if name==n and k&l and g.bounds[3]<37 and
    (r.startswith('LINE') and objects[int(r[4:])][1]['width']*mm>=.74 or
     r.startswith(('U5.','Q2.','Q3.','Q4.','Q5.','Q6.','Q7.','Q8.','Q9.','CN5.','C25.','C26.','C29.')))])
  if seed.is_empty:continue
  allowed=seed.buffer(6 if n in power[:2] else 3.5).intersection(box(1.1,1.1,148.9,35))
  obstacles=[Point(x,y).buffer(3.5) for x,y in holes]+[box(x-2.8,23,x+2.8,26) for x in (46.5,110.5)]
  idx=STRtree(shapes).query(allowed,predicate='dwithin',distance=1.6)
  limits=[]
  for j in idx:
   if not layers[j]&l or names[j]==n:continue
   gap=1.25 if j<count else .8
   limits.append((shapes[j],gap))
   obstacles.append(shapes[j].buffer(gap+.09,quad_segs=8))
  free=allowed.difference(sh.union_all(obstacles)).buffer(-.38,quad_segs=5).buffer(.38,quad_segs=5).simplify(.02)
  existing=copper(n,l)
  for p in simple(free):
   if p.intersection(seed).area<.55 or p.difference(existing).area<1:continue
   assert p.is_valid and all(p.distance(g)>gap+.005 for g,gap in limits)
   coords=list(p.exterior.coords)
   path=[mil(coords[0][0]),mil(-coords[0][1]),'L']
   for x,y in coords[1:]:path.extend([mil(x),mil(-y)])
   head=dict(type='FILL',ticket=ticket+len(extra)+1,id=f'f304{len(extra):012x}')
   body=dict(next(d for t,d in objects if t=='FILL'),netName=n,layerId=l,path=[path])
   extra.append(encode(head)+'||'+encode(body)+'|')
   shapes.append(p);names.append(n);layers.append(l);ids.append('extra')
print('Added',len(extra))
measure('trial.csv')
i=max(i for i,row in enumerate(raw) if row.startswith('{"type":"FILL"') and 'f303000000' in row)
result=raw[:i+1]+extra+raw[i+1:]
with zipfile.ZipFile(out/'DRIVER-V3.4-TEST.epro2','w') as dest:
 for item in archive.infolist():
  dest.writestr(item,'\n'.join(result).encode() if item.filename=='DRIVER.epru' else archive.read(item))
