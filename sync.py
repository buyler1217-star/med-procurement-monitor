from formal import build,deadline
"""Run from the repository root. Source outages retain the last good rows."""
from sources import *
from cycle import find,index,key,days,clean
import sqlite3,sys,collections,traceback
from urllib.parse import urlsplit
from concurrent.futures import ThreadPoolExecutor
D=Path('data')
repair=sys.argv[1:]==['--failed']
cache=Path(sys.argv[1]) if len(sys.argv)>1 and not repair else None
now=dt.datetime.now(CST)
today=now.date().isoformat()
def read(f):return json.loads(f.read_text())
def local(pattern):
    return [v for f in sorted(cache.glob(pattern)) for v in read(f)]
def valid(url):
    s=urlsplit(url)
    return s.scheme in ('https','http') and s.hostname in ['www.ccgp-sichuan.gov.cn','www.ccgp-chongqing.gov.cn','www.yngp.com','www.arrbid.com','www.yfbzb.com','yfbzb.com','yn.qianlima.com','www.qianlima.com','cgtb.cn']
def amount(v):
    try:
        n=float(str(v).replace(',',''))
        if 0<n<1e8:return round(n,6)
    except ValueError:pass
def month(v):
    m=re.search(r'(20\d\d)[年/-](\d{1,2})',v or '')
    return '%s-%02d'%(m[1],int(m[2])) if m else ''
def safe(s):
    return not re.search(r'1[3-9]\d{9}|联系人|联系电话|@|<script',s) and len(s)<260 and not s.startswith(('=','+','-'))
def scrow(x):
    b,n=x['buyer'],x['projectName']
    if not (category(b,n) or re.search('医共体|医联体|能力提升|高质量发展|强基工程|公立医院改革|共享中心|智慧|平台|信息|数字',n)):return
    i=str(x['id'])
    f=cache/('sc'+i+'.json') if cache else None
    detail=read(f) if f and f.exists() else ({} if cache else scitem(i))
    tag=category(b,n,detail.get('采购需求概况','')[:135])
    if not tag:return
    yield dict(id='SC-'+i,region='四川',buyer=b,name=n,tag=tag,city=x.get('region') or '',date=x['date'],amount=x['amount'],plan=detail.get('预计采购时间'),url=x['sourceUrl'] or 'https://cgtb.cn/notice/'+i,source='四川采购索引 · cgtb.cn',ref='https://cgtb.cn/notice/'+i,code=x['projectNo'])
def si(date):
    raw=local('i*.json') if cache else (x for q in KEYS for x in sc(q,date))
    items={x['id']:x for x in raw}
    if not items and cache:raise ValueError('empty')
    for v in items.values():yield from scrow(v)
def sf(date):
    raw=local('t*.json') if cache else (x for q in KEYS for x in sc(q,date,True))
    for x in raw:
        if re.search(HEALTH,x['buyer']+x['projectName']):yield x
def ci(date):
    items=read(cache/'cqlist.json') if cache else {x['id']:x for q in KEYS+['疾病','保健','血液'] for x in cq(q,date)}
    for i,x in items.items():
        details=read(cache/('cq'+i+'.json')) if cache else cqitem(i)
        for y in details:
            b,n=x['budgetOrgName'],y['title'] or ''
            tag=category(b,n,(y.get('catalogName') or '')+' '+(y.get('content') or '')[:70])
            if tag:
                yield dict(id='CQ-'+str(y['id']),region='重庆',city=x['createRegionName'],buyer=b,name=n,tag=tag,amount=y['money'],date=cqday(x['createTime']),plan=cqday(y.get('expectTime')),url=CQ+'stock-resources/front/intentionView?id='+i,source='重庆市政府采购网')
def cf(date):
    for r in (local('cqformal.json') if cache else cqformal(date)):
        r['sourceUrl']=r['sourceUrl'].replace('/#/detail/','/#/notices/detail/')
        yield r
