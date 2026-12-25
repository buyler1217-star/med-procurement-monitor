"""Publish invitations, keeping notice totals separate from lot ceilings."""
from sources import *
from cycle import key
import sqlite3

def deadline(d):
    for k,v in d.items():
        if '截止时间' in k:
            m=re.search(r'(20\d\d)年(\d+)月(\d+)日\s*(\d+)[时:](\d+)',v)
            if m:return '%04d-%02d-%02d %02d:%02d'%tuple(map(int,m.groups()))
    return ''

def build(tenders,items,db):
    review=json.loads(Path('data/package_review.json').read_text())
    candidates={**tenders,**{x['sourceUrl']:x for x in review['yn']}}
    linked={x.get('link'):x for x in items}
    rows=[]
    for u,x in candidates.items():
        title=x['title']
        if not re.search('招标公告|磋商公告|询价公告|谈判公告|竞价公告|采购公告',title) or re.search('更正|变更|结果|终止|废标|医疗等设备采购|职业学院|卫生学校|应急管理局',title):continue
        n=x['projectName']
        b=x['buyer']
        t={**x,**review['proof'].get(u,{})}
        code=re.search(r'[A-Z]{2,5}\d\d[A-Z]\d{5}',title)
        tag=category(b,n) or '软件与数据'
        changes=[v for v in candidates.values() if v['buyer']==b and v['date']>=x['date'] and re.search('更正|变更',v['title']) and (t.get('code') and v.get('code')==t['code'] or n in v['title'])]
        ch=max(changes,key=lambda y:y['date'],default={})
        revised=t.get('code')=='N5105012026000562' and ch.get('date')=='2026-12-25'
        if revised:t['due']='2027-01-11 10:30'
        if not t.get('lots'):
            lots=re.findall(r'(?:采购包|合同包|标段|包号)[：: ]*([一二三四五六七八九十0-9]+)',title)
            if len(lots)==1:t['lots']=[['标段或包 '+lots[0],n,None]]
        rows.append(dict(revised=revised,name=n,buyer=b,region=x['region'],city=t.get('city',''),date=x['date'],amount=x['amount'],url=u,code=t.get('code') or (code[0] if code else ''),tag=tag,due=t.get('due',''),lots=t.get('lots',[]),proof=t.get('proof',''),method=re.search('公开招标|竞争性磋商|竞争性谈判|招标|询价|竞价|采购公告',title[-9:])[0],intent=linked.get(u,{}).get('url',''),change=ch.get('date',''),changeUrl=ch.get('sourceUrl',''),repeat=bool(re.search('二次|三次|四次|重新',title))))
    rows.sort(key=lambda x:x['date'],reverse=True)
    db.executescript('''DROP TABLE IF EXISTS lots; DROP TABLE IF EXISTS notices;
    CREATE TABLE notices(url TEXT PRIMARY KEY,region TEXT,buyer TEXT,name TEXT,code TEXT,date TEXT,amount_wan REAL,deadline TEXT,change_url TEXT);
    CREATE TABLE lots(notice_url TEXT,lot TEXT,name TEXT,amount_wan REAL,source TEXT,PRIMARY KEY(notice_url,lot));''')
    for x in rows:
        db.execute('INSERT INTO notices VALUES(?,?,?,?,?,?,?,?,?)',[x[k] for k in 'url region buyer name code date amount due changeUrl'.split()])
        for lot,name,v in x['lots']:
            db.execute('INSERT INTO lots VALUES(?,?,?,?,?)',(x['url'],lot,name,v,x['proof'] or x['url']))
    db.commit()
    return rows
