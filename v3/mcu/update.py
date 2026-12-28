"""Run from repo root with So_Do_Chan_MCU.xlsx as the argument."""
import csv, json, sys, zipfile
from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

base = Path('v3/named')
out = Path('v3/mcu')
old = {}
with (base/'connectivity.csv').open() as f:
    for row in csv.DictReader(f):
        for pad in row['References'].split():
            assert pad not in old
            old[pad] = row['Net']

suffix = {62:'MB',63:'MA',8:'TRST',45:'TCK',46:'TDO',47:'TDI',48:'TMS',
          11:'ADCINB3',21:'ADCINB3',12:'ADCINA3',13:'ADCINA3',14:'A',15:'B',18:'85V',19:'24V'}
book = load_workbook(sys.argv[1], data_only=True)
mapping = {}
pins = []
for name, numbers, function, use in list(book['So_Do_Chan_MCU'].values)[1:]:
    for number in str(numbers).split('/'):
        p = int(number)
        net = old.get('U1.'+number,'')
        target = net
        if use and use != 'NGUON':
            assert net
            target = use + ('_'+suffix[p] if p in suffix else '')
            assert mapping.setdefault(net,target) == target
        pins.append([p,name,use,net,target])
assert {row[0] for row in pins} == set(range(1,65))
for i in range(1,10):
    n = old['CN7.'+str(i)]
    assert n in mapping.values() and n not in mapping
    mapping[n] = n+'_CN7'
mapping = {k:v for k,v in mapping.items() if k != v}
assert len({mapping.get(n,n).upper() for n in old.values()}) == 213
with (out/'pins.csv').open('w') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['U1','Name','Excel','V3.2','V3.3'])
    writer.writerows(sorted(pins))
with (base/'nets.csv').open() as f:
    original = {r['Original']:r['Net'] for r in csv.DictReader(f)}
with (out/'nets.csv').open('w') as f:
    writer = csv.writer(f,lineterminator='\n')
    writer.writerow(['Original','V3.2','Net'])
    for n in sorted(set(original)| (set(mapping)-set(original.values()))):
        mid = original.get(n,n)
        writer.writerow([n,mid,mapping.get(mid,mid)])

def encode(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':'))

def convert(text, names):
    doc = None
    changes = Counter()
    labels = Counter()
    lines = text.split('\n')
    for i,line in enumerate(lines):
        if '||' not in line:
            continue
        a,b = line.split('||',1)
        h = json.loads(a)
        t = h['type']
        if t == 'DOCHEAD':
            doc = json.JSONDecoder().raw_decode(b)[0]['docType']
        if doc == 'PCB' and t == 'NET':
            key,n = json.loads(h['id'])
            if n in names:
                h['id'] = encode([key,names[n]])
                lines[i] = encode(h)+'||'+b
                changes[t]+=1
            continue
        if not b.startswith('{'):
            continue
        if doc == 'PCB' and t in ('PAD_NET','LINE','VIA','FILL'):
            field = 'padNet' if t == 'PAD_NET' else 'netName'
            d = json.loads(b[:-1])
        elif doc == 'SCH_PAGE' and t == 'ATTR':
            d = json.loads(b[:-1])
            if d['key'] not in ('Name','NET'):
                continue
            field = 'value'
        else:
            continue
        n = d.get(field)
        if n in names:
            if t == 'ATTR':
                labels[n]+=1
            d[field] = names[n]
            lines[i] = a+'||'+encode(d)+'|'
            changes[t]+=1
    assert changes['NET']==len(names) and set(labels)==set(names)
    assert all(v in (1,2) for v in labels.values())
    print(changes)
    return '\n'.join(lines)

target = out/'DRIVER-V3.3.epro2'
with zipfile.ZipFile(base/'DRIVER-V3.2.epro2') as src:
    raw = src.read('DRIVER.epru').decode()
    updated = convert(raw,mapping)
    with zipfile.ZipFile(target,'w') as dest:
        for item in src.infolist():
            dest.writestr(item,updated.encode() if item.filename=='DRIVER.epru' else src.read(item))
with zipfile.ZipFile(target) as dest:
    assert dest.testzip() is None
    assert convert(dest.read('DRIVER.epru').decode(),{v:k for k,v in mapping.items()}) == raw
