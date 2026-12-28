from pathlib import Path
s=Path('v3/pruned.txt').read_text()
def replace(src,dst):
 global s
 assert s.count(src)==1
 s=s.replace(src,dst)
replace('L GND 1 0.2 58 260 96 298\nL GND 1 0.2 96 298 96 370','''L GND 1 2.5 83 284 96 297
L GND 1 2.5 96 297 96 370''')
replace('L GND 1 0.2 364 290 334 290\nL GND 1 0.2 334 290 266 222','''L GND 1 0.5 364 290 354 290
L GND 1 0.5 354 290 341 303
V GND 3 0.7 341 303 0 0
L GND 2 0.5 341 303 341 286
L GND 2 0.5 341 286 308 253
V GND 3 0.7 308 253 0 0
L GND 1 0.4 308 253 297 253
L GND 1 0.2 297 253 266 222''')
Path('v3/thin.txt').write_text(s)
with open('v3/thin.txt','a') as f:
 f.write('''L GND 2 0.2 348 498 366 480
L GND 2 0.2 366 480 366 444
V GND 3 0.6 366 444 0 0
L GND 1 0.2 366 444 358 436
L GND 1 0.2 358 436 358 430
''')
# Reinstate tails removed by the rectangular-pad approximation.
affected=set('$1N249 $2N33 $3N114 $3N14 $3N209 +5V 43 A7 DIR EPWM4B GPIO30 SW5 TCK_RET EPWM2B GND $1N176 $2N110 $2N111 $3N63 ADCINB3 DA_A DA_B EPWM1A EPWM1B EPWM3A EPWM3B'.split())
def key(row):
 t,n,l,w,x,y,a,b=row.split()
 return t,n,l,w,tuple(sorted([(x,y),(a,b)]))
existing={key(row) for row in open('v3/thin.txt')}
with open('v3/thin.txt','a') as f:
 for row in open('v3/optimized.txt'):
  if row.startswith('#'):skip=row.startswith('# GND ') and 'U1.58' not in row
  if not skip and not row.startswith('#') and row.split()[1] in affected and key(row) not in existing:
   existing.add(key(row));f.write(row)
