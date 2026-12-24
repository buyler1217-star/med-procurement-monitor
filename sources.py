"""Public notice readers. No authentication or personal contact fields."""
import datetime as dt, json, re, subprocess, time, os, html
from urllib.parse import urlencode
from pathlib import Path

def fetch(url,form=None,raw=False):
    args=['curl','--fail','--silent','--show-error','--connect-timeout','9','--max-time','28','--retry','1','--retry-delay','2','--compressed',url]
    if form:
        for k,v in form.items(): args.extend(['--form-string', k+'='+str(v)])
    time.sleep(.23)
    data=subprocess.check_output(args).decode('utf8','replace')
    return data if raw else json.loads(data)

def sc(q,date,formal=False):
    for p in range(1,501):
        params=dict(q=q,type='采购公告' if formal else '采购意向公开',startDate=date,min='',sort='dateAsc',page=p,size=50)
        data=fetch('https://cgtb.cn/api/search?'+urlencode(params))
        if data['page']!=p or any(x.get('masked') for x in data['items']): raise ValueError('Search incomplete')
        yield from data['items']
        if p>=data['pages']: return
    raise ValueError('Pagination limit')

CST=dt.timezone(dt.timedelta(hours=8))
CQ='https://www.ccgp-chongqing.gov.cn/'
DEMAND=CQ+'yw-gateway/demand/demand/'
def cqday(ts):return dt.datetime.fromtimestamp(int(ts)/1000,CST).date().isoformat() if ts else ''
def cq(q,date):
    for page in range(1,161):
        data=fetch(DEMAND+'front?'+urlencode(dict(type=2,page=page,pageSize=50,createOrgName=q)))
        if not data['data']:return
        for x in data['data']:
            if cqday(x['createTime'])<date:return
            yield x
        if page*50>=int(data['count']):return
    raise ValueError('Pagination limit')
def cqitem(id):
    return fetch(DEMAND+id+'/front')['data']['intentionDetaileList']
def scitem(id):
    text=fetch('https://cgtb.cn/notice/'+str(id),raw=True)
    return {k:html.unescape(v) for k,v in re.findall('<dt>([^<]+)</dt><dd>([^<]*)',text)}


HEALTH=r'医院|卫生|健康|疾控|医疗|血液中心|血站|妇幼|疾病预防|急救|中医药|医保|保健院|医共体|医联体|卫健|医学院附属|临床医学|医学中心|精神病防治|医科大学'
KEYS=['医院','卫生','疾控','妇幼','疾病预防','血站','医疗','急救','健康','中医药','医共体','医保','血液中心','卫健','医联体']
TAGS=[
 ('医共体与区域平台',r'数字医共体|区域医疗信息|医共体信息|医共体.{0,14}(系统|平台|互联互通|信息化|数据中心)|全民健康信息|区域卫生信息'),
 ('安全与合规',r'信息安全|数据安全|网络安全|等级保护|等保|商用密码|密评|安全测评|防火墙|网络攻防|网络边界|容灾|态势感知|安全运营|电子签名|数字证书'),
 ('运维与技术服务',r'(网络|机房|信息|系统|软件|平台|数据|HIS|LIS|PACS|云|服务器).{0,14}(维护|运维|驻场|维保|技术服务|运行保障|运营服务|升级服务)|信息化.{0,5}(监理|设计|咨询)'),
 ('医保与运营',r'DRG|智能审核|DIP\b|医保.{0,9}(平台|结算|接口|系统)|HRP|医院运营管理|绩效.{0,5}(系统|平台)|财务系统|预算管理系统|成本核算系统|运营管理平台|病案管理|薪酬.{0,4}系统'),
 ('临床与智慧医院',r'HIS|EMR|PACS|LIS\b|电子病历|互联网医院|智慧医院|智慧病房|智慧医疗|临床决策|远程医疗|病理信息|云胶片|影像云|云影像|医学影像.{0,6}(平台|系统服务|人工智能)|审方系统|处方流转|护理系统|智慧护理|心电网络|诊疗平台|在线问诊|移动护理|数字化病案|无纸化|辅助诊断|数字医院|排队叫号|预约挂号|互联网诊疗|随访平台|诊间结算'),
 ('基础设施与云',r'机房|数据中心|超融合|服务器|存储扩容|存储设备|私有云|云服务|政务云|网络设备|网络改造|无线网络|网络建设|网络升级|信息基础设施|计算资源|信息类设备|信息设备|网络集成|数据备份|虚拟化|核心交换机|桌面云|云桌面|网络专线|专网数字链路|网络及安全|终端安全'),
 ('软件与数据',r'IT运维|信息化|数字化转型|信息管理|信息平台|信息系统|软件|数据治理|数据服务|系统集成|系统建设|业务系统|管理系统|管理平台|互联互通|数据平台|数据中台|人工智能|大模型|大数据|数据采集|系统升级|系统改造|信息技术服务|智慧公卫|数据接口|接口改造|智慧疾控|电子健康|信息互通|信息网络|数字平台|数智化|数字医疗|区块链|数据资源|信息工程|智慧急救|C160[0-9]{5}')]
