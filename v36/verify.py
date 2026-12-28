"""Run with the same arguments as v3/audit.py."""
from audit import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
out=Path(sys.argv[1]).parent
version=Path(sys.argv[1]).stem.split('-')[1]
g,l,n,ids,P=geometry(True)
tree=STRtree(g)
for i,j in zip(*tree.query(g,predicate='dwithin',distance=.18)):
 if i<j and l[i]&l[j] and n[i]!=n[j]:assert g[i].distance(g[j])>=.17999
src=zipfile.ZipFile('v3/sync/MCU/DRIVER-V3.5-MCU.epro2').read('DRIVER.epru').decode().split('\n')
def same(lines):
 for s in lines:
  if s.startswith('{"type":"ATTR"') and '"key":"Designator"' in s:
   h,d=s.split('||',1);d=json.loads(d[:-1]);yield d['parentId'],d['value']
assert list(same(src))==list(same(raw))
assert src[:next(i for i,s in enumerate(src) if s.startswith('{"type":"DOCHEAD"') and '"docType":"PCB"' in s)]==raw[:next(i for i,s in enumerate(raw) if s.startswith('{"type":"DOCHEAD"') and '"docType":"PCB"' in s)]
def plane(net,k):return sh.union_all([s for s,b,m in zip(g,l,n) if b&k and m==net])
def pad(s):return g[ids.index(s)].centroid
def connected(poly,pts):
 return any(all(part.covers(pad(p)) for p in pts) for part in sh.get_parts(poly))
top=plane('+85V',1);bot=plane('+85V',2)
assert connected(bot,['U5.1','C25.1','C26.1'])
assert connected(top,['C26.1','Q2.2','Q4.2','Q6.2','Q8.2'])
assert not connected(top,['U5.1','Q2.2']) and not connected(top,['C25.1','Q2.2'])
assert not connected(bot,['U5.1','Q2.2'])
for plane0,pts in [(bot,[(7.8,19.5),(7.3,19.5),(3.2,23.6),(3.2,31.2),(7.1,35.1),(13.8,35.1),(14.9,34)]),(top,[(14.9,34),(12.7,31.8),(5.4,31.8),(3.2,29.6),(3.2,14),(13.9,3.3),(115,3.3)])]:
 assert plane0.covers(LineString(pts).buffer(1.995,quad_segs=32))
pairs=[(12,5,9),(27,27,11),(24,16,12),(14,6,14),(20,15,15),(18,7,24),(10,3,19),(11,4,18),(72,52,62),(69,50,63)]
high={}
with (out/'RC.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Net','R','C','U1','Layer','Pad center distance C to nearest U1 (mm)'])
 for a,b,p in pairs:
  net=n[ids.index(f'U1.{p}')];ps=[ids[i] for i in range(P) if n[i]==net]
  r,c=[next(s for s in ps if s.split('.')[0]==ref) for ref in (f'R{a}',f'C{b}')]
  chip=[s for s in ps if s.startswith('U1.')]
  assert all(l[ids.index(s)]==1 for s in [r,c,*chip])
  assert connected(plane(net,1),[r,c,*chip])
  dist=min(pad(c).distance(pad(s)) for s in chip)
  w.writerow([net,r,c,' '.join(chip),'Top',round(dist,2)])
  high[net]=['#0d9183','#b45026','#684eb8','#2767ab','#ad3e75'][len(high)%5]
print('Verified 10 filters on Top, separate supply layers, nominal 4 mm bus and unchanged schematic/designators.')
for font,suf in [('r',''),('b','-Bold')]:
 pdfmetrics.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+suf+'.ttf'))
c=Canvas(str(out/'Review.pdf'),pagesize=(1300,880),invariant=1)
def text(x,y,s,z=14,col='#142a40',mid=False):
 c.setFont('b',z);c.setFillColor(HexColor(col));(c.drawCentredString if mid else c.drawString)(x,880-y,str(s))
