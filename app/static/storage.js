const storageBytes = value => `${new Intl.NumberFormat('vi-VN', {maximumFractionDigits: 2}).format(value / 1048576)} MB`;
const storageDate = value => new Intl.DateTimeFormat('vi-VN', {dateStyle: 'medium', timeStyle: 'short'}).format(new Date(value * 1000));
let storageTimer;

function storageLocation(paper) {
  if (paper.storage_busy) return 'Đang chuyển file';
  if (paper.drive_pending || paper.storage_error) return 'Còn file local · chờ chuyển Drive';
  if (paper.drive_files && paper.local_files) return 'Local + Drive';
  return paper.drive_files ? 'Google Drive' : 'Local server';
}

async function renderStorage() {
  clearTimeout(storageTimer);
  const data = await api('/api/storage');
  const percent = Math.min(100, data.used_bytes / data.quota_bytes * 100);
  $('#storage-view').innerHTML = `
    <div class="account-grid">
      <section class="panel storage-summary"><p class="eyebrow">KHÔNG GIAN CỦA BẠN</p><h2>${storageBytes(data.used_bytes)} <small>/ ${storageBytes(data.quota_bytes)}</small></h2>
        <progress max="100" value="${percent}" aria-label="Dung lượng đã sử dụng"></progress>
        <p>${data.over_quota ? 'Đã vượt hạn mức. Xóa bớt bài hoặc mua thêm để tiếp tục upload và tạo review.' : `Còn ${storageBytes(data.available_bytes)} để upload.`}</p>
        <div class="storage-facts"><span>PDF <strong>${storageBytes(data.pdf_bytes)}</strong></span><span>Kết quả <strong>${storageBytes(data.artifact_bytes)}</strong></span><span>Đang upload <strong>${storageBytes(data.reserved_bytes)}</strong></span></div>
        <p class="account-muted">Miễn phí ${storageBytes(data.base_bytes)} · Gói còn hạn ${storageBytes(data.extra_bytes)}.<br>Mỗi PDF tối đa ${storageBytes(data.upload_max_bytes)}. Dung lượng tính cả file local và Drive.</p>
        <button class="button button-ghost" id="refresh-storage">Cập nhật dung lượng</button>
      </section>
      <section class="panel" id="storage-buy-panel"><p class="eyebrow">MỞ RỘNG LƯU TRỮ</p><h2>100 MB / 30 ngày</h2>
        <p><strong>${data.plan.price_credits} credit</strong> / gói. Trừ một lần khi mua, không tự gia hạn.</p>
        <form class="account-form" id="storage-buy-form"><label>Số gói 100 MB<input name="units" type="number" min="1" max="100" value="1" step="1" required></label>
          <p id="storage-estimate" aria-live="polite"></p>
          <button class="button button-primary" ${data.plan.enabled ? '' : 'disabled'}>${data.plan.enabled ? 'Mua thêm dung lượng' : 'Đang tạm đóng bán gói'}</button>
        </form>
        <p class="account-muted">Mỗi lần mua có hiệu lực ngay trong 30 ngày riêng. Gói mua trước giữ nguyên ngày hết hạn. Hết hạn không xóa bài của bạn; dung lượng vượt hạn sẽ chặn upload và tác vụ mới.</p>
        <button class="text-button" id="storage-wallet">Nạp thêm credit →</button>
      </section>
    </div>
    <section class="panel account-section"><div class="panel-heading"><div><p class="eyebrow">DỌN DẸP THƯ VIỆN</p><h2>Bài báo & file kết quả</h2></div><button class="button button-ghost" id="storage-delete-selected" disabled>Xóa bài đã chọn</button></div>
      <p class="account-muted">Xóa vĩnh viễn PDF, mọi bản review, kết quả kiểm tra và file trong outputs/Drive. Lịch sử thanh toán vẫn giữ lại. Bài đang xử lý chưa thể xóa.</p>
      <div class="storage-paper-list">${data.papers.map(paper => `<article class="storage-paper" data-storage-paper="${paper.id}">
        <label class="storage-select"><input type="checkbox" data-select-paper="${paper.id}" aria-label="Chọn ${escapeHtml(paper.title)}" ${paper.job_busy || paper.storage_busy ? 'disabled' : ''}></label>
        <div class="storage-paper-title"><strong>${escapeHtml(paper.title)}</strong><small>${escapeHtml(paper.filename)} · ${formatDate(paper.uploaded_at)}</small><span class="status-chip">${paper.deletion_pending ? 'Chưa xóa hết file' : storageLocation(paper)}</span></div>
        <strong class="storage-paper-size">${storageBytes(paper.used_bytes)}</strong>
        <div class="storage-paper-actions"><button class="text-button" data-storage-open="${paper.id}" ${paper.deletion_pending ? 'disabled' : ''}>Mở</button>
        ${data.drive_enabled && paper.local_files && !paper.deletion_pending ? `<button class="text-button" data-storage-drive="${paper.id}" ${paper.job_busy || paper.storage_busy ? 'disabled' : ''}>${paper.drive_pending ? 'Thử chuyển lại' : 'Chuyển lên Drive'}</button>` : ''}
        <button class="text-button danger-text" data-storage-delete="${paper.id}" ${paper.job_busy || paper.storage_busy ? 'disabled' : ''}>${paper.deletion_pending ? 'Thử xóa lại' : 'Xóa vĩnh viễn'}</button></div>
      </article>`).join('') || '<p class="account-muted">Chưa có bài báo trong tài khoản.</p>'}</div>
    </section>
    <section class="panel account-section"><h2>Các gói đã mua</h2><p class="account-muted">Thời điểm hiển thị theo múi giờ thiết bị. Dung lượng chỉ cộng trong khoảng hiệu lực của từng lần mua.</p>
      <div class="storage-plans">${data.purchases.map(plan => `<article class="storage-plan"><div><strong>${storageBytes(plan.units * plan.unit_bytes)}</strong><span class="status-chip ${plan.expires_at > data.server_time ? 'reviewed' : ''}">${plan.expires_at > data.server_time ? 'Còn hiệu lực' : 'Đã hết hạn'}</span></div><p>${storageDate(plan.starts_at)} → ${storageDate(plan.expires_at)}</p><small>Gói #${plan.id} · ${plan.cost} credit đã thanh toán · ${plan.unit_price} credit / 100 MB</small></article>`).join('') || '<p class="account-muted">Bạn đang dùng dung lượng miễn phí.</p>'}</div>
    </section>
    <section class="panel account-section"><h2>Hạn mức tác vụ</h2><p>AI: ${data.limits.ai_per_minute} lần/phút, ${data.limits.ai_per_day} lần/ngày (UTC), tối đa ${data.limits.ai_concurrent} tác vụ đồng thời.</p><p class="account-muted">Áp dụng cả key cá nhân và key hệ thống. Lần chạy lỗi vẫn tính vào hạn mức chống spam; credit review lỗi được hoàn. Xóa bài không đặt lại hạn mức.</p></section>`;
  $('#refresh-storage').onclick = () => withBusy($('#refresh-storage'), renderStorage);
  $('#storage-wallet').onclick = () => showView('wallet');
  const buyForm = $('#storage-buy-form');
  const estimate = () => { $('#storage-estimate').textContent = `${Number(buyForm.elements.units.value) * 100} MB · ${Number(buyForm.elements.units.value) * data.plan.price_credits} credit · Có hiệu lực 30 ngày từ khi thanh toán thành công.`; };
  buyForm.elements.units.oninput = estimate; estimate();
  buyForm.onsubmit = event => {
    event.preventDefault();
    const units = Number(buyForm.elements.units.value);
    if (!confirm(`Mua ${units * 100} MB dùng trong 30 ngày, thanh toán ${units * data.plan.price_credits} credit? Gói bắt đầu ngay và không gia hạn thời gian của gói cũ.`)) return;
    withBusy($('button', buyForm), async () => {
      const key = `lrp:storage-purchase:${state.user.id}:${units}:${data.plan.price_credits}`;
      let requestId = sessionStorage.getItem(key);
      if (!requestId) { requestId = crypto.randomUUID(); sessionStorage.setItem(key, requestId); }
      await api('/api/storage/purchases', jsonRequest('POST', {units, expected_price: data.plan.price_credits, request_id: requestId}));
      sessionStorage.removeItem(key);
      await refreshAccount(); await renderStorage(); toast('Đã mua dung lượng. Ngày hết hạn của từng gói hiển thị bên dưới.');
    });
  };
  const selectButton = $('#storage-delete-selected');
  $$('[data-select-paper]').forEach(box => box.onchange = () => { selectButton.disabled = !$$('[data-select-paper]:checked').length; });
  selectButton.onclick = () => deleteStoragePapers(data.papers.filter(p => $(`[data-select-paper="${p.id}"]`)?.checked));
  $$('[data-storage-delete]').forEach(button => button.onclick = () => deleteStoragePapers(data.papers.filter(p => p.id === Number(button.dataset.storageDelete))));
  $$('[data-storage-open]').forEach(button => button.onclick = () => openPaper(Number(button.dataset.storageOpen)));
  $$('[data-storage-drive]').forEach(button => button.onclick = () => withBusy(button, async () => {
    await api(`/api/papers/${button.dataset.storageDrive}/storage/drive`, {method: 'POST'});
    toast('Đã yêu cầu chuyển file lên Drive.'); await renderStorage();
  }));
  if (data.papers.some(p => p.storage_busy) && state.currentView === 'storage') {
    storageTimer = setTimeout(() => { if (state.currentView === 'storage') renderStorage().catch(error => toast(error.message, 'error')); }, 5000);
  }
}

async function deleteStoragePapers(papers) {
  if (!papers.length || !confirm(`Xóa vĩnh viễn ${papers.length} bài (${storageBytes(papers.reduce((sum, p) => sum + p.used_bytes, 0))}) cùng mọi kết quả và file? Không thể khôi phục.\n\n${papers.slice(0, 5).map(p => p.title).join('\n')}`)) return;
  $$('button, input', $('#storage-view')).forEach(button => button.disabled = true);
  let deleted = 0, failures = [];
  for (const paper of papers) {
    try { await api(`/api/papers/${paper.id}`, {method: 'DELETE'}); deleted++; }
    catch (error) { failures.push(`${paper.title}: ${error.message}`); }
  }
  if (papers.some(p => p.id === state.selectedPaper?.id)) { closeDrawer(); state.selectedPaper = null; }
  await Promise.all([renderStorage(), loadPapers(), loadDashboard()]);
  toast(`Đã xóa ${deleted}/${papers.length} bài.${failures.length ? ' Một số bài chưa xóa được; xem trạng thái và thử lại.' : ''}`, failures.length ? 'error' : 'success');
  if (failures.length) {
    const notice = document.createElement('p'); notice.className = 'storage-error'; notice.setAttribute('role', 'alert');
    notice.textContent = failures.join('\n'); $('#storage-view').prepend(notice);
  }
}

function showStorageQuota(error) {
  closeUpload();
  const dialog = $('#storage-quota-dialog');
  $('#storage-quota-message').textContent = `Đã dùng ${storageBytes(error.detail.used_bytes)} / ${storageBytes(error.detail.quota_bytes)}. Bạn muốn chọn bài cũ để xóa và giải phóng dung lượng?`;
  dialog.showModal();
  $('#quota-cleanup').onclick = async () => { dialog.close(); closeDrawer(); await showView('storage'); };
  $('#quota-buy').onclick = async () => { dialog.close(); closeDrawer(); await showView('storage'); $('#storage-buy-panel')?.scrollIntoView({behavior: 'smooth'}); };
  $('#quota-cancel').onclick = () => dialog.close();
}

async function renderStorageAdmin() {
  const data = await api('/api/admin/storage/settings'), policy = data.settings;
  const labels = {
    storage_base_mb: ['Dung lượng miễn phí mỗi user (MB)', 1, 102400], upload_max_mb: ['Upload tối đa mỗi PDF (MB)', 1, 200],
    storage_price_credits: ['Giá 100 MB / 30 ngày (credit)', 1, 1000000], requests_per_minute: ['API request / user / phút', 30, 10000],
    uploads_per_minute: ['Upload / user / phút', 1, 60], ai_per_minute: ['Review AI / user / phút', 1, 60],
    ai_per_day: ['Review AI / user / ngày UTC', 1, 10000], ai_concurrent: ['AI đồng thời / user', 1, 10],
    ai_global_concurrent: ['AI đồng thời toàn hệ thống', 1, 32], format_per_day: ['Kiểm tra format / user / ngày UTC', 1, 10000],
    format_global_concurrent: ['Kiểm tra format đồng thời toàn hệ thống', 1, 16],
  };
  const panel = document.createElement('section'); panel.className = 'panel account-section'; panel.id = 'storage-admin';
  panel.innerHTML = `<p class="eyebrow">DUNG LƯỢNG & GIỚI HẠN</p><h2>Cấu hình lưu trữ và chống spam</h2>
    <form class="account-form" id="storage-settings-form"><div class="settings-grid">${Object.entries(labels).map(([name, [label, min, max]]) => `<label>${label}<input type="number" name="${name}" value="${policy[name]}" min="${min}" max="${max}" step="1" required></label>`).join('')}</div>
      <label class="check-label"><input name="storage_sales_enabled" type="checkbox" ${policy.storage_sales_enabled ? 'checked' : ''}> Cho phép mua thêm dung lượng</label>
      <div class="settings-grid"><label>Nơi lưu file mới<select name="storage_backend"><option value="local" ${policy.storage_backend === 'local' ? 'selected' : ''}>Local server</option><option value="drive" ${policy.storage_backend === 'drive' ? 'selected' : ''}>Google Drive hệ thống</option></select></label><label>ID thư mục Drive<input name="drive_folder_id" value="${escapeHtml(policy.drive_folder_id)}" maxlength="200" pattern="[A-Za-z0-9_-]*"></label></div>
      <p class="account-muted">Credentials Drive: ${data.drive_credentials_configured ? 'đã khai báo trên máy chủ' : 'chưa khai báo SYSTEM_DRIVE_CREDENTIALS_FILE'}. File chờ chuyển lại: ${data.pending_drive_files}.</p>
      <div class="storage-admin-actions"><button class="button button-primary">Lưu hạn mức & lưu trữ</button><button class="button button-ghost" type="button" id="storage-drive-test">Kiểm tra kết nối Drive</button></div>
      <p id="storage-drive-status" role="status"></p>
      <p class="account-muted">Giá mới chỉ áp dụng cho lần mua mới. Hạ hạn mức hoặc gói hết hạn không tự xóa bài. Đổi nơi lưu chỉ áp dụng cho file mới; file cũ vẫn truy xuất theo database. Credentials được mount riêng trên máy chủ, hướng dẫn tại docs/storage-and-limits.md.</p>
    </form>`;
  $('#admin-view').prepend(panel);
  const form = $('#storage-settings-form');
  form.onsubmit = event => {
    event.preventDefault();
    withBusy($('button', form), async () => {
      const values = Object.fromEntries(new FormData(form));
      Object.keys(labels).forEach(key => values[key] = Number(values[key]));
      values.storage_sales_enabled = form.elements.storage_sales_enabled.checked;
      await api('/api/admin/storage/settings', jsonRequest('PUT', values));
      publicConfig = await api('/api/config'); toast('Đã lưu hạn mức, giá gói và nơi lưu file.');
    });
  };
  $('#storage-drive-test').onclick = () => withBusy($('#storage-drive-test'), async () => {
    const result = await api('/api/admin/storage/drive/test', jsonRequest('POST', {folder_id: form.elements.drive_folder_id.value}));
    $('#storage-drive-status').textContent = `Kết nối thành công: ${result.folder_name}`;
  });
}
