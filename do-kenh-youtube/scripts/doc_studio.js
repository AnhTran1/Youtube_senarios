// Dán cả file vào công cụ chạy JavaScript của trình duyệt. Chỉ đọc trang đang mở, không bấm, không gửi gì đi.
// Trang Advanced mode, Breakdown Content: bảng CSV đúng cột của do_kenh.py. Breakdown khác (nước, nguồn xem): bảng CSV thường.
// Trang Content (danh sách Shorts hoặc Videos): mã video, loại, ngày đăng, để điền cột ngay_dang.
// Trang Insights của một video: đường giữ chân, mỗi dòng là "phần trăm video,phần trăm còn xem".
(() => {
  // Đọc từng mẩu chữ thay vì innerText: khung trình duyệt bị ẩn thì innerText dính "1,379" với "11.5%" vào nhau.
  const chu = e => { const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), r = []; while (w.nextNode()) { const x = w.currentNode.textContent.trim(); if (x) r.push(x); } return r; };
  const o = s => { s = String(s ?? '').trim(); return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  const so = s => { s = (s || '').replace(/[%\s]/g, ''); return /^[—–-]?$/.test(s) ? '' : s; };
  const d = new Date(), nay = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map(x => String(x).padStart(2, '0')).join('-');

  const dong = [...document.querySelectorAll('yta-explore-table-row')];
  if (dong.length) {
    // tên chỉ số trong địa chỉ trang -> [cột, có kèm ô phần trăm của tổng hay không]
    const CS = { EXTERNAL_VIEWS: ['view', 1], ENGAGED_VIEWS: ['view_that', 1], EXTERNAL_WATCH_TIME: ['gio_xem', 1], AVERAGE_WATCH_TIME: ['xem_tb', 0],
      AVERAGE_WATCH_PERCENTAGE: ['ty_le_xem', 0], SHORTS_FEED_IMPRESSIONS_VTR: ['o_lai', 0], SUBSCRIBERS_NET_CHANGE: ['dang_ky', 1], RATINGS_LIKES: ['like', 1],
      COMMENTS: ['binh_luan', 1], VIDEO_THUMBNAIL_IMPRESSIONS: ['hien_thi', 0], VIDEO_THUMBNAIL_IMPRESSIONS_VTR: ['ctr', 0] };
    const u = new URL(location.href).searchParams, chon = u.getAll('t_metrics'), la = chon.filter(m => !CS[m]), video = u.get('dimension') === 'VIDEO';
    if (!chon.length || la.length) return 'Cột chưa biết: ' + (la.join(', ') || 'địa chỉ trang không ghi cột') + '. Mở lại bằng đúng địa chỉ trong lay-so-lieu.md.';
    const COT = video ? 'video_id,tieu_de,loai,ngay_dang,do_dai,hien_thi,ctr,view,view_that,gio_xem,xem_tb,ty_le_xem,giu_30s,o_lai,dang_ky,like,binh_luan,ngay_lay'.split(',') : ['nhom', ...chon.map(m => CS[m][0])];
    const ra = [], loi = [];
    for (const h of dong) {
      const tong = h.classList.contains('total-row'), t = chu(h);
      if (tong && video) continue;
      const v = t.splice(-chon.reduce((n, m) => n + 1 + (tong ? 0 : CS[m][1]), 0)), r = { ngay_lay: nay };
      if (video) {
        const i = t.findIndex(x => /^\d+(:\d\d)+$/.test(x));
        r.do_dai = t[i]; r.tieu_de = t[i + 1];
        r.video_id = (h.querySelector('img[src*="/vi"]')?.src || '').split(/\/vi(?:_webp)?\//)[1]?.split('/')[0];
      } else r.nhom = t[0];
      if (t.length !== (video ? 2 : 1)) { loi.push(t.join(' ') || v.join(' ')); continue; }
      let i = 0;
      for (const m of chon) { r[CS[m][0]] = so(v[i]); i += 1 + (tong ? 0 : CS[m][1]); }
      if (r.o_lai || /#shorts?\b/i.test(r.tieu_de)) r.loai = 'shorts';
      ra.push(COT.map(c => o(r[c])).join(','));
    }
    return [COT.join(','), ...ra, ...(loi.length ? ['# KHÔNG ĐỌC ĐƯỢC: ' + loi.join(' | ')] : []), '# Khoảng ngày: ' + u.get('time_period')].join('\n');
  }

  const ds = [...document.querySelectorAll('ytcp-video-row')];
  if (ds.length) {
    const loai = /\/videos\/short/.test(location.pathname) ? 'shorts' : /\/videos\/live/.test(location.pathname) ? 'live' : 'dai';
    return ds.map(h => {
      const t = chu(h), id = (h.querySelector('a[href*="/video/"]')?.getAttribute('href') || '').split('/video/')[1]?.split('/')[0];
      const ngay = t.find(x => /^([A-Z][a-z]{2} \d{1,2}, 20\d\d|\d{1,2} (thg|tháng) \d{1,2}, 20\d\d)$/.test(x));
      return [id, loai, o(ngay), t.find(x => /^(Scheduled|Đã lên lịch|Private|Riêng tư|Unlisted|Không công khai|Draft|Bản nháp)$/.test(x)) || 'công khai'].join(',');
    }).join('\n');
  }

  const bieu = [...document.querySelectorAll('svg.aplos-chart')].find(s => {
    const y = [...s.querySelectorAll('.y2.axis .tick')].map(t => t.textContent);
    return s.querySelector('path.line-series') && y.length && y.every(t => t.includes('%')) && /^\d+:\d\d/.test(s.querySelector('.x.axis .last-tick')?.textContent || '');
  });
  if (bieu) {
    const y = [...bieu.querySelectorAll('.y2.axis .tick')], vi = e => e.getAttribute('transform').match(/\(\s*([\d.]+)[,\s]+([\d.]+)/);
    const rong = +vi(bieu.querySelector('.x.axis .last-tick'))[1], cao = +vi(y.at(-1))[2], dinh = parseFloat(y[0].textContent);
    const p = bieu.querySelector('path.line-series').getAttribute('d').slice(1).split('L').map(q => q.split(',').map(Number));
    return ['Vị trí (%),Còn xem (%)', ...p.map(([a, b]) => `${(a / rong * 100).toFixed(1)},${(dinh * (1 - b / cao)).toFixed(1)}`)].join('\n');
  }
  return 'Trang này không có bảng số hay đường giữ chân. Đợi trang tải xong, hoặc cuộn tới biểu đồ Audience retention rồi chạy lại.';
})()
