"""Check pad and silkscreen envelopes from serialized EasyEDA coordinates."""
from audit import *
from pathlib import Path
from shapely import affinity
import csv
out=Path('v37')
def envelope(r,component):
    shapes=[]
    for typ,_,d,_ in fp.get(r,[]):
        if typ=='PAD':
            w,h=[d['defaultPad'][key]/2 for key in ('width','height')]
            if d['padAngle']%180:w,h=h,w
            x,y=d['centerX'],d['centerY']
            shapes.append(box(x-w,y-h,x+w,y+h))
        if typ=='POLY' and d['layerId'] in (3,48):
            p=d['path']
            if p[0]=='R':shape=box(p[1],p[2]-p[4],p[1]+p[3],p[2])
            elif p[0]=='CIRCLE':shape=Point(*p[1:3]).buffer(p[3])
            elif len(p)>4 and p[2]=='L':
                pts=[p[:2]]
                for i in range(3,len(p)-1,2):
                    if type(p[i])==str or type(p[i+1])==str:break
                    pts.append(p[i:i+2])
                if len(pts)<2:continue
                shape=LineString(pts)
            else:continue
            shapes.append(shape.buffer(d['width']/2))
    if not shapes:return box(-.762,-.762,.762,.762)
    shape=affinity.rotate(sh.union_all(shapes),component['angle'],origin=(0,0))
    return affinity.scale(shape.envelope,xfact=mm,yfact=-mm,origin=(0,0))
def place(r,component):
    return affinity.translate(envelope(r,component),component['x']*mm,-component['y']*mm)
old={}
for row in zipfile.ZipFile('v36/DRIVER-V3.6-MCU.epro2').read('DRIVER.epru').decode().splitlines():
    if not row.startswith('{"type":"COMPONENT"'):continue
    a,b=row.split('||',1);k=json.loads(a)['id']
    if k in refs.values():old[attrs[k]['Designator']]=json.loads(b[:-1])
assert old.keys()==parts.keys()
moved={r for r in parts if parts[r]!=old[r]}
assert moved=={'C2','D4','P1'}
before,after=[{r:place(r,c) for r,c in lib.items() if c['layerId']==1} for lib in (old,parts)]
with (out/'device-gaps.csv').open('w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['A','B','V3.6 mm','V3.7 mm'])
    for r in sorted(moved):
        for q in sorted(after):
            if q==r or (q in moved and q<r):continue
            a=before[r].distance(before[q]);b=after[r].distance(after[q])
            if min(a,b)<1.5:
                writer.writerow([r,q,round(a,4),round(b,4)])
                print(r,q,round(a,4),round(b,4))
            assert b>=.10,(r,q,b)
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
c=Canvas('v37/Clearance.pdf',pagesize=(960,780),invariant=1)
def label(x,y,s,z=14,color='#20344b'):
    c.setFillColor(HexColor(color));c.setFont('DV',z)
    c.drawCentredString(x,780-y,s)
label(480,42,'DRIVER  •  Khoảng cách giữa các linh kiện mặt Top',24)
label(480,71,'Đường bao gồm pad, nét in và biên linh kiện. Ngưỡng EasyEDA là 0,10 mm.',14)
for col,layout in enumerate([before,after]):
    cx=250+col*460
    color=['#bd4126','#087564'][col]
    label(cx,111,['V3.6    /    Trước','V3.7    /    Sau'][col],18,color)
    for cy,x,y,k,items in [(262,73,65.8,43,['D4','RA2','C2','D3','D5']),(571,76.6,51.7,32,['P1','D1','R47','TP9','R18'])]:
        width,height=430,260
        bounds=box(x-width/2/k,y-height/2/k,x+width/2/k,y+height/2/k)
        c.setFillColor(HexColor('#eef3f8'));c.rect(cx-width/2,780-cy-height/2,width,height,stroke=0,fill=1)
        for r in items:
            clipped=layout[r].intersection(bounds)
            if clipped.is_empty:continue
            a,b,d,e=clipped.bounds
            c.setFillColor(HexColor(color if r in items[:2] else '#8596a8'))
            c.rect(cx+(a-x)*k,780-cy-(e-y)*k,(d-a)*k,(e-b)*k,fill=1,stroke=0)
            if (e-b)*k>18 and (d-a)*k>38:label(cx+((a+d)/2-x)*k,cy+((b+e)/2-y)*k+5,r,14,'#ffffff')
        gap=layout[items[0]].distance(layout[items[1]])
        label(cx,cy+155,(' – '.join(items[:2])+f'    {gap:.3f} mm').replace('.',','),17,color)
label(480,762,'Ước tính hình học từ project. Cần chạy DRC trong EasyEDA Pro để xác nhận.',13)
c.showPage();c.save()
