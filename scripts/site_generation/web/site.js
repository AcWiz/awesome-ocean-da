'use strict';
const $ = id => document.getElementById(id);
const {papers, labels, lastScan} = JSON.parse($('data').textContent);
if (lastScan) $('lastScan').textContent = '最近采集 · ' + lastScan;
const [tasks, methods, applications] = labels;
const perPage = 12;
let page = 1, task = '', saved = new Set(), storageError = false;
try { saved = new Set(JSON.parse(localStorage.getItem('ocean-da:saved') || '[]')); } catch { storageError = true; }
const tab = () => ['#library','#radar','#saved'].includes(location.hash) ? location.hash.slice(1) : 'all';
const el = (tag, text, cls) => {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  if (cls) node.className = cls;
  return node;
};
function link(text, url) {
  const a = el('a', text); a.href = url; a.target = '_blank'; a.rel = 'noopener noreferrer'; return a;
}
function options(id, first, pairs) {
  $(id).add(new Option(first, ''));
  pairs.forEach(([k, v]) => $(id).add(new Option(v, k)));
}
options('methods', '全部路线', Object.entries(methods));
options('applications', '全部场景', Object.entries(applications));
options('year', '全部年份', [...new Set(papers.map(p => p.date.slice(0,4)))].sort().reverse().map(y => [y, y]));
function indexed(p) {
  return [p.title, p.authors.join(' '), p.venue, p.id, p.doi, p.tags.join(' '), p.sources.join(' '), tasks[p.task],
    ...p.methods.map(k => methods[k]), ...p.applications.map(k => applications[k]),
    p.preview, p.analysis && Object.values(p.analysis).join(' ')].join(' ').toLowerCase();
}
papers.forEach(p => {p.index = indexed(p);});
function toggleSave(p, button) {
  if (saved.has(p.id)) saved.delete(p.id); else saved.add(p.id);
  try {localStorage.setItem('ocean-da:saved', JSON.stringify([...saved]));} catch {storageError = true;}
  if (tab() === 'saved') render();
  else { updateSave(p, button); updateTabs(); }
}
function updateSave(p, button) {
  const active = saved.has(p.id);
  button.setAttribute('aria-pressed', active);
  button.title = active ? '取消收藏' : '收藏论文';
  button.setAttribute('aria-label', button.title + '：' + p.title);
  button.innerHTML = `<svg width="19" height="21" viewBox="0 0 20 22" fill="${active ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><path d="M3 2h14v18l-7-5-7 5z"/></svg>`;
}
function card(p) {
  const item = el('article'), meta = el('div', '', 'meta'), button = el('button', '', 'save');
  updateSave(p, button); button.onclick = () => toggleSave(p, button);
  meta.append(el('b', tasks[p.task]), el('time', p.date), el('span', p.venue, 'venue'), button);
  const heading = el('h2'); heading.append(link(p.title, p.url));
  const author = el('div', p.authors.slice(0,4).join(' · ') + (p.authors.length > 4 ? ` 等 ${p.authors.length} 人` : ''), 'authors');
  author.title = p.authors.join(' · ');
  item.append(meta, heading, author);
  if (p.preview) item.append(el('p', p.analysis?.summary || p.preview));
  const tags = el('div', '', 'tags');
  if (!p.note) tags.append(el('span', '待审核', 'pending'));
  else if (tab() !== 'library') tags.append(el('span', '正式馆藏', 'ai'));
  if (p.analysis) tags.append(el('span', p.analysis.by ? '人工编辑' : 'AI 解读', 'ai'));
  if (p.featured) tags.append(el('span','★ 重点关注','pending'));
  if (p.priority) {
    const badge = el('span', `AI 相关性 ${p.priority.score} · ${p.priority.basis}`, 'priority');
    badge.title = p.priority.reason; tags.append(badge);
  }
  for (const text of [...p.methods.map(k => methods[k]), ...p.applications.map(k => applications[k])]) tags.append(el('span', text));
  item.append(tags);
  if (p.analysis) {
    const details = el('details'); details.append(el('summary', '方法、结果与局限'));
    for (const [k, v] of Object.entries({method:'研究方法',evidence:'实验结果',limit:'局限与待验证问题'})) {
      if (p.analysis[k]) details.append(el('p', v + '：' + p.analysis[k]));
    }
    details.append(el('small', `${p.analysis.model || '编辑笔记'} · ${p.analysis.by ? '已由编辑修订，尚未归档。' : '基于摘要生成，未经人工审核，请以原文为准。'}`));
    item.append(details);
  }
  const actions = el('div', '', 'actions');
  if (p.note) actions.append(link('中文笔记 ↗', p.note));
  actions.append(link('阅读原文 ↗', p.url));
  if (p.id.match(/^\d{4}\.\d{4,5}$/)) actions.append(link('PDF ↗', 'https://arxiv.org/pdf/' + p.id));
  if (!p.note) actions.append(el('small', p.sources.join(' · ')));
  if (!p.note && $('showReview').checked) {
    const review = link('审核此文 ↗', 'http://127.0.0.1:8765/#' + encodeURIComponent(p.url));
    review.className = 'review'; review.title = '仅限维护者，请先启动本机审核服务'; actions.append(review);
  }
  item.append(actions); return item;
}
function inTab(p, key) {return key === 'all' || (key === 'saved' ? saved.has(p.id) : (key === 'library') === Boolean(p.note));}
function updateTabs() {
  document.querySelectorAll('[data-tab]').forEach(b => {
    b.setAttribute('aria-pressed', tab() === b.dataset.tab);
    b.querySelector('span').textContent = papers.filter(p => inTab(p, b.dataset.tab)).length;
  });
}
function render() {
  updateTabs();
  const words = $('search').value.toLowerCase().trim().split(/\s+/);
  const rows = papers.filter(p => inTab(p,tab()) && words.every(w => p.index.includes(w)) &&
    (!$('methods').value || p.methods.includes($('methods').value)) &&
    (!$('applications').value || p.applications.includes($('applications').value)) &&
    p.date.startsWith($('year').value) && (!$('notes').checked || p.note || p.analysis));
  $('tasks').replaceChildren();
  for (const [key,text] of Object.entries({'':'全部任务', ...tasks})) {
    const btn = el('button', text); btn.setAttribute('aria-pressed', key === task);
    btn.append(el('span', String(rows.filter(p => !key || key === p.task).length)));
    btn.onclick = () => { task = key; refresh(); };
    $('tasks').append(btn);
  }
  const results = rows.filter(p => !task || p.task === task);
  const sort = $('sort').value;
  results.sort((a,b) => sort === 'priority' ? (b.priority?.score ?? -1) - (a.priority?.score ?? -1) : sort === 'title' ? a.title.localeCompare(b.title) :
    (sort === 'old' ? 1 : -1) * (a.date.localeCompare(b.date) || a.id.localeCompare(b.id)));
  const pages = Math.max(1, Math.ceil(results.length / perPage));
  page = Math.min(page, pages);
  $('count').textContent = `共 ${results.length} 篇论文`;
  $('notice').textContent = tab() === 'radar' ? '来自 arXiv 和 OpenAlex 的自动筛选结果，尚未人工审核。AI 解读仅依据论文摘要。' :
    tab() === 'saved' ? (storageError ? '浏览器限制了本地存储，收藏只在本次打开时有效。' : '收藏保存在当前浏览器中。') : '';
  $('list').replaceChildren(...results.slice((page-1)*perPage,page*perPage).map(card));
  if (!results.length) $('list').append(el('div', tab() === 'saved' && !saved.size ? '点击论文右上角的书签，即可在这里查看。' : '未找到匹配论文。请尝试其他关键词或重置筛选。', 'empty'));
  $('pages').replaceChildren();
  if (pages > 1) {
    const change = (label, delta, disabled) => {
      const btn = el('button', label); btn.disabled = disabled;
      btn.onclick = () => { page += delta; render(); document.querySelector('nav').scrollIntoView(); };
      return btn;
    };
    $('pages').append(change('上一页', -1, page === 1), el('span', `${page} / ${pages}`), change('下一页', 1, page === pages));
  }
}
function refresh() {page = 1; render();}
$('manage').onclick = () => $('adminInfo').showModal();
$('showReview').onchange = render;
$('search').oninput = refresh;
for (const key of ['year','applications','methods','sort','notes']) $(key).onchange = refresh;
$('reset').onclick = () => {
  task = ''; $('search').value = ''; $('notes').checked = false;
  document.querySelectorAll('select').forEach(select => {select.selectedIndex = 0;}); refresh();
};
document.querySelectorAll('[data-tab]').forEach(btn => {btn.onclick = () => {location.hash = btn.dataset.tab;};});
window.onhashchange = refresh;
document.addEventListener('keydown', e => {
  if (e.key === '/' && document.activeElement !== $('search') && !e.ctrlKey && !e.metaKey) {e.preventDefault(); $('search').focus();}
});
render();
// Decorative depth contours and a sampling transect, not scientific observations.
let paths = '';
for (let i=0; i<46; i++) {
  let d='';
  for (let x=0; x<=900; x+=5) {
    const y = -215 + 15*i + 58*Math.sin(x/104 + i/9) + 35*Math.sin(x/55-i/12) + 9*Math.sin(x/27+i/7) - 0.25*(x-400);
    d += `${x ? 'L':'M'}${x} ${y.toFixed(1)}`;
  }
  paths += `<path d="${d}" stroke="#5bd8ca" opacity="${i%5 ? .3 : .64}" stroke-width="${i%5 ? 1 : 1.6}"/>`;
}
const stations = [[335,242],[457,168],[575,199],[683,93],[814,136]];
$('chart').innerHTML = `<g fill="none">${paths}<polyline points="${stations.join(' ')}" stroke="#ffcd84" stroke-dasharray="4 6"/>${stations.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="4" fill="#ffcd84"/><circle cx="${x}" cy="${y}" r="9" stroke="#ffcd84" opacity=".5"/>`).join('')}</g>`;
