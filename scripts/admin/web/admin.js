'use strict';
const $ = id => document.getElementById(id);
const el = (tag, text = '', cls = '') => {
  const node = document.createElement(tag);
  node.textContent = text; node.className = cls; return node;
};
function btn(label, run, cls = '') {
  const b = el('button', label, cls); b.type = 'button'; b.onclick = run; return b;
}
function link(label, url) {
  const a = el('a', label);
  if (/^https:\/\/(arxiv\.org|doi\.org|github\.com)\//.test(url)) a.href = url;
  a.target = '_blank'; a.rel = 'noopener noreferrer'; return a;
}
const fmt = iso => new Date(iso).toLocaleString('zh-CN', {hour12:false});
const desc = r => ({...r.analysis, ...r.editor});
const subject = r => desc(r).task || r.task;
const item = r => ({url:r.paper_url, version:r.version});
const tier = v => v == null ? -1 : v >= 90 ? 90 : v >= 75 ? 75 : v >= 60 ? 60 : 0;
const ranks = {'-1':'暂未评分', 90:'优先收录', 75:'建议审核', 60:'一般相关', 0:'低相关'};
let rows=[], rejected=[], labels=[], view='pending', active='', page=0, visible=[], chosen = new Set();
let loading=false, sending=false, pending=localStorage.getItem('oda-pending') || '', timer;
let requested = location.hash ? decodeURIComponent(location.hash.slice(1)) : '';
const size=10;
function banner(text, error=false) {
  $('banner').textContent = text; $('banner').hidden = !text; $('banner').className = error ? 'error' : '';
}
function loggedIn(yes) {
  $('loginPanel').hidden = yes; $('console').hidden = $('account').hidden = !yes;
  if (!yes) {clearTimeout(timer); $('dialog').close(); rows=[]; rejected=[]; chosen.clear(); $('list').replaceChildren(); $('paper').replaceChildren();}
}
async function api(route, data={}) {
  const res = await fetch('/'+route, {method:'POST', headers:{'Content-Type':'application/json','X-Ocean-DA':'console'}, body:JSON.stringify(data)});
  const value = await res.json();
  if (res.status===401) loggedIn(false);
  if (!res.ok || value.error) throw new Error(value.error || '请求失败，请重试。');
  return value;
}
async function reload() {
  if (loading) return;
  loading=true; $('reload').disabled=true; banner('正在从 GitHub 同步审核队列…');
  try {
    const data = await api('queue');
    rows = data.rows; rejected = data.rejected; labels = data.labels; chosen.clear();
    $('summary').textContent = `最近采集 ${fmt(data.collected)}　·　${rows.filter(r=>r.analysis).length} 篇有 AI 解读　·　${rows.filter(r=>r.priority).length} 篇已评分`;
    if ($('task').options.length === 1) for (const [k,v] of Object.entries(labels[0])) $('task').add(new Option(v,k));
    banner('');
    if (requested) {
      if (rows.some(r => r.paper_url===requested)) {view='pending'; active=requested; page=Math.floor(filtered().findIndex(r=>r.paper_url===active)/size);}
      else banner('此文不在待审队列中，可能已处理或被更新。');
      requested=''; history.replaceState(null,'',location.pathname);
    }
    render();
  } catch(e){banner(e.message,true);}
  finally {loading=false;$('reload').disabled=false;}
}
function filtered() {
  const words=$('q').value.toLowerCase().trim().split(/\s+/);
  const candidates = view==='archive' ? rejected : rows;
  const result=candidates.filter(r=>{
    const hay=[r.title,...r.authors,r.doi,r.arxiv,r.venue,desc(r).summary].join(' ').toLowerCase();
    return (view!=='focus'||r.featured) && words.every(w=>hay.includes(w)) &&
      (!$('task').value||subject(r)===$('task').value) &&
      (!$('filter').value || Boolean(r.analysis)===($('filter').value==='done')) &&
      (!$('range').value || tier(r.priority?.score)===Number($('range').value));
  });
  const sort=$('sort').value;
  return result.sort((a,b)=>(sort==='score' ? (b.priority?.score??-1)-(a.priority?.score??-1) : 0) ||
    (sort==='old'?1:-1)*a.published_date.localeCompare(b.published_date));
}
function reset() {
  for(const key of ['task','filter','range','q']) $(key).value='';
  $('sort').value='score'; changed();
}
function changed(){chosen.clear(); page=0;active='';render();}
function badge(r) {
  const v=r.priority?.score;
  const node=el('span',v==null?'未评分':`${v} 分`,'pill '+(v>=90?'high':v>=75?'mid':'low'));
  node.title=r.priority?.reason||'暂未评分';return node;
}
function selection() {
  const n=chosen.size;
  $('total').textContent=`${filtered().length} 篇　·　已选 ${n}`;
  $('all').checked=!!visible.length&&visible.every(r=>chosen.has(r));
  $('all').indeterminate=!$('all').checked&&visible.some(r=>chosen.has(r));
  $('all').disabled=!visible.length;$('unselect').hidden=!n;
  const batch=$('batch');batch.hidden=!n;batch.replaceChildren();
  if (!n) return;
  const add=(name, action, cls='')=>batch.append(btn(name,()=>confirmAction(action,[...chosen]),cls));
  if(view==='archive') add('批量恢复','restore','main');
  else {add('批量通过','approve','main');add('批量拒绝','reject','warn');add('批量分析','analyze');add('重点关注','feature');}
}
function render() {
  const results=filtered();
  document.querySelectorAll('[data-view]').forEach(b=>{
    b.setAttribute('aria-pressed',view===b.dataset.view);
    b.querySelector('b').textContent=({pending:rows.length,focus:rows.filter(r=>r.featured).length,archive:rejected.length})[b.dataset.view];
  });
  page=Math.max(0,Math.min(page,Math.ceil(results.length/size)-1));
  visible=results.slice(page*size,page*size+size);
  const selected=visible.find(r=>r.paper_url===active)||visible[0]; active=selected?.paper_url||'';
  const list=$('list');list.replaceChildren();
  if(!visible.length)list.append(el('div','没有匹配的记录。','empty'));
  for(const r of visible){
    const entry=el('div','','entry'+(r===selected?' on':''));
    const check=el('input');check.type='checkbox';check.checked=chosen.has(r);check.setAttribute('aria-label','选择 '+r.title);
    check.onchange=()=>{if(check.checked)chosen.add(r);else chosen.delete(r);selection();};
    const b=btn((r.featured?'★ ':'')+r.title,()=>{
      active=r.paper_url;list.querySelectorAll('.entry').forEach(x=>x.classList.toggle('on',x===entry));
      detail(r);if(innerWidth<970)$('paper').scrollIntoView({block:'start'});
    });
    const meta=el('span','','row');meta.append(badge(r),el('span',r.published_date),el('span',r.analysis?'AI 已分析':'未分析'));
    b.append(meta);entry.append(check,b);list.append(entry);
  }
  list.scrollTop=0;
  if(visible.indexOf(selected)>2) list.scrollTop=list.querySelector('.on').offsetTop-list.firstElementChild.offsetTop;
  $('page').textContent=`${page+1} / ${Math.max(1,Math.ceil(results.length/size))}`;
  $('prev').disabled=!page;$('next').disabled=(page+1)*size>=results.length;
  selection(); detail(selected);
}
function showSections(parent,a) {
  for(const [k,title] of Object.entries({summary:'一句话总结',method:'研究方法',evidence:'实验结果',limit:'局限与待验证问题'})){
    if(a[k])parent.append(el('h3',title),el('p',a[k]));
  }
}
function detail(r) {
  const panel=$('paper');panel.replaceChildren();
  if(!r){panel.append(el('div','选择一篇论文查看详情。','empty'));return;}
  const a=desc(r),meta=el('div','','row');
  meta.append(el('span',labels[0][subject(r)],'label'),el('small',r.published_date+' · '+r.venue),link('阅读原文 ↗',r.paper_url));
  panel.append(meta,el('h2',r.title),el('div',r.authors.join(' · ')||'缺少作者，请编辑补充。','hint'),el('div', [r.arxiv&&'arXiv: '+r.arxiv,r.doi&&'DOI: '+r.doi].filter(Boolean).join('　'),'hint'));
  const tags=el('div','','tags');
  for(const label of [...(a.methods||r.methods).map(k=>labels[1][k]),...(a.applications||r.applications).map(k=>labels[2][k])])tags.append(el('span',label,'pill'));
  panel.append(tags);
  if(r.priority){
    const score=el('div','','score'); const x=r.priority;
    score.append(el('b',`AI 相关性 ${x.score} / 100　·　${ranks[tier(x.score)]}`),el('p',x.reason),el('small',`${x.model} · ${x.basis} · 不代表论文质量或审核结论`));panel.append(score);
  }
  const bar=el('div','','actions');
  const add=(name,action,cls='')=>bar.append(btn(name,()=>confirmAction(action,[r]),cls));
  if(view==='archive'){
    panel.append(el('h3',`拒绝原因 · ${r.rejected_at}`),el('p',r.reason));add('恢复至待审','restore','main');
  }else{
    add('审核通过','approve','main');add('拒绝收录','reject','warn');bar.append(btn('编辑信息',()=>edit(r)));
    add(r.analysis?'重新分析':'AI 分析','analyze');add(r.featured?'★ 取消关注':'☆ 重点关注',r.featured?'unfeature':'feature','star');
  }
  panel.append(bar);showSections(panel,a);
  if(a.model||a.by)panel.append(el('small',[a.model&&a.model+' 摘要解读',a.by&&a.by+' 编辑于 '+a.date,'请核对原文'].filter(Boolean).join(' · ')));
  if(!a.summary) panel.append(el('p','尚无中文总结。可以先预览 AI 解读，或直接填写人工总结。','hint'));
  if(view!=='archive'){
    const extra=el('div'),actions=el('div','','actions');
    for(const [name,route] of [['查看原始摘要','abstract'],['预览 AI 解读','preview']]){
      const b=btn(name, async()=>{
        actions.querySelectorAll('button').forEach(n=>n.disabled=true);
        extra.replaceChildren(el('p',route==='preview'?'Athena 正在读取摘要并调用 MiniMax…':'正在通过 Athena 读取摘要…','hint'));
        try {
          const data=await api(route,item(r));extra.replaceChildren();
          if(data.analysis){
            extra.append(el('h3',`预览 · ${data.analysis.model} · 尚未保存`));showSections(extra,data.analysis);
            extra.append(btn('带入编辑器',()=>edit(r,data.analysis)));
          }
          extra.append(el('h3','原始摘要'),el('div',data.abstract,'details'));
        }catch(e){extra.replaceChildren(el('p',e.message,'hint'));}
        finally{actions.querySelectorAll('button').forEach(n=>n.disabled=false);}
      });actions.append(b);
    }
    panel.append(actions,el('div','预览会调用一次模型，不自动保存。','hint'),extra);
  }
  const provenance=el('details');provenance.append(el('summary','采集依据'),el('p',r.queries.join(' · ')),el('small',r.signals.join(' · ')));panel.append(provenance);
}
function field(label,value,kind='textarea',required=true,max=600){
  const group=el('label',label,'field'), input=el(kind==='textarea'?'textarea':'input');
  if(kind!=='textarea') input.type=kind;
  input.required=required;input.maxLength=max;input.value=value||'';group.append(input);$('fields').append(group);return input;
}
function modal(title,label,done){
  $('fields').replaceChildren();$('issue').textContent='';$('modalTitle').textContent=title;
  $('submit').textContent=label;$('submit').hidden=!done;$('cancel').textContent=done?'取消':'关闭';
  $('form').onsubmit=async e=>{
    e.preventDefault(); if(sending||!done)return;
    $('issue').textContent='';sending=true;$('submit').disabled=$('cancel').disabled=$('close').disabled=true;
    $('submit').textContent='正在验证…';
    try{
      if(pending)throw new Error('上一任务尚未结束，请稍后再试。');
      const payload=done();const res=await api('submit',payload);
      pending=res.name;localStorage.setItem('oda-pending',pending);$('dialog').close();chosen.clear();render();track();
    }catch(e){$('issue').textContent=e.message;}
    finally{sending=false;$('submit').disabled=$('cancel').disabled=$('close').disabled=false;$('submit').textContent=label;}
  };
  $('dialog').showModal();$('dialog').scrollTop=0;
}
function confirmAction(action, selected){
  const titles={approve:'审核通过',reject:'拒绝收录',feature:'重点关注',unfeature:'取消关注',restore:'恢复至待审',analyze:'AI 分析'};
  const help={approve:'请逐篇核对原文与总结。确认后将生成正式笔记并公开发布。',reject:'候选将移至已拒绝列表，后续采集会跳过。拒绝原因会公开，可恢复。',feature:'关注标记将显示在公开站点，不会改变审核状态。',unfeature:'将移除公开的关注标记。',restore:'恢复后将重新出现在待审列表，不会直接进入正式馆藏。',analyze:'会使用 MiniMax 重新分析所选摘要并发布结果，不会自动收录。已有人工编辑保留；缺少摘要时跳过。'};
  const max=action==='analyze'?8:20;
  if(selected.length>max){banner(`一次最多处理 ${max} 篇，请减少选择。`,true);$('banner').scrollIntoView();return;}
  const summaries=[];let reason;
  modal(`${titles[action]} · ${selected.length} 篇`,'确认'+titles[action],()=>({action,items:selected.map((r,i)=>{
    const value=item(r);
    if(action==='approve'||action==='reject'){
      value.comment=(reason||summaries[i]).value.trim();
      if(!value.comment)throw new Error('请填写有效的总结或原因。');
      if(action==='approve'&&!r.authors.length)throw new Error('有论文缺少作者，请先补充。');
    }
    return value;
  })}));
  $('fields').append(el('p',help[action],'hint'));
  selected.forEach((r,i)=>{
    const line=el('p','','reviewitem');line.append(link(`${i+1}. ${r.title} ↗`,r.paper_url));$('fields').append(line);
    if(action==='approve') summaries.push(field('确认后发布的一句话总结',desc(r).summary));
  });
  if(action==='reject')reason=field('拒绝原因（本批共用）','');
}
function edit(r,preview){
  const a=desc(r),draft=preview||a,inputs={},sets={};
  modal('编辑候选信息','保存并发布',()=>{
    const patch={};
    for(const [key,input] of Object.entries(inputs)){
      const value=input.value.trim();
      if(key==='authors'){
        const names=value.split('\n').map(x=>x.trim()).filter(Boolean);
        if(!names.length)throw new Error('请填写作者。');
        if(JSON.stringify(names)!==JSON.stringify(r.authors))patch.authors=names;
      }else if(value!==(a[key]??r[key]??''))patch[key]=value;
    }
    for(const [key,choices] of Object.entries(sets)){
      const active=choices.filter(b=>b.checked).map(b=>b.value);
      if(active.length<1||active.length>6)throw new Error('技术路线、应用场景分别选择 1 至 6 项。');
      if(JSON.stringify([...active].sort())!==JSON.stringify([...(a[key]||r[key])].sort()))patch[key]=active;
    }
    if(!Object.keys(patch).length)throw new Error('尚未修改任何内容。');
    return {action:'edit',items:[{...item(r),patch}]};
  });
  $('fields').append(el('p','编辑内容将公开展示。保存后仍为待审核，人工改动优先于后续模型结果。','hint'));
  inputs.title=field('论文标题',r.title,'text',true,800);inputs.authors=field('作者（每行一位）',r.authors.join('\n'),'textarea',true,12000);inputs.venue=field('发表场所',r.venue,'text',true,400);
  const task=el('label','研究任务','field');inputs.task=el('select');task.append(inputs.task);$('fields').append(task);
  for(const [k,v] of Object.entries(labels[0]))inputs.task.add(new Option(v,k));inputs.task.value=draft.task||r.task;
  for(const [i,key,name] of [[1,'methods','技术路线'],[2,'applications','应用场景']]){
    const checks=el('div','','checks');sets[key]=[];$('fields').append(el('h3',name),checks);
    for(const [k,v] of Object.entries(labels[i])){
      const label=el('label'),box=el('input');box.type='checkbox';box.value=k;box.checked=(draft[key]||r[key]).includes(k);
      label.append(box,v);checks.append(label);sets[key].push(box);
    }
  }
  for(const [k,label] of Object.entries({summary:'中文总结',method:'研究方法',evidence:'实验结果',limit:'局限与待验证问题'})) inputs[k]=field(label,draft[k],'textarea',false);
}
function collect(){
  let days, limit, backfill;
  modal('手动采集','启动采集',()=>({action:'collect',days:Number(days.value),limit:Number(limit.value),backfill:backfill.checked}));
  days=field('回溯天数（1–730）',45,'number'); days.min=1;days.max=730;
  limit=field('AI 解读上限（0–40，0 表示不调用模型）',8,'number');limit.min=0;limit.max=40;
  backfill=el('input');backfill.type='checkbox';backfill.checked=true;const label=el('label');label.append(backfill,' 轮查历史 30 天窗口');$('fields').append(label);
}
const states={success:'成功',failure:'失败',queued:'排队中',in_progress:'执行中',pending:'等待中',cancelled:'已取消',skipped:'跳过',timed_out:'超时'};
async function showJobs(){
  modal('最近任务','',null);$('fields').append(el('p','正在读取 GitHub Actions…'));
  const box=el('div');$('fields').replaceChildren(box);box.append(el('p','正在读取 GitHub Actions…'));
  try{
    const jobs=await api('jobs');box.replaceChildren();
    for(const j of jobs){const line=el('div','','jobrow');line.append(link(j.name+' ↗',j.url),el('time',fmt(j.created)),el('span',states[j.status]||j.status,'pill'));box.append(line);}
  }catch(e){box.textContent=e.message;}
}
async function track(attempt=0){
  clearTimeout(timer);if(!pending)return;
  const status=$('job');status.hidden=false;status.textContent=`${pending} · 已提交，正在查询 GitHub…`;
  try{
    const match=(await api('jobs')).find(j=>j.name.startsWith(pending));
    if(match){
      status.textContent=`${pending} · ${states[match.status]||match.status}`;status.append(link('查看运行详情 ↗',match.url));
      if(!['in_progress','pending','queued','waiting','requested'].includes(match.status)){
        pending='';localStorage.removeItem('oda-pending');await reload();return;
      }
    }else if(attempt>8){status.textContent='没有找到对应任务，请在任务记录中核对。';pending='';localStorage.removeItem('oda-pending');return;}
  }catch(e){status.textContent=e.message;}
  if(pending&&attempt<300)timer=setTimeout(()=>track(attempt+1),8000);
}
$('prev').onclick=()=>{page--;render();};$('next').onclick=()=>{page++;render();};
$('unselect').onclick=()=>{chosen.clear();render();};
$('all').onchange=()=>{for(const r of visible){if($('all').checked)chosen.add(r);else chosen.delete(r);}render();};
$('q').oninput=changed;for(const k of ['sort','task','filter','range'])$(k).onchange=changed;
$('clear').onclick=reset;document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{view=b.dataset.view;reset();});
$('reload').onclick=reload;$('collect').onclick=collect;$('runs').onclick=showJobs;
$('cancel').onclick=$('close').onclick=()=>$('dialog').close();$('dialog').oncancel=e=>{if(sending)e.preventDefault();};
$('logout').onclick=async()=>{await api('logout');loggedIn(false);banner('已退出工作台。');};
async function start(login){
  $('login').disabled=true;
  if(login)banner('正在验证 GitHub 仓库管理员权限…');
  try{await api(login?'login':'session');loggedIn(true);await reload();if(pending)track();}
  catch(e){loggedIn(false);if(login)banner(e.message,true);}
  finally{$('login').disabled=false;}
}
$('login').onclick=()=>start(true);start(false);
