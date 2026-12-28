# PYTHONPATH=v3 python v3/power/map.py v3/power/DRIVER-V3.4-TEST.epro2 v3/mcu/nets.csv
from audit import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from collections import defaultdict
for font,suf in [('r',''),('b','-Bold')]:
 pdfmetrics.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+suf+'.ttf'))
c=Canvas('v3/power/Phan-vung.pdf',pagesize=(1440,900),invariant=1)
c.setTitle('DRIVER V3.4 TEST • Phân vùng linh kiện và đồng công suất')
ink='#142a40';gray='#475f74';white='#ffffff'
cols=['#b84621','#994066','#006f88','#7550aa','#156249','#34559e','#816018']
def boxx(x,y,w,h,color,r=0,alpha=1):
 c.setFillColor(HexColor(color));c.setFillAlpha(alpha);c.roundRect(x,900-y-h,w,h,r,stroke=0,fill=1)
def text(x,y,s,z=14,col=ink,b=False,mid=False):
 c.setFont('b' if b else 'r',z);c.setFillColor(HexColor(col))
 (c.drawCentredString if mid else c.drawString)(x,900-y,str(s))
def X(x):return 56+6.7*x
def Y(y):return 155+6.7*y
def panel(i,j,title,a,b):
 y=165+i*85;boxx(1092,y-9,6,62,cols[j],3)
 text(1110,y+5,title,17,cols[j],True);text(1110,y+28,a,14);text(1110,y+48,b,14)
def page(num,title,sub):
 boxx(0,0,1440,900,'#f4f7fa')
 text(55,38,'DRIVER    /    V3.4 TEST      •      150 × 90 mm      /      2 LỚP',15,gray,True)
 text(1310,38,f'0{num}   /   03',15,gray,True)
 text(54,82,title,32,ink,True);text(56,111,sub,16,gray)
 boxx(54,153,1009,607,ink,9);boxx(56,155,1005,603,white,8)
 for x in range(0,151,10):text(X(x),145,x,12,gray,False,True)
 for y in range(0,91,10):text(31,Y(y)+4,y,12,gray,False,True)
 boxx(55,839,1325,1,'#c7d4e0')
 text(55,868,'Tọa độ mm từ góc trên trái   •   X sang phải, Y xuống dưới   •   Cả hai mặt cùng nhìn từ phía Top',15,gray)
 text(1130,868,'BẢN THỬ   /   CHƯA SẢN XUẤT',14,'#b84621',True)
def drawholes():
 for x,y in holes:
  c.setFillColor(HexColor('#f4f7fa'));c.setStrokeColor(HexColor(ink));c.setLineWidth(1.5);c.circle(X(x),Y(y),10.72,fill=1)
def poly(g,col,alpha=1):
 c.setFillColor(HexColor(col));p=c.beginPath()
 for obj in sh.get_parts(g):
  if obj.geom_type!='Polygon':continue
  for ring in [obj.exterior,*obj.interiors]:
   pts=list(ring.coords);p.moveTo(X(pts[0][0]),900-Y(pts[0][1]))
   for x,y in pts[1:]:p.lineTo(X(x),900-Y(y))
   p.close()
 c.saveState();c.setFillAlpha(alpha);c.drawPath(p,stroke=0,fill=1,fillMode=0);c.restoreState()
shapes,layers,names,ids,count=geometry(True)
groups=defaultdict(list)
for i in range(count):groups[ids[i].split('.')[0]].append(i)
assert len(parts)==298 and len(bottom)==52
for r,d in parts.items():
 assert math.dist(pos[r],(d['x']*mm,-d['y']*mm))<.001 and (r in bottom)==(d['layerId']==2)
