"""Strict record linkage and a frozen historical benchmark."""
import collections, statistics, re, csv, json
from sources import dt, Path, category
def clean(s):
    return re.sub(r'[^\w]+','',s or '').lower()
def key(buyer,name):
    b,n=clean(buyer),clean(name)
    if n.startswith(b):n=n[len(b):]
    return b,n
def formal(x):
    return re.search('招标公告|磋商公告|询价公告|谈判公告|采购公告|竞价公告|单一来源公示',x['title']) and not re.search(r'更正|变更|结果公告|终止|废标|中标|重新|重招|再次|[二三四五六七八九2-9]次|第[2-9二三四五]轮',x['title'])
def index(rows):
    out=collections.defaultdict(list)
    for x in sorted(rows,key=lambda x:x['date']):
        if formal(x):out[key(x['buyer'],x['projectName'])].append(x)
    return out
def find(idx,buyer,name,date):
    k=key(buyer,name)
    if not k[0] or len(k[1])<4:return
    return next((x for x in idx.get(k,[]) if x['date']>=date),None)
def days(a,b):return (dt.date.fromisoformat(b)-dt.date.fromisoformat(a)).days
def report(path):
    def read(k):
        return {x['sourceUrl']:x for f in Path(path).glob('hist'+k+'*.json') for x in json.loads(f.read_text())}.values()
    posts=index(read('True'))
    intents={}
    for x in sorted(read('False'),key=lambda x:x['date']):
        b,n=x['buyer'],x['projectName']
        if '2026-04-01'<=x['date']<='2026-08-31' and category(b,n):
            intents.setdefault(key(b,n),x)
    rows=[]
    for x in intents.values():
        m=find(posts,x['buyer'],x['projectName'],x['date'])
        rows.append([x['buyer'],x['projectName'],x['date'],x['sourceUrl'],x['amount'],m['date'] if m else '',m['sourceUrl'] if m else '',m['amount'] if m else None,days(x['date'],m['date']) if m else None])
    with open('data/benchmark.csv','w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow('采购单位 项目 意向日 意向链接 意向万元 首见正式公告日 公告链接 公告万元 相隔天数'.split())
        w.writerows(rows)
    ds=[x[-1] for x in rows if x[-1]!=None]
    print(len(rows),len(ds),statistics.quantiles(ds,method='inclusive'),statistics.mean(ds),[sum(a<=d<=b for d in ds) for a,b in [(0,29),(30,45),(46,60),(61,90),(91,365)]])
    same=[x[-1] for x in rows if x[-1]!=None and x[4] and x[4]==x[7]]
    print('same budget',len(same),statistics.median(same))
if __name__=='__main__':
    import sys
    report(sys.argv[1])