def yf(date):
    for v in ynlist('1'):
        s=v['BULLETINTITLE']
        if not re.search(HEALTH,s):continue
        found=False
        for r in records.values():
            if r['region']=='云南' and r['buyer'] in s and clean(r['name']) in clean(s):
                found=True
                yield dict(projectName=r['name'],buyer=r['buyer'],date=v['FINISHDAY'][:10],title=s,sourceUrl=YN+'ggmxinfo.html?'+urlencode({'bulletinid':v['BULLETIN_ID']}))
        if not found and category('',s) and re.search('招标公告|竞争性磋商公告|竞争性谈判公告|询价公告',s):
            buyer=re.search(r'[一-龥]{2,36}?(?:医院|卫生健康委员会|卫生健康局|医疗保障局|妇幼保健院)',s)
            if buyer and re.fullmatch(r'[\w.-]+',v['BULLETIN_ID']):
                yield dict(projectName=s,buyer=buyer[0],date=v['FINISHDAY'][:10],title=s,sourceUrl=YN+'ggmxinfo.html?'+urlencode({'bulletinid':v['BULLETIN_ID']}))
def prepare(r):
    if re.search('职业学院|卫生学校|应急管理局',r['buyer']) or re.search('打印设备维护|安消一体|医疗等设备采购',r['name']):return
    if r['id'] in {'SC-10778999','SC-10533658'}:return
    notes={'SC-10576626':'疑似后续拆包，已另见信息化服务及设备意向','SC-10586836':'后见分期意向，可能重叠','SC-10611703':'检验设备与软件混合','SC-10483234':'设备与软件混合'}
    if r['id'] in notes:r.update(hold=True,note=notes[r['id']])
    if r['id']=='SC-10820340':r.update(note='医共体信息化系统集成')
    if not r.get('tag'):r['tag']=category(r['buyer'],r['name'])
    if not r['tag'] or not valid(r['url']) or not all(safe(v) for v in [r['buyer'],r['name'],r.get('city') or '']):return
    if not '2026-11-01'<=r['date']<=today:return
    r.update(amount=amount(r.get('amount')),plan=month(r.get('plan')))
    return r
def export():
    groups=collections.defaultdict(list)
    for r in records.values():
        groups[(r['region'],key(r['buyer'],r['name']))].append(r)
    output=[]
    for (region,k),group in groups.items():
        group.sort(key=lambda r:(r['date'],bool(r.get('amount')),r['id']))
        row=dict(group[-1])
        row['versions']=[dict(date=r['date'],url=r['url'],amount=r['amount']) for r in group[:-1]]
        row['first']=group[0]['date']
        m=find(posts[region],row['buyer'],row['name'],row['first'])
        if m:row.update(formal=m['date'],link=m['sourceUrl'],days=days(row['first'],m['date']),price=amount(m.get('amount')))
        output.append(row)
    output.sort(key=lambda v:(v['date'],v['id']),reverse=True)
    db=sqlite3.connect(D/'monitor.sqlite')
    with db:
        db.executescript('''CREATE TABLE IF NOT EXISTS disclosures(id TEXT PRIMARY KEY,region TEXT,city TEXT,buyer TEXT,name TEXT,date TEXT,amount REAL,plan TEXT,tag TEXT,url TEXT,source TEXT);
        CREATE TABLE IF NOT EXISTS projects(id TEXT PRIMARY KEY,first_date TEXT,formal_date TEXT,formal_url TEXT,lag_days INTEGER,formal_wan REAL,hold INTEGER,note TEXT);
        CREATE TABLE IF NOT EXISTS history(id TEXT,seen TEXT,body TEXT,PRIMARY KEY(id,seen,body));
        CREATE VIEW IF NOT EXISTS monitor AS SELECT * FROM projects JOIN disclosures USING(id);''')
        db.execute('DELETE FROM projects')
        for r in records.values():
            db.execute('INSERT OR REPLACE INTO disclosures VALUES(?,?,?,?,?,?,?,?,?,?,?)',[r.get(k) for k in 'id region city buyer name date amount plan tag url source'.split()])
            body=json.dumps(r,ensure_ascii=False,sort_keys=True)
            old=db.execute('SELECT body FROM history WHERE id=? ORDER BY seen DESC LIMIT 1',(r['id'],)).fetchone()
            if not old or old[0]!=body:db.execute('INSERT OR IGNORE INTO history VALUES(?,?,?)',(r['id'],stamp,body))
        for r in output:
            db.execute('INSERT INTO projects VALUES(?,?,?,?,?,?,?,?)',[r.get(k) for k in 'id first formal link days price hold note'.split()])
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    notices=build(tenders,output,db)
    db.close()
    obj={'updated':stamp,'status':status,'items':output,'notices':notices}
    for k,v in [('projects',obj),('ledger',records),('tenders',tenders)]:
        (D/(k+'.json')).write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=1))
    print('Projects',collections.Counter(x['region'] for x in output))
