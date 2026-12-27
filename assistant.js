(() => {
  const box=document.getElementById('assistant-preview');
  if(!box)return;
  const {load,escape:e,money,detail}=monitor;
  const catalogs=['projects.json','funding.json','tracking.json','prior_intents.json','funding_scan.json'];
  box.innerHTML='<h2>分析助手 · DeepSeek 实验</h2><p>模型接口待配置。可以先验证问题能够找到哪些站内材料。</p>'+
    '<div class="assistant-log" role="log" aria-live="polite">请输入地区、单位或项目关键词。</div>'+
    '<label for="assistant-question">问题</label><textarea id="assistant-question" maxlength="500" placeholder="沐川 项目首次招标是什么时候？"></textarea>'+
    '<div class="assistant-actions"><button type="button" id="assistant-search">检索站内依据</button><button type="button" disabled>发送给 DeepSeek</button></div>';
  let loaded;
  async function catalog() {
    if(!loaded)loaded=Promise.all(catalogs.map(file=>load('data/'+file))).then(([proc,fund,track,prior,scan])=>{
      const stages=[
        ['采购意向',proc.items],['正式招标',proc.notices],['前置意向',Object.values(prior).flat()],
        ['资金',fund.items],['业务追踪',track.cases.flatMap(c=>c.nodes)],['资金待核公告',Object.values(scan).flatMap(s=>s.rows||[])]
      ];
      return stages.flatMap(([stage,rows])=>rows.map(row=>({...row,kind:stage})));
    }).catch(error=>{loaded=null;throw error;});
    return loaded;
  }
  const input=document.getElementById('assistant-question');
  const log=box.querySelector('.assistant-log');
  document.getElementById('assistant-search').onclick=async()=>{
    const q=input.value.trim();
    if(!q){log.textContent='输入项目名或地区后检索。';return;}
    log.textContent='正在检索站内材料…';
    try {
      const terms=q.normalize('NFKC').toLowerCase().match(/[a-z0-9]+|[\u4e00-\u9fff]+/g)||[];
      const datasets=await catalog();
      const tokens=[...new Set(terms.flatMap(t=>t.length>4
        ? Array.from({length:t.length-2},(_,i)=>t.slice(i,i+3)) : [t]).filter(t=>t.length>=2))];
      const scored=datasets.map(x=>{
        const text=[x.region,x.name,x.buyer,x.code,x.city,x.kind].join(' ').normalize('NFKC').toLowerCase();
        const score=tokens.filter(t=>text.includes(t)).length;
        return {x,score};
      }).filter(v=>v.score>0).sort((a,b)=>b.score-a.score||b.x.date?.localeCompare(a.x.date||''));
      const hits=[...new Map(scored.reverse().map(v=>[v.x.url+'|'+v.x.name,v])).values()].reverse().slice(0,8);
      log.innerHTML=hits.length?'<b>检索结果</b><ul>'+hits.map(({x})=>{
        const url=x.kind==='资金'?detail(x.url)+'&fund='+encodeURIComponent(x.name):x.url;
        return '<li>'+e(x.kind)+' · '+e(x.date)+' · <a href="'+e(url)+'">'+e(x.name)+'</a>'+
          (typeof x.amount==='number'?' · '+money(x.amount):'')+'</li>';
      }).join('')+'</ul>':'未找到匹配材料，请试用采购单位或项目简称。';
    } catch {log.textContent='站内材料加载失败，请稍后重试。';}
  };
})();
