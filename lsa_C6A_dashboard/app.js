/* Elite20 C6A 提交数据仪表盘 · 零依赖前端逻辑 */
(function () {
  'use strict';
  const DATA = window.DASHBOARD_DATA || { meta: {}, records: [] };
  const records = DATA.records || [];
  const challenges = Object.keys((window.DASHBOARD_CONFIG && window.DASHBOARD_CONFIG.challenges) || {}) || [];
  const CHALLENGES = challenges.length ? challenges : (function () {
    const s = new Set(records.map(r => r.challenge)); return Array.from(s).sort();
  })();
  const STUDENTS = Array.from(new Set(records.map(r => r.student.student_id))).sort();
  const PAGE_SIZE = 20;
  const state = { page: 1, modalFile: null, modalRecord: null };

  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
  const LABEL = { complete: '✅ 完整', partial: '⚠️ 部分', missing: '❌ 缺失' };
  const CLS = { complete: 's-complete', partial: 's-partial', missing: 's-missing' };

  function statusOf(r) { return r.status; }
  function countByStatus(list, s) { return list.filter(r => statusOf(r) === s).length; }
  function rate(list) { return list.length ? countByStatus(list, 'complete') / list.length : 0; }
  function fmtTime(t) { return t ? String(t).replace('T', ' ').slice(0, 16) : '—'; }
  function pct(x) { return (x * 100).toFixed(1) + '%'; }

  function parseHash() {
    const parts = (location.hash || '#/overview').replace(/^#\/?/, '').split('/').filter(Boolean);
    return { view: parts[0] || 'overview', arg: parts[1] || '', arg2: parts[2] || '' };
  }

  function crumbs(route) {
    const el = $('crumbs');
    const home = '<a data-nav="#/overview">总览</a>';
    if (route.view === 'student') el.innerHTML = home + ' / 学生详情 · ' + esc(route.arg);
    else if (route.view === 'challenge') el.innerHTML = home + ' / 挑战详情 · ' + esc(route.arg);
    else el.innerHTML = '总览';
    el.querySelectorAll('[data-nav]').forEach(a => a.addEventListener('click', () => { location.hash = a.dataset.nav; }));
  }

  function renderKPIs() {
    const c = countByStatus(records, 'complete'), p = countByStatus(records, 'partial'), m = countByStatus(records, 'missing');
    const avg = records.length ? records.reduce((s, r) => s + (r.completeness || 0), 0) / records.length : 0;
    const aiMissing = records.filter(r => (r.missing || []).includes('AI日志')).length;
    const items = [
      ['提交记录', records.length, ''],
      ['完整', c, 'good'],
      ['部分', p, 'warn'],
      ['缺失', m, 'bad'],
      ['整体完整率', pct(rate(records)), 'good'],
      ['平均到位率', pct(avg), ''],
      ['缺 AI日志', aiMissing, 'bad'],
    ];
    $('kpis').innerHTML = items.map(([label, value, cls]) =>
      `<div class="kpi ${cls}"><small>${esc(label)}</small><b>${esc(value)}</b></div>`).join('');
    $('heroBadge').textContent = pct(rate(records));
    $('heroSub').textContent = `共 ${records.length} 条记录 · ${STUDENTS.length} 名学生 × ${CHALLENGES.length} 个挑战 · 姓名统一为 lsa · 权威源：${esc(DATA.meta.source_policy.authoritative_source || '提交文件夹')}`;
  }

  function renderDonut() {
    const c = countByStatus(records, 'complete'), p = countByStatus(records, 'partial'), m = countByStatus(records, 'missing');
    const total = records.length || 1;
    const a = c / total * 100, b = (c + p) / total * 100;
    $('donut').style.background = `conic-gradient(var(--good) 0 ${a}%, var(--warn) ${a}% ${b}%, var(--bad) ${b}% 100%)`;
    $('donutRate').textContent = pct(c / total);
    $('legend').innerHTML = [
      ['var(--good)', '完整', c], ['var(--warn)', '部分', p], ['var(--bad)', '缺失', m]
    ].map(([color, label, n]) => `<div><span class="dot" style="background:${color}"></span>${label}：${n} 条</div>`).join('');
  }

  function renderInsights() {
    const aiMissing = records.filter(r => (r.missing || []).includes('AI日志'));
    const byChallenge = CHALLENGES.map(ch => ({ ch, rs: records.filter(r => r.challenge === ch) }));
    const worst = byChallenge.slice().sort((a, b) => rate(a.rs) - rate(b.rs))[0];
    const best = byChallenge.slice().sort((a, b) => rate(b.rs) - rate(a.rs))[0];
    const rows = [
      `整体完整率 <b>${pct(rate(records))}</b>，但平均必填项到位率更高，说明主要损耗来自“部分提交”而非完全未交。`,
      `缺少 AI日志 的记录 <b>${aiMissing.length}</b> 条，是最集中的必填缺口：工作做了但过程不可追溯，应优先补交。`,
      `挑战间差异不大：${best.ch} 最高 <b>${pct(rate(best.rs))}</b>，${worst.ch} 最低 <b>${pct(rate(worst.rs))}</b>，适合常态化提醒而非单点补救。`,
      `数据口径：真实提交文件夹 > 群文件清单 > 聊天记录；当前数据集为可复现演示数据，接入真实目录后自动重算。`,
    ];
    $('insights').innerHTML = rows.map(x => '<li>' + x + '</li>').join('');
  }

  function statusCell(r) {
    return `<span class="badge ${CLS[r.status]}">${LABEL[r.status]}</span>`;
  }

  function renderHeat() {
    let html = '<thead><tr><th>学生ID</th>' + CHALLENGES.map(c => `<th>${esc(c)}</th>`).join('') + '<th>完整率</th></tr></thead><tbody>';
    STUDENTS.forEach(sid => {
      const rs = records.filter(r => r.student.student_id === sid);
      html += `<tr><td><a data-student="${esc(sid)}">${esc(sid)}</a></td>`;
      CHALLENGES.forEach(ch => {
        const r = rs.find(x => x.challenge === ch);
        const st = r ? r.status : 'missing';
        html += `<td><span class="cell ${CLS[st]}" data-student="${esc(sid)}" data-ch="${esc(ch)}">${st === 'complete' ? '✅' : st === 'partial' ? '⚠️' : '❌'}</span></td>`;
      });
      html += `<td>${pct(rate(rs))}</td></tr>`;
    });
    html += '</tbody>';
    $('heatTable').innerHTML = html;
    $('heatTable').querySelectorAll('[data-student]').forEach(el => {
      el.style.cursor = 'pointer';
      el.addEventListener('click', () => {
        const ch = el.dataset.ch ? '/' + el.dataset.ch : '';
        location.hash = '#/student/' + el.dataset.student + ch;
      });
    });
  }

  function filteredRecords() {
    const q = ($('fSearch').value || '').trim().toLowerCase();
    const ch = $('fChallenge').value, st = $('fStatus').value, sort = $('fSort').value;
    let list = records.filter(r => {
      if (ch && r.challenge !== ch) return false;
      if (st && r.status !== st) return false;
      if (q) {
        const hay = [r.student.student_id, r.student.name, r.challenge, ...r.files.map(f => f.filename)].join(' ').toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
    list = list.slice().sort((a, b) => {
      if (sort === 'time-asc') return (a.submitted_at || '9999').localeCompare(b.submitted_at || '9999');
      if (sort === 'rate-desc') return (b.completeness || 0) - (a.completeness || 0);
      if (sort === 'rate-asc') return (a.completeness || 0) - (b.completeness || 0);
      return (b.submitted_at || '').localeCompare(a.submitted_at || '');
    });
    return list;
  }

  function fileLink(f, rec) {
    if (!f.present) return `<span class="file-link absent" title="缺失">${esc(f.filename)}</span>`;
    return `<span class="file-link" data-file="${esc(f.filename)}" data-id="${esc(rec.student.student_id + '|' + rec.challenge)}">${esc(f.filename)}</span>`;
  }

  function bindFileLinks(root) {
    root.querySelectorAll('[data-file]').forEach(el => el.addEventListener('click', () => {
      const [sid, ch] = el.dataset.id.split('|');
      const rec = records.find(r => r.student.student_id === sid && r.challenge === ch);
      openModal(el.dataset.file, rec);
    }));
  }

  function renderDetail() {
    const all = filteredRecords();
    const pages = Math.max(1, Math.ceil(all.length / PAGE_SIZE));
    if (state.page > pages) state.page = pages;
    const list = all.slice((state.page - 1) * PAGE_SIZE, state.page * PAGE_SIZE);
    let html = '<thead><tr><th>学生ID</th><th>姓名</th><th>挑战</th><th>提交时间</th><th>状态</th><th>到位率</th><th>缺失项</th><th>文件</th></tr></thead><tbody>';
    list.forEach(r => {
      const miss = (r.missing || []).map(m => `<span class="badge miss">${esc(m)}</span>`).join('');
      html += `<tr><td><a data-gostu="${esc(r.student.student_id)}">${esc(r.student.student_id)}</a></td><td>${esc(r.student.name)}</td><td><a data-goch="${esc(r.challenge)}">${esc(r.challenge)}</a></td><td>${fmtTime(r.submitted_at)}</td><td>${statusCell(r)}</td><td>${pct(r.completeness || 0)}</td><td>${miss || '—'}</td><td>${r.files.map(f => fileLink(f, r)).join('<br>')}</td></tr>`;
    });
    html += '</tbody>';
    $('detailTable').innerHTML = html;
    bindFileLinks($('detailTable'));
    $('detailTable').querySelectorAll('[data-gostu]').forEach(el => el.addEventListener('click', () => location.hash = '#/student/' + el.dataset.gostu));
    $('detailTable').querySelectorAll('[data-goch]').forEach(el => el.addEventListener('click', () => location.hash = '#/challenge/' + el.dataset.goch));
    $('pagerInfo').textContent = `第 ${state.page} / ${pages} 页 · 共 ${all.length} 条`;
  }

  function renderStudent(route) {
    const sid = route.arg;
    const rs = records.filter(r => r.student.student_id === sid);
    const focus = route.arg2;
    $('studentTitle').textContent = '学生详情 · lsa（' + sid + '）';
    $('studentSub').textContent = `${rs.length} 条提交记录 · 完整 ${countByStatus(rs, 'complete')} / 部分 ${countByStatus(rs, 'partial')} / 缺失 ${countByStatus(rs, 'missing')} · 完整率 ${pct(rate(rs))}`;
    $('studentCards').innerHTML = rs.map(r => {
      const files = r.files.map(f => `<div class="row"><span>${fileLink(f, r)}</span><span>${f.present ? '<span class="badge s-complete">到位</span>' : '<span class="badge s-missing">缺失</span>'}</span></div>`).join('');
      const miss = (r.missing || []).map(m => `<span class="badge miss">${esc(m)}</span>`).join('');
      return `<div class="challenge-card" ${focus === r.challenge ? 'style="outline:2px solid var(--primary)"' : ''}>
        <h3>${esc(r.challenge)} ${statusCell(r)}</h3>
        <div class="row"><span>提交时间</span><b>${fmtTime(r.submitted_at)}</b></div>
        <div class="row"><span>到位率</span><b>${pct(r.completeness || 0)}</b></div>
        <div class="row"><span>缺失项</span><span>${miss || '—'}</span></div>
        <div style="margin-top:8px">${files}</div>
      </div>`;
    }).join('');
    bindFileLinks($('studentCards'));
  }

  function renderChallenge(route) {
    const ch = route.arg;
    const rs = records.filter(r => r.challenge === ch);
    $('challengeTitle').textContent = '挑战详情 · ' + ch;
    $('challengeSub').textContent = `${rs.length} 名学生 · 完整 ${countByStatus(rs, 'complete')} / 部分 ${countByStatus(rs, 'partial')} / 缺失 ${countByStatus(rs, 'missing')} · 完整率 ${pct(rate(rs))}`;
    let html = '<thead><tr><th>学生ID</th><th>姓名</th><th>提交时间</th><th>状态</th><th>到位率</th><th>缺失项</th><th>文件</th></tr></thead><tbody>';
    rs.forEach(r => {
      html += `<tr><td><a data-gostu="${esc(r.student.student_id)}">${esc(r.student.student_id)}</a></td><td>${esc(r.student.name)}</td><td>${fmtTime(r.submitted_at)}</td><td>${statusCell(r)}</td><td>${pct(r.completeness || 0)}</td><td>${(r.missing || []).map(m => `<span class="badge miss">${esc(m)}</span>`).join('') || '—'}</td><td>${r.files.map(f => fileLink(f, r)).join('<br>')}</td></tr>`;
    });
    $('challengeTable').innerHTML = html + '</tbody>';
    bindFileLinks($('challengeTable'));
    $('challengeTable').querySelectorAll('[data-gostu]').forEach(el => el.addEventListener('click', () => location.hash = '#/student/' + el.dataset.gostu));
  }

  function openModal(filename, rec) {
    state.modalFile = filename; state.modalRecord = rec;
    $('modalTitle').textContent = filename;
    $('modalBody').textContent = [
      '文件名：' + filename,
      '学生：' + rec.student.name + '（' + rec.student.student_id + '）',
      '挑战：' + rec.challenge,
      '提交时间：' + fmtTime(rec.submitted_at),
      '状态：' + LABEL[rec.status],
      '到位率：' + pct(rec.completeness || 0),
      '缺失项：' + ((rec.missing || []).join('、') || '无'),
      '说明：' + rec.notes,
      '',
      '演示数据说明：真实提交物位于提交文件夹；此处下载的是该文件的元数据清单。',
      '接入真实数据请运行 lsa_C6A_automation.py scan --source-dir <目录>。'
    ].join('\n');
    $('modal').classList.remove('hidden');
  }

  function download(name, text, type) {
    const blob = new Blob([text], { type: type || 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href = url; a.download = name; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function wire() {
    $('exportJson').addEventListener('click', () => download('lsa_C6A_submissions.json', JSON.stringify(DATA, null, 2), 'application/json;charset=utf-8'));
    $('modalClose').addEventListener('click', () => $('modal').classList.add('hidden'));
    $('modalDownload').addEventListener('click', () => download(state.modalFile + '.txt', $('modalBody').textContent));
    $('modal').addEventListener('click', e => { if (e.target === $('modal')) $('modal').classList.add('hidden'); });
    ['fSearch', 'fChallenge', 'fStatus', 'fSort'].forEach(id => $(id).addEventListener('input', () => { state.page = 1; renderDetail(); }));
    $('prevPage').addEventListener('click', () => { if (state.page > 1) { state.page--; renderDetail(); } });
    $('nextPage').addEventListener('click', () => { state.page++; renderDetail(); });
    window.addEventListener('hashchange', render);
  }

  function render() {
    const route = parseHash();
    crumbs(route);
    ['overview', 'student', 'challenge'].forEach(v => $('view-' + v).classList.toggle('hidden', route.view !== v));
    if (route.view === 'student') renderStudent(route);
    else if (route.view === 'challenge') renderChallenge(route);
    else { renderKPIs(); renderDonut(); renderInsights(); renderHeat(); renderDetail(); }
    window.scrollTo(0, 0);
  }

  function init() {
    $('fChallenge').innerHTML += CHALLENGES.map(c => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
    wire();
    render();
  }
  init();
})();
