const aiPriceLabels = {
  system_review_cost: 'Review · key hệ thống (credit/lần)', personal_review_cost: 'Review · key cá nhân (credit/lần)',
  system_improve_cost: 'Cải tiến · key hệ thống (credit/lần)', personal_improve_cost: 'Cải tiến · key cá nhân (credit/lần)',
  system_response_cost: 'Phản hồi reviewer · key hệ thống (credit/lần)', personal_response_cost: 'Phản hồi reviewer · key cá nhân (credit/lần)',
};
const assistanceDrafts = new Map();
let tokenFilters = {};
const usageNumber = value => value == null ? 'Chưa có' : adminNumber(value);
function renderAssistancePanel(paper, running) {
  const root = $('#paper-assistance-panel'), draft = assistanceDrafts.get(paper.id) || {};
  root.innerHTML = `<details class="panel account-section"><summary>Chủ đề & từ khóa</summary><form id="paper-metadata" class="account-form"><label>Chủ đề<input name="topic" maxlength="200" value="${escapeHtml(paper.topic || '')}"></label><label>Từ khóa (ngăn cách bằng dấu phẩy)<input name="keywords" value="${escapeHtml((paper.keywords || []).join(', '))}"></label><button class="button button-ghost">Lưu chủ đề & từ khóa</button></form></details>
    <section class="panel account-section"><h3>AI hỗ trợ chỉnh sửa</h3><p>Nhận đề xuất cải tiến, đoạn viết lại và kế hoạch sửa bài; bản PDF gốc được giữ nguyên. Có thể đưa ý kiến reviewer để AI phân tích và soạn phản hồi từng điểm.</p>
    <form id="assistance-form" class="account-form"><label>Tác vụ<select name="task_kind"><option value="improve">Gợi ý cải tiến bản thảo</option><option value="response">Phân tích phản hồi reviewer</option></select></label>
    <label>Nội dung yêu cầu / ý kiến reviewer<textarea name="user_input" rows="7" maxlength="24000" placeholder="Dán nhận xét reviewer hoặc yêu cầu chỉnh sửa…">${escapeHtml(draft.user_input || '')}</textarea></label>
    <label>Nạp ý kiến từ file .txt hoặc .md (24 KB)<input type="file" name="comments_file" accept=".txt,.md,text/plain,text/markdown"></label>
    <label>Sử dụng<select name="billing_mode"><option value="system">Key hệ thống</option><option value="personal" ${state.user?.has_gemini_key ? '' : 'disabled'}>Key cá nhân</option></select></label>
    <p data-assistance-price></p><p class="account-muted">${publicConfig.assistance_context_mode === 'retrieval' ? 'Góp ý dựa trên đoạn được AI chọn; chưa đánh giá toàn văn.' : 'AI đọc toàn văn bản thảo để góp ý.'} Lỗi xử lý được hoàn credit. Bản thảo và nhận xét được gửi tới Gemini.</p>
    <button class="button button-primary" ${running ? 'disabled' : ''}>${running ? 'Đang có tác vụ AI…' : 'Chạy AI hỗ trợ'}</button></form></section>`;
  const metadata = $('#paper-metadata');
  metadata.onsubmit = e => {e.preventDefault(); withBusy($('button', metadata), async () => {
    await api(`/api/papers/${paper.id}/metadata`, jsonRequest('PATCH', {topic:metadata.elements.topic.value, keywords:metadata.elements.keywords.value.split(',').map(k => k.trim()).filter(Boolean)}));
    toast('Đã lưu chủ đề và từ khóa.');
  });};
  const form = $('#assistance-form');
  form.elements.task_kind.value = draft.task_kind || 'improve';
  form.elements.billing_mode.value = draft.billing_mode === 'personal' && state.user?.has_gemini_key ? 'personal' : 'system';
  function update() {
    const values = {task_kind:form.elements.task_kind.value, user_input:form.elements.user_input.value, billing_mode:form.elements.billing_mode.value};
    assistanceDrafts.set(paper.id, values);
    form.elements.user_input.required = values.task_kind === 'response';
    $('[data-assistance-price]', form).textContent = `Phí: ${publicConfig[values.billing_mode + '_' + values.task_kind + '_cost']} credit / lần · Số dư ${state.user.credits} credit`;
  }
  form.oninput = update; update();
  form.elements.comments_file.onchange = async () => {
    const file = form.elements.comments_file.files[0]; if (!file) return;
    if (!/\.(txt|md)$/i.test(file.name) || file.size > 24000) { toast('Chọn file .txt/.md tối đa 24 KB.', 'error'); return; }
    form.elements.user_input.value = await file.text(); update();
  };
  form.onsubmit = e => {e.preventDefault(); withBusy($('button', form), async () => {
    update(); const draft = assistanceDrafts.get(paper.id);
    if (new TextEncoder().encode(draft.user_input).length > 24000) throw new Error('Nội dung tối đa 24 KB UTF-8.');
    const requestKey = JSON.stringify([paper.id, draft]);
    if (!state.reviewRequests.has(requestKey)) state.reviewRequests.set(requestKey, crypto.randomUUID());
    const data = new FormData(); Object.entries(draft).forEach(([k,v]) => data.set(k,v));
    data.set('request_id',state.reviewRequests.get(requestKey));
    data.set('expected_cost',publicConfig[draft.billing_mode + '_' + draft.task_kind + '_cost']);
    const captcha = await captchaToken('review');
    const job = await api(`/api/papers/${paper.id}/review`, {method:'POST',body:data,headers:{'X-Captcha-Token':captcha}});
    state.reviewRequests.delete(requestKey); state.watchedReviews.add(job.review_id);
    toast('Đã nhận tác vụ AI hỗ trợ.'); await refreshAccount(); await loadPapers(); await openPaper(paper.id); startWorkspacePolling();
  });};
}

