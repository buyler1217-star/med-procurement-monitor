"""Small, static feed for reviewers who cannot run the interactive dashboard."""
import json,datetime as dt
from pathlib import Path
d=json.loads(Path('data/projects.json').read_text())
asof=dt.date.fromisoformat(d['updated'][:10])
start=(asof-dt.timedelta(days=6)).isoformat()
lines=['# 川渝滇医疗信息化采购滚动七日清单','',start+' 至 '+asof.isoformat()+'，以北京时间 '+d['updated']+' 生成的快照为准。按公告日期选取，非本周入库数。','']
for key,src in d['status'].items():
    lines.append('- '+key+'　'+src['state']+'　最近成功 '+(src['success'] or '暂无'))
lines+=['','只统计已收录项目。云南非全量，转载日期不等于原始公告日期。金额为意向预算，单位万元。']
for title,col in [('转正式采购的匹配线索','formal'),('新披露或重复披露意向','date')]:
    rows=sorted([r for r in d['items'] if r.get(col,'')>=start],key=lambda r:r[col],reverse=True)
    lines+=['','## '+title+'（'+str(len(rows))+'）','']
    for r in rows:
        amt=str(r['amount']) if r['amount'] else '待核'
        desc=' · '.join([r['region'],r['buyer'],r['name'],amt+' 万元','计划 '+(r['plan'] or '待核'),r['source'],r.get('note','')]).strip(' ·')
        desc=desc.replace('<','&lt;').replace('>','&gt;').replace('\n',' ').replace('[','【').replace(']','】')
        link='[意向 '+r['date']+']('+r['url']+')'
        if r.get('formal'):link+=' [正式公告 '+r['formal']+']('+r['link']+')'
        lines+=['- '+desc+' '+link]
Path('data/weekly.md').write_text('\n'.join(lines)+'\n')


for k,label in [('date','正式采购公告（含重招）'),('change','关联更正')]:
    rows=[r for r in d['notices'] if r[k]>=start]
    lines+=['','## '+label+'（'+str(len(rows))+'）','']
    for r in rows:
        title=' · '.join([r[k],r['region'],r['buyer'],r['name'],r['code'] or '编号待核'])
        title=title.replace('<','&lt;').replace('>','&gt;').replace('[','【').replace(']','】').replace('\n',' ')
        amt=str(r['amount'])+' 万' if r['amount'] else '预算待核'
        lines.append('- '+title+' · '+amt+' [公告]('+r['url']+')'+(' [更正]('+r['changeUrl']+')' if r['changeUrl'] else ''))
Path('data/weekly.md').write_text('\n'.join(lines)+'\n')
