import csv, json, statistics, sqlite3
from pathlib import Path
from cycle import key,days
data=json.loads(Path('data/projects.json').read_text())
items=data['items']
db=sqlite3.connect('file:data/monitor.sqlite?mode=ro',uri=True)
assert db.execute("PRAGMA integrity_check").fetchone()[0]=='ok'
assert len(items)==db.execute('SELECT COUNT(*) FROM monitor').fetchone()[0]
assert {'四川','重庆','云南'}==set(x['region'] for x in items)
assert len(items)==len(set((x['region'],key(x['buyer'],x['name'])) for x in items))
for x in items:
    assert x['first']>= '2026-11-01' and x['first']<=x['date']
    if 'formal' in x:assert x['days']==days(x['first'],x['formal'])>=0
    for k in ('url','link','ref'):
        if x.get(k):assert x[k].startswith(('http://','https://'))
    assert x['tag'] and x['buyer'] and x['name']
with open('data/benchmark.csv') as f:
    rows=list(csv.reader(f))[1:]
    ds=[int(x[-1]) for x in rows if x[-1]]
    assert len(rows)==444 and len(ds)==287 and statistics.median(ds)==64
print(len(items),'projects verified')

offers=data['notices']
assert len(offers)==db.execute("select count(*) from notices").fetchone()[0]
assert sum(len(n['lots']) for n in offers)==db.execute("select count(*) from lots").fetchone()[0]
for n in offers:
    assert n['url'].startswith(('http://','https://'))
    assert not n['proof'] or n['proof'].startswith('https://')
    assert not n['due'] or n['due'][:10]>=n['date'],n['code']
    assert n['amount']==None or n['amount']>=0
    for lot,name,amt in n['lots']:assert lot and name and (amt==None or amt>=0)
print(len(offers),'formal notices verified')