function usageCards(s) {
  return `<div class="admin-metrics">${adminCard('Tổng token được báo cáo',adminNumber(s.total_tokens),`${s.calls} lần gọi · ${s.unknown_calls} lần chưa rõ tổng`)}${adminCard('Input / Output',`${adminNumber(s.input_tokens)} / ${adminNumber(s.output_tokens)}`)}${adminCard('Thinking / Cached',`${adminNumber(s.thought_tokens)} / ${adminNumber(s.cached_tokens)}`,`Tool: ${adminNumber(s.tool_tokens)} · Cached không cộng thêm`)}${adminCard('Tác vụ chưa có dữ liệu token',adminNumber(s.jobs_without_usage),'Gồm lịch sử cũ, chưa gọi AI hoặc lỗi kết nối')}</div>`;
}
async function renderTokenUsage(root) {
  root.insertAdjacentHTML('beforeend', `<section class="panel account-section"><form id="token-filter" class="admin-toolbar"><label>User ID<input name="user_id" type="number" min="1" value="${escapeHtml(tokenFilters.user_id || '')}"></label><label>Bài ID<input name="paper_id" type="number" min="1" value="${escapeHtml(tokenFilters.paper_id || '')}"></label><label>Từ ngày UTC<input name="start" type="date"></label><label>Đến ngày UTC<input name="end" type="date"></label><button class="button button-primary">Xem token</button></form><div id="token-results"></div></section>`);
  const form = $('#token-filter',root), results = $('#token-results',root); let page = 1;
  async function load() {
    const params = new URLSearchParams(new FormData(form)); [...params].forEach(([k,v]) => {if (!v) params.delete(k);}); tokenFilters = Object.fromEntries(params); params.set('page',page);
    const data = await api('/api/admin/ai-usage?' + params); if (!results.isConnected) return;
    results.innerHTML = usageCards(data.summary) + adminTable(['User / Bài / Lượt','Tác vụ / Model','Input','Output','Thinking','Cached','Tool','Tổng','Ngày UTC'], data.items.map(r => [
      `${escapeHtml(r.email || 'User #' + r.user_id)}<br><button class="text-button" data-admin-paper="${r.paper_id}">#${r.paper_id} ${escapeHtml(r.title || '(bài đã xóa)')}</button><br>Lượt #${r.review_id} · API ${r.call_index}`,
      `${escapeHtml(r.task_kind)} · ${escapeHtml(r.billing_mode)}<br>${escapeHtml(r.model)}`,...['input_tokens','output_tokens','thought_tokens','cached_tokens','tool_tokens','total_tokens'].map(k=>usageNumber(r[k])),adminDate(r.created_at)])) + adminPager(data);
    $('[data-admin-prev]',results).onclick = () => {page--; load().catch(e=>toast(e.message,'error'));};
    $('[data-admin-next]',results).onclick = () => {page++; load().catch(e=>toast(e.message,'error'));}; wireAdminPapers(results);
  }
  form.onsubmit = e => {e.preventDefault(); page=1; withBusy($('button',form),load);}; await load();
}
function wireAdminPapers(root) {
  $$('[data-admin-paper]',root).forEach(b=>b.onclick=()=>withBusy(b,()=>openAdminPaper(Number(b.dataset.adminPaper))));
}
async function renderAdminPapers(root) {
  root.insertAdjacentHTML('beforeend', `<section class="panel account-section"><form id="all-paper-filter" class="admin-toolbar"><label>Tìm kiếm<input name="q" maxlength="200" placeholder="Tiêu đề, tác giả, email, abstract"></label><label>Keyword<input name="keyword" maxlength="100"></label><label>Chủ đề<input name="topic" maxlength="200" placeholder="Chủ đề, tiêu đề, abstract"></label><label>User ID<input name="user_id" type="number" min="1"></label><label>Trạng thái<select name="status"><option value="">Tất cả</option><option value="reviewed">Đã review</option><option value="reviewing">Đang xử lý</option><option value="pending">Chờ review</option><option value="failed">Lỗi</option></select></label><label>Từ ngày UTC<input name="start" type="date"></label><label>Đến ngày UTC<input name="end" type="date"></label><button class="button button-primary">Tìm bài báo</button></form><div id="all-paper-results"></div></section>`);
  const form = $('#all-paper-filter',root), results=$('#all-paper-results',root); let page=1;
  async function load() {
    const params=new URLSearchParams(new FormData(form)); [...params].forEach(([k,v])=>{if(!v)params.delete(k);}); params.set('page',page);
    const data=await api('/api/admin/reports/papers?'+params); if (!results.isConnected) return;
    results.innerHTML=adminTable(['Bài báo','Tài khoản','Chủ đề / Keywords','Trạng thái','Ngày upload'],data.items.map(r=>[
      `<button class="text-button" data-admin-paper="${r.id}">#${r.id} ${escapeHtml(r.title)}</button>`, r.owner_id ? userLink(r) : 'Chưa gán tài khoản', `${escapeHtml(r.topic || 'Chưa gán')}<small>${escapeHtml(JSON.parse(r.keywords || '[]').join(', '))}</small>`,escapeHtml(statusLabel(r.status)),adminDate(r.uploaded_at)]))+adminPager(data);
    $('[data-admin-prev]',results).onclick=()=>{page--;load().catch(e=>toast(e.message,'error'));}; $('[data-admin-next]',results).onclick=()=>{page++;load().catch(e=>toast(e.message,'error'));}; wireAdminPapers(results);wireAdminUsers(results);
  }
  form.onsubmit=e=>{e.preventDefault();page=1;withBusy($('button',form),load);}; await load();
}
async function openAdminPaper(id) {
  const p=await api(`/api/admin/papers/${id}`);
  state.selectedPaper = null;
  $('#detail-status').textContent='Quản trị · '+statusLabel(p.status);
  $('#drawer-body').innerHTML=`<h2>${escapeHtml(p.title)}</h2><p>${escapeHtml(p.authors)}</p><p>${escapeHtml(p.owner?.email || 'Chưa gán tài khoản')} · ${p.page_count} trang</p><p>Chủ đề: ${escapeHtml(p.topic || 'Chưa gán')} · ${escapeHtml(p.keywords.join(', '))}</p><p>${escapeHtml(p.abstract)}</p><a class="button button-ghost" href="/api/admin/papers/${id}/file" target="_blank" rel="noopener">Mở PDF</a>${usageCards(p.usage)}<h3>Lịch sử review / Hỗ trợ AI</h3>${p.reviews.map(r=>`<details class="panel account-section"><summary>#${r.id} · ${escapeHtml(r.review_type_name)} · ${escapeHtml(r.status)} · ${r.credit_cost} credit ${r.refunded?'(đã hoàn)':''}</summary><p>${escapeHtml(r.model)} · ${adminDate(r.created_at)} · ${escapeHtml(r.context_mode)}</p>${r.user_input?`<h4>Yêu cầu / Nhận xét reviewer</h4><pre class="admin-paper-source">${escapeHtml(r.user_input)}</pre>`:''}<article class="report-markdown">${markdownToHtml(r.report_markdown || r.error || 'Đang xử lý')}</article></details>`).join('') || '<p>Chưa có lượt AI.</p>'}<h3>Kiểm tra định dạng</h3>${p.format_checks.map(f=>`<details class="panel account-section"><summary>#${f.id} · ${escapeHtml(f.profile.name)} · ${escapeHtml(f.status)} · ${f.credit_cost || 0} credit${f.refunded ? ' (đã hoàn)' : ''}</summary><pre class="admin-paper-source">${escapeHtml(JSON.stringify(f.result || f.error,null,2))}</pre></details>`).join('') || '<p>Chưa kiểm tra định dạng.</p>'}`;
  $('#detail-drawer').classList.add('open');$('#detail-drawer').setAttribute('aria-hidden','false');$('#drawer-backdrop').classList.add('open');
}
