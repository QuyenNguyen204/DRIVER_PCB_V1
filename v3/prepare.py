import csv
f=open('v3/placement.csv','w')
w=csv.writer(f,lineterminator='\n')
for r,x,y,l in csv.reader(open('v2/placement.csv')):
 if r=='R16':x=36.8
 if r in 'C17 C18 C19 C20 C21 C22 C10 C12 C14 C11 C13 C9'.split():l=2
 if r=='R45':x,y=119,30
 if r=='R46':x,y=123,30
 if r=='C37':x,y=127,30
 w.writerow([r,x,y,l])
f.close()
from data import *
for r in pos:
 for q in pos:
  if r>=q or ((r in bottom)!=(q in bottom) and not any(d['layerId']==12 for a in [r,q] for t,_,d,_ in fp.get(a,[]) if t=='PAD')):continue
  if all(abs(pos[r][i]-pos[q][i])<size[r][i]+size[q][i]+.35 for i in (0,1)):print('near',r,q)
with open('/tmp/v3pins','w') as f:
 for n,r,x,y,w,h,l in pads:print(n,r,x,y,w,h,l,file=f)
with open('v3/fixed.txt','w') as f:
 for i,line in enumerate(open('v2/routes2.txt')):
  t,n,*_=line.split()
  if (spec(n)[0]<=1 and n not in ('200VDET','$1N296','$1N299')) or (n=='GND' and i<123):f.write(line)
