import sys
sys.argv=['plot','v38/DRIVER-V3.8-MCU.epro2','v3/sync/MCU/nets.csv']
from audit import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
g,l,n,ids,P=geometry(True)
for font,suf in [('r',''),('b','-Bold')]:
 pdfmetrics.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+suf+'.ttf'))
c=Canvas('v38/GND.pdf',pagesize=(1280,880),invariant=1)
for k in [1,2]:
 def label(x,y,s,size=14,color='#183042'):
  c.setFillColor(HexColor(color));c.setFont('b',size);c.drawString(x,y,s)
 label(40,824,'DRIVER   /   V3.8 MCU      •      GND   /   '+('Top' if k==1 else 'Bottom nhìn xuyên từ trên'),25)
 label(40,790,'Đồng GND',16,'#008976')
 label(210,790,'+85 V',16,'#CA4A18')
 label(340,790,'Các net khác',16,'#637089')
 label(920,790,'150 × 90 mm     /     Bản kiểm tra',15)
 for group,col in [(0,'#64748b'),(1,'#008976'),(2,'#dc521c')]:
  c.setFillColor(HexColor(col))
  for a,b,m in zip(g,l,n):
   if not b&k or (1 if m=='GND' else 2 if m=='+85V' else 0)!=group:continue
   p=c.beginPath()
   for j,(x,y) in enumerate(a.exterior.coords):
    (p.moveTo if not j else p.lineTo)(40+x*8,770-y*8)
   p.close();c.drawPath(p,stroke=0,fill=1)
 c.setFillColorRGB(1,1,1)
 for i in range(P,len(g)):
  if l[i]==3:
   q=g[i].centroid;c.circle(40+q.x*8,770-q.y*8,objects[i-P][1]['holeDiameter']*mm*4,stroke=0,fill=1)
 label(40,20,'Vùng đồng cố định. Điểm nối hai vùng GND ở C24 trên Top. Hình dùng để rà bố trí, chưa xác nhận cách điện và nhiệt.',13)
 c.showPage()
c.save()