def category(buyer,name,extra=''):
    if not re.search(HEALTH,buyer+name):return ''
    t=name+' '+extra
    if re.search(r'磁共振|强脉冲光|口腔影像检查|医用气体|气动物流|纯水系统|射线摄影|直线加速器|血管造影|血管介入|变配电|供电系统|内窥镜手术|质子治疗|后勤智能|固定式DR|安防系统|弱电系统|消防|污水|空调|净化|供氧|楼宇|电梯|冷热水|停车场|后勤物业|手术动力|放射治疗计划|气体管道|空气消毒|物流传输|供水系统|排烟|手术显微|血液透析机|水处理系统|内窥镜系统|腹腔镜系统|实验动物|洗涤服务',name) and not re.search('信息化|信息系统|软件',name):return ''
    for tag,p in TAGS:
        if re.search(p,t,re.I):return tag
    return ''


def cqformal(date):
    for p in range(1,251):
        data=fetch(CQ+'gwebsite/api/v1/notices/stable?pi='+str(p)+'&ps=200')['notices']
        if not data:return
        for x in data:
            if x['issueTime'][:10]<date:return
            if 200<=int(x['noticeType'])<300 and re.search(HEALTH,(x['buyerName'] or '')+x['title']):
                yield dict(buyer=x['buyerName'] or '',projectName=x['projectName'] or '',title=x['title'],date=x['issueTime'][:10],sourceUrl=CQ+'#/notices/detail/'+x['id'],amount=float(x['projectBudget'])/10000 if x.get('projectBudget') else None)
    raise ValueError('Pagination limit')


YN='http://www.yngp.com/'
def ynlist(kind='9'):
    for level in [1,2]:
        data=fetch(YN+'api/firstpage/firstpage.gghtlist.svc',dict(TYPE=kind,LEVEL=level))
        if not data['data']:raise ValueError('empty feed')
        yield from data['data']
def ynrows():
    for r in ynlist():
        title=r['BULLETINTITLE']
        if not re.search(HEALTH,title):continue
        ident=r['BULLETIN_ID']
        if not re.fullmatch(r'[\w.-]+',ident):continue
        url=YN+'viewPurchaseInfo.html?sys_purchaseintention_id='+ident
        s=fetch(url,raw=True)
        buyer=title.split('】')[0].strip('【')
        for i,tr in enumerate(re.findall('<tr.*?</tr>',s,re.S|re.I)):
            v=[html.unescape(re.sub('<.*?>','',t)).strip() for t in re.findall('<t[dh].*?>(.*?)</t[dh]>',tr,re.S|re.I)]
            if len(v)<6 or not v[0].isdigit():continue
            yield dict(id='YN-'+ident+'-'+str(i),region='云南',city=r['DISTRICTNAME'],buyer=buyer,name=v[1],date=r['FINISHDAY'][:10],amount=v[4],plan=v[5],url=url,source='云南政府采购网',tag=category(buyer,v[1],v[2][:120]))

