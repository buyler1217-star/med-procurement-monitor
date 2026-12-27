"""Monitor official publication indexes. Keep candidate documents separate from verified funding."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
import json
import re
from pathlib import Path
from sources import fetch

SOURCES = [
    ('财政部医疗能力补助','中央','https://sbs.mof.gov.cn/zxzyzf/ylnlts/'),
    ('财政部公共卫生补助','中央','https://sbs.mof.gov.cn/zxzyzf/ggwsfwbzzj/'),
    ('重庆财政局政府债务','重庆','https://czj.cq.gov.cn/zwgk_268/zfxxgkml/dfzfzw/'),
    ('地方政府债券发行前公告','川渝滇','https://www.celma.org.cn/fxqgg/index.jhtml'),
]
PATTERN = re.compile(r'医疗|医院|医保|卫生|疾控|中医药|专项债券|债券发行计划')

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.current = None
        self.result = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            attrs = dict(attrs)
            self.current = [attrs.get('href',''), attrs.get('title',''), []]
    def handle_data(self, data):
        if self.current:
            self.current[2].append(data)
    def handle_endtag(self, tag):
        if tag == 'a' and self.current:
            self.result.append(self.current)
            self.current = None

def scan(source):
    label, region, base = source
    parser = Links()
    parser.feed(fetch(base, raw=True))
    if not parser.result:
        raise ValueError('页面未返回公告链接')
    rows = []
    for href, title, bits in parser.result:
        title = ' '.join((title or ''.join(bits)).split())
        url = urljoin(base, href)
        stamp = re.search(r'/t?(20\d\d)[/-]?(\d{2})[/-]?(\d{2})(?:/|_)',url)
        if not stamp or urlsplit(url).hostname != urlsplit(base).hostname or not PATTERN.search(title) or len(title)<10:
            continue
        if region=='川渝滇' and not re.search('四川|重庆|云南',title):
            continue
        try:
            published = date(*map(int,stamp.groups()))
        except ValueError:
            continue
        if cutoff <= published <= today:
            rows.append(dict(name=title,url=url,date=str(published),region=region,source=label))
    return rows

def refresh(source):
    label = source[0]
    try:
        rows = scan(source)
        return label, {'status':'已读取', 'checked':now.isoformat(timespec='minutes'), 'rows':rows}
    except Exception:
        return label, {**previous.get(label,{}),'status':'读取异常，保留上次结果','checked':now.isoformat(timespec='minutes')}

if __name__ == '__main__':
    now = datetime.now(timezone(timedelta(hours=8)))
    today = now.date()
    cutoff = today - timedelta(days=365)
    output = Path('data/funding_scan.json')
    previous = json.loads(output.read_text()) if output.exists() else {}
    with ThreadPoolExecutor(4) as pool:
        data = dict(pool.map(refresh,SOURCES))
    pending = output.with_suffix('.tmp')
    pending.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    pending.replace(output)
    print({name:(entry['status'],len(entry.get('rows',[]))) for name,entry in data.items()})