def draw(shape,col):
 c.setFillColor(HexColor(col));path=c.beginPath()
 for part in sh.get_parts(shape):
  if part.geom_type!='Polygon':continue
  for ring in [part.exterior,*part.interiors]:
   points=list(ring.coords);path.moveTo(X(points[0][0]),880-Y(points[0][1]))
   for a,b in points[1:]:path.lineTo(X(a),880-Y(b))
   path.close()
 c.drawPath(path,stroke=0,fill=1,fillMode=0)
def view(x,y,w,h,a,b,k,power):
 global X,Y
 X=lambda u:x+(u-a)*k
 Y=lambda v:y+(v-b)*k
 mask=box(a,b,a+w/k,b+h/k)
 draw(mask,'#eef3f6')
 for i in range(P):
  if l[i]& (3 if power else 1) and mask.intersects(g[i]):draw(g[i].intersection(mask),'#bbcbd4')
 if power:
  draw(bot.intersection(mask),'#2169aa')
  draw(max(sh.get_parts(top),key=lambda p:p.area).intersection(mask),'#ce5328')
  if a==0 and b==15:
   c.saveState();c.setStrokeColor(HexColor('#93dcff'));c.setDash(6,3);c.setLineWidth(2)
   route=[(7.8,19.5),(7.3,19.5),(3.2,23.6),(3.2,31.2),(7.1,35.1),(13.8,35.1),(14.9,34)]
   for (xx,yy),(u,v) in zip(route,route[1:]):c.line(X(xx),880-Y(yy),X(u),880-Y(v))
   c.restoreState()
 else:
  for net,col in high.items():draw(plane(net,1).intersection(mask),col)
 for i in range(P):
  x0,y0=g[i].centroid.coords[0]
  if not mask.covers(Point(x0,y0)):continue
  if (power and n[i]=='+85V') or (not power and n[i] in high and l[i]&1):
   c.setFillColor(HexColor('#ffffff'));c.circle(X(x0),880-Y(y0),3,stroke=0,fill=1)
 if power:
  for i in range(P,len(ids)):
   if n[i]=='+85V' and ids[i].startswith('VIA'):
    x0,y0=g[i].centroid.coords[0]
    if mask.covers(Point(x0,y0)):
     c.setFillColor(HexColor('#ffcf70'));c.circle(X(x0),880-Y(y0),.29*k,stroke=0,fill=1)
text(40,45,f'DRIVER   /   {version} MCU     •     150 × 90 mm     •     BẢN KIỂM TRA',17)
text(40,88,'Nguồn +85 V và vị trí bộ lọc tín hiệu quanh U1',30)
view(40,115,1220,150,0,0,9.6,True)
for x in [19,51,83,115]:text(X(x),Y(12.4),'Q'+str(2+(x-19)//16),15,mid=True)
text(40,306,'01    U5 → C25 → C26 → MOSFET',19)
text(543,306,'02    Điện trở → pad tín hiệu của tụ → U1',19)
view(40,327,465,440,0,15,15,True)
for p,s,dx,dy in [('U5.1','U5.1',52,4),('C25.1','C25.1',0,50),('C26.1','C26.1',65,5)]:
 x,y=pad(p).coords[0];text(X(x)+dx,Y(y)+dy,s,15,mid=True)
text(40,795,'Bottom   •   U5.1 qua C25.1 tới C26.1',15,'#2169aa')
text(40,820,'Top   •   Từ C26.1 lên bus chính 4 mm',15,'#ce5328')
view(543,327,717,440,49.8,53.5,24,False)
text(X(64),Y(57),'U1',19,mid=True)
for i,(r,cap,p) in enumerate(pairs):
 for name in ('R'+str(r),'C'+str(cap)):
  d=parts[name];x,y=d['x']*mm,-d['y']*mm
  text(X(x),Y(y)+4,name,12,mid=True)
text(543,795,'Top   •   10 cặp RC, chấm trắng là tâm pad tín hiệu.',15)
text(543,820,'Đã ẩn các đường khác. Hình chiếu từ trên, cùng hướng với PCB.',14)
text(40,858,'Đồ họa từ tệp xuất EasyEDA. Cần kiểm tra DRC và nhiệt trước khi sản xuất.',13,'#687889')
c.showPage();c.save()
