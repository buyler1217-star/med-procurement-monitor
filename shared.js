window.monitor = (() => {
  const regions = ['四川', '重庆', '云南'];
  const escape = value => String(value ?? '').replace(/[&<>"']/g, char =>
    ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'})[char]);
  const number = (value, digits = 4) => value.toLocaleString('zh-CN', {maximumFractionDigits: digits});
  const yuan = (value, digits = 2) => typeof value === 'number' ? number(value / 10000, digits) + ' 亿元' : '待核';
  const money = value => typeof value !== 'number' ? '待核' :
    value >= 10000 ? yuan(value, 4) : number(value) + ' 万元';
  const normalize = value => String(value ?? '').normalize('NFKC').replace(/[^\p{L}\p{N}]/gu, '').toLowerCase();
  const urlKey = url => {
    try {
      const parsed = new URL(url);
      return parsed.hostname.toLowerCase() + (parsed.searchParams.has('id')
        ? '/' + parsed.searchParams.get('id') : parsed.pathname + parsed.hash);
    } catch { return String(url ?? ''); }
  };
  const isSameLink = (a, b) => Boolean(a && b && urlKey(a) === urlKey(b));
  function noticeKey(row) {
    if (row.code) return JSON.stringify([row.region, row.code.toUpperCase()]);
    const core = (row.name || '').replace(/[（(](?:第?[一二三四五六七八九十0-9]+次|重招|重新采购)[）)]/g, '');
    return JSON.stringify([row.region, normalize(row.buyer), normalize(core)]);
  }
  function uniqueNotices(rows) {
    const byKey = new Map();
    for (const row of rows) {
      const key = noticeKey(row);
      const previous = byKey.get(key);
      if (!previous || row.date > previous.date || (row.date === previous.date &&
          (Number(Boolean(row.repeat)) > Number(Boolean(previous.repeat)) ||
          Boolean(row.repeat) === Boolean(previous.repeat) && row.url > previous.url))) {
        byKey.set(key, row);
      }
    }
    return [...byKey.values()];
  }
  const intentKnown = rows => rows.filter(row => typeof row.amount === 'number' && !row.hold);
  const noticeKnown = rows => rows.filter(row => typeof row.amount === 'number');
  const sum = rows => rows.reduce((total, row) => total + Math.round(row.amount * 10000), 0) / 10000;
  const detail = url => 'project.html?ref=' + encodeURIComponent(url);
  function external(url, label) {
    return /^https?:\/\//i.test(url || '') ? '<a target="_blank" rel="noopener noreferrer" href="' +
      escape(url) + '">' + escape(label) + '</a>' : '';
  }
  const procurementLink = (view, region, query) => 'index.html?' + new URLSearchParams({
    ...(region ? {region} : {}), ...(query ? {q: query} : {})
  }) + '#' + view;
  const load = path => fetch(path, {cache: 'no-cache'}).then(response => {
    if (!response.ok) throw new Error('HTTP ' + response.status);
    return response.json();
  });
  return {regions, escape, number, yuan, money, normalize, isSameLink, noticeKey, uniqueNotices,
    intentKnown, noticeKnown, sum, detail, external, procurementLink, load};
})();
