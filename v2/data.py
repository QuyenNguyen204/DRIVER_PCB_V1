exec(open('v2/place.py').read().split('# Coordinates')[0])
import csv
pos={};bottom=set()
holes=[(x,y) for x in (5,145) for y in (5,85)]
for row in csv.DictReader(open('v2/placement.csv')):
 r=row['Ref'];pos[r]=float(row['X_mm']),float(row['Y_mm'])
 if row['Layer']=='2':bottom.add(r)
assert set(pos)==set(refs) and len(bottom)==40
pads=[]
for r,(x,y) in pos.items():
 for t,k,d,i in fp.get(r,[('PAD',None,dict(layerId=1,num='1',centerX=0,centerY=0,defaultPad=dict(width=60,height=60),padAngle=0,hole=None),0)]):
  if t!='PAD':continue
  w=d['defaultPad']['width']*mm;h=d['defaultPad']['height']*mm
  if d['padAngle']%180:w,h=h,w
  num=d['num'];n=nets[r].get(num,'')
  pads.append((n or '-',r+'.'+num,x+(-1 if r in bottom else 1)*d['centerX']*mm,y-d['centerY']*mm,w,h,3 if d['layerId']==12 else 2 if r in bottom else 1))
hv=['+85V','$2N97','$2N95','PM_B+','$2N96','$2N72','PM_B-']
def spec(n):
 if n in hv:return (0,2.5,.8)
 if n.startswith('$2N') and 81<=int(n[3:])<=109:return (1,.5,.3 if int(n[3:])<89 else .8)
 if n in ('+5V','+15V','+24V','$3N17','$3N18','$3N25','$3N26'):return (2,1 if n.startswith('$') else .6 if n=='+15V' else .8,.3)
 if n in ('+3.3V','5','43','59'):return (3,.25,.2)
 if n in ['85V','24V','CBD_A','CBD_B','$2N70','$2N65','DA_A','DA_B','TEM','A7'] or n.startswith(('ADC','AIO')):return (4,.25,.3)
 if n=='GND':return (6,.25,.18)
 if n in ('$1N295','$1N296','$1N299','200VDET'):return (1,.5,.8)
 return (5,.2,.18)
if __name__=='__main__':
 with open('/tmp/pins','w') as f:
  for n,r,x,y,w,h,l in pads:print(n,r,x,y,w,h,l,*spec(n),file=f)
 print(len(pads),len(set(a[0] for a in pads)),len(bottom))
 print([p[:2] for p in pads if p[0] in hv])