stamp=now.strftime('%Y-%m-%d %H:%M')
records=read(D/'ledger.json') if not cache and (D/'ledger.json').exists() else {}
tenders=read(D/'tenders.json') if not cache and (D/'tenders.json').exists() else {}
status=read(D/'projects.json')['status'] if (D/'projects.json').exists() else {}
for x in read(D/'review.json'):
    if prepare(x):records[x['id']]=x
for area,reader,ann in [('四川',si,sf),('重庆',ci,cf),('云南',lambda d:ynrows(),yf)]:
    for label,func in [('意向',reader),('公告',ann)]:
        name=area+label
        last=status.get(name,{}).get('success','')
        if repair and last[:10]==today and status[name]['state'] in ('检索成功','首页抽样'):continue
        date=max('2026-11-01',(dt.date.fromisoformat(last[:10])-dt.timedelta(days=5)).isoformat()) if last else '2026-11-01'
        if cache and area=='云南':
            status[name]={'success':'','state':'仅人工检索'}
            continue
        try:
            n=0
            for item in func(date):
                if label=='意向':
                    r=prepare(item)
                    if r:records[r['id']]=r
                elif valid(item['sourceUrl']) and safe(item['buyer']) and safe(item['projectName']) and safe(item['title']) and category(item['buyer'],item['projectName']):
                    prev=tenders.get(item['sourceUrl'],{})
                    if area=='四川' and item.get('id') and not prev.get('due') and '更正' not in item['title'] and not cache:
                        try:prev['due']=deadline(scitem(item['id']))
                        except Exception:pass
                    if item.get('projectNo'):prev['code']=item['projectNo']
                    tenders[item['sourceUrl']]={**prev,**{k:item.get(k) for k in ['buyer','projectName','date','sourceUrl','amount','title']}}
                    tenders[item['sourceUrl']]['region']=area
                n+=1
            if not n and area!='云南':
                status[name]={'success':last,'state':'返回空集','reason':'本次检索返回空集，可能无新增或来源异常'}
                continue
            status[name]={'success':stamp,'state':'首页抽样' if area=='云南' else '检索成功','read':n}
            if repair:status[name]['recovered']=True
            print(name,n,flush=True)
        except Exception as error:
            if cache:raise
            traceback.print_exc()
            code = getattr(error, 'returncode', None)
            reason = {28:'来源连接超时', 22:'来源拒绝访问或返回错误', 6:'域名解析失败', 7:'来源连接失败'}.get(code, '来源接口或数据解析失败')
            status[name]={'success':last,'state':'读取异常','reason':reason}
            print('::warning::'+name+'读取异常，保留历史数据')
posts={a:index([t for t in tenders.values() if t['region']==a]) for a in ['四川','重庆','云南']}
if not records:raise ValueError('No records')
export()

