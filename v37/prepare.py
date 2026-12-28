from pathlib import Path
import csv
from data import *
out=Path('v37')
move={'P1':(74.85,50.55),'D4':(72.6,64.69),'C2':(73,62.72)}
angles={}
orig=pos.copy()
with open(out/'moves.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['Ref','X','Y','Angle'])
 for row in csv.DictReader(open('v36/moves.csv')):
  r=row['Ref'];angles[r]=int(row['Angle'])
  pos[r]=move.get(r,(float(row['X']),float(row['Y'])))
  w.writerow([r,*pos[r],angles[r]])
with open(out/'pins','w') as f:
 for n,p,x,y,w,h,l in pads:
  r=p.split('.')[0]
  x-=orig[r][0];y-=orig[r][1]
  for _ in range(angles.get(r,0)//90):x,y=y,-x;w,h=h,w
  print(n,p,pos[r][0]+x,pos[r][1]+y,w,h,l,file=f)