zones=[(0,0,18,34,2),(18,0,52,34,0),(70,0,10,34,6),(80,0,70,34,1),(0,34,24,46,2),(24,34,126,9,3),(24,43,27,26,4),(51,43,30,26,3),(81,43,69,26,5),(24,69,126,11,6),(0,80,150,10,6)]
for side in [1,2]:
 page(side,'Mặt trên   /   246 linh kiện' if side==1 else 'Mặt dưới   /   52 linh kiện','Màu nền chia vùng gần đúng. Các pad và tâm linh kiện lấy từ project EasyEDA.' if side==1 else 'Hình chiếu xuyên bo từ phía Top để so vị trí với mặt trên. Các pad xuyên lỗ được tô xám.')
 for x,y,w,h,j in zones:
  c.saveState();c.setFillAlpha(.11);boxx(X(x),Y(y),6.7*w,6.7*h,cols[j],alpha=.13);c.restoreState()
 def zone(r):
  x,y=pos[r]
  if r in ('Q2','U7'):return 0
  if r in ('U19','U23','U14','U8','U1','U3'):return 3
  if r=='CN5':return 6
  if r in ('Q1','U30','U32','SW2'):return 5
  return next(j for a,b,w,h,j in zones if a<=x<a+w and b<=y<b+h)
 for i in range(count):
  if layers[i]==3:poly(shapes[i],'#a8b4bc')
 labels=[]
 for r,d in parts.items():
  if d['layerId']!=side:continue
  x,y=pos[r];color=cols[zone(r)]
  major=r.startswith(('U','CN','Q','SW')) or r in ['C25','C26','C29']
  w,h=size[r]
  if major:boxx(X(x-w),Y(y-h),13.4*w,13.4*h,color,3)
  for i in groups[r]:poly(shapes[i],'#ffdc9b' if major else color)
  if major or side==2:labels.append((r,x,y,color))
 for r,x,y,color in labels:
  z=10 if side==2 else (11 if r.startswith(('CN','U')) else 12)
  w=pdfmetrics.stringWidth(r,'b',z)+5
  boxx(X(x)-w/2,Y(y)-8,w,16,ink,3);text(X(x),Y(y)+4,r,z,white,True,True)
 drawholes()
 if side==1:
  rows=[(0,'Cầu H pha A','Q2–Q5  •  Driver U9, U13','U10 đo dòng, ra CN5.3 và .4'),(1,'Cầu H pha B','Q6–Q9  •  Driver U18, U22','U15 đo dòng, ra CN5.1 và .2'),(2,'Nguồn bên trái','U5 nhận +85 V và +24 V','U24, U25, U29 tạo nguồn phụ'),(3,'MCU và logic PWM','U1 ở (64, 56,5) mm','U8, U14, U19, U23 gần driver'),(4,'Đo lường analog','U2, U4 và SW1 bên trái U1','Lọc và xử lý tín hiệu đầu vào'),(5,'Giao tiếp và I/O','U26 encoder  •  U33 RS-232','U31, U34, U35, U36 và Q1'),(6,'Đầu nối','CN5 giữa hai cầu H','12 đầu CN khác ở hai hàng dưới')]
  text(56,805,'Cạnh trên   •   Q2 đến Q9 cùng Y = 7,5 mm, cách tâm 16 mm. CN5 tại X = 75 mm, Y = 27 mm.',17,ink,True)
 else:
  rows=[(0,'Pha A','R31–R35, R40–R44','U6 và U11 là điện trở 100 Ω'),(1,'Pha B','R49–R53, R56–R60','U16 và U20 là điện trở 100 Ω'),(2,'Nguồn phụ','R61–R66, R70 và R71','Nằm quanh U24 và U25'),(4,'Đo điện áp','R1–R3 và R5–R9','Phân bố từ nguồn đến U2'),(3,'Tụ quanh MCU','C9–C14 và C17–C22','12 tụ dưới và quanh U1'),(5,'Phía phải mặt dưới','Ít linh kiện gắn mặt dưới.','Vẫn có dây, via và pad xuyên lỗ.'),(6,'Tổng cộng','36 mã R và 4 mã U là điện trở','12 mã C là tụ điện')]
  text(56,805,'Khi lật bo theo cạnh dọc để lắp mặt dưới, vị trí trái và phải sẽ đảo so với hình này.',17,ink,True)
 for i,row in enumerate(rows):panel(i,*row)
 c.showPage()
page(3,'Đường công suất   /   Hai lớp chồng lên nhau','Đồng Top và Bottom cùng màu theo net. Các vòng tròn đánh dấu mặt cắt hẹp trong vùng đã quét.')
for l in [2,1]:
 for n,j in [('GND',5),('+85V',0),('U9_VS',4),('U10_IN_PLUS',4),('U10_IN_MINUS',4),('PM_B+',3),('PM_B-',3),('U15_IN_PLUS',3)]:
  g=sh.union_all([g for g,k,t in zip(shapes,layers,names) if l&k and t==n])
  c.saveState();c.setFillAlpha(.73 if n!='GND' else .47);poly(g,cols[j],.8 if n!='GND' else .48);c.restoreState()
for r in ['U5','CN5','U10','U15','C25','C29','U1']+[f'Q{i}' for i in range(2,10)]:
 x,y=pos[r];boxx(X(x)-16,Y(y)-9,32,18,ink,3);text(X(x),Y(y)+4,r,12,white,True,True)
for i,(x,y,dy) in enumerate([(37.2,3.6,-2),(48.1,19.8,-4),(91.9,31.4,4)],1):
 c.setStrokeColor(HexColor(ink));c.setLineWidth(2);c.circle(X(x),900-Y(y),11)
 boxx(X(x)-10,Y(y+dy)-10,20,20,ink,10);text(X(x),Y(y+dy)+4,i,12,white,True,True)
drawholes()
for i,row in enumerate([(0,'Bus +85 V','U5.1 cấp nguồn cho hai cầu H','1   X = 37,2 mm  •  4,79 mm'),(5,'GND dùng chung','Hồi dòng về U5.4 và U5.6','Gồm cả GND điều khiển'),(4,'Pha A  •  CN5.3 và .4','Qua U10 ở nhánh CN5.3','2   X = 48,1 mm  •  2,00 mm'),(3,'Pha B  •  CN5.1 và .2','Qua U15 ở nhánh CN5.1','3   X = 91,9 mm  •  2,00 mm'),(2,'Cách đọc','Cùng màu có thể là nhiều net.','Giao hình chưa chắc nối điện.'),(6,'Điều kiện sử dụng','6 A thường, 15 A trong 100 ms','Chưa biết chu kỳ lặp xung.'),(1,'Cần kiểm tra','Cổ đồng, đầu nối và nhiệt.','Chưa xác nhận chịu tải.')]):panel(i,*row)
text(56,805,'Số đo cộng các đoạn đồng cùng net trên hai lớp tại mặt cắt. Dòng chia giữa các lớp có thể không đều.',16,ink,True)
c.showPage();c.save()
