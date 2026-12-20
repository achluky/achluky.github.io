/* Halaman ringkasan evaluasi proyek – membaca data/summary.json
   (dihasilkan oleh evaluate_repo.py).
   Susunan: ringkasan (KPI + hal yang perlu perhatian) → peta kelas (skor kelompok + matriks
   faktor anggota) → rekap kelompok → tabel mahasiswa → rincian SATU kelompok per tampilan. */
(function () {
  const SERIES = ['var(--series-1)', 'var(--series-2)', 'var(--series-3)', 'var(--series-4)', 'var(--series-5)'];
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = (v, d = 2) => v == null || Number.isNaN(v) ? '–' : Number(v).toFixed(d).replace('.', ',');
  const pct = v => v == null ? '–' : Math.round(v * 100) + '%';
  const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-');
  const gnum = s => +String(s).replace(/\D/g, '') || 0;
  const avg = a => a.length ? a.reduce((s, x) => s + x, 0) / a.length : null;
  const tip = $('#tip');

  function showTip(html, ev) {
    tip.innerHTML = html; tip.style.opacity = 1;
    const x = ev.pageX + 14, y = ev.pageY - 10;
    const w = tip.offsetWidth;
    tip.style.left = (x + w > window.scrollX + innerWidth - 10 ? ev.pageX - w - 14 : x) + 'px';
    tip.style.top = y + 'px';
  }
  const hideTip = () => { tip.style.opacity = 0; };
  function hoverTip(el, html) {
    el.addEventListener('mousemove', ev => showTip(html, ev));
    el.addEventListener('mouseleave', hideTip);
  }

  const bar = (v, max = 1, label) =>
    `<span class="bar"><span class="track"><span class="fill" style="width:${Math.max(0, Math.min(1, (v ?? 0) / max)) * 100}%"></span></span>${label ?? ''}</span>`;

  const tier = f => f == null ? 'na' : f >= 0.9 ? 'good' : f >= 0.6 ? 'warn' : 'bad';
  const tierTxt = { good: 'penuh', warn: 'sedang', bad: 'rendah', na: 'tidak dianalisis' };
  function statusPill(f) {
    if (f == null) return '–';
    const t = tier(f);
    return `<span class="pill ${t}" title="${tierTxt[t]}">${fmt(f)} · ${tierTxt[t]}</span>`;
  }
  const sTier = s => s == null ? 'na' : s >= 80 ? 'good' : s >= 60 ? 'warn' : 'bad';
  const seriousPill = s => s == null ? '–' : `<span class="pill ${sTier(s)}">${fmt(s, 1)}</span>`;
  const needsAttn = m => m.status !== 'ok' || !m.commits || (m.faktor != null && m.faktor < 0.6);

  // ---------------- tabel yang bisa diurutkan ----------------
  function sortableTable(table, cols, rows, onRow, rowClass) {
    let key = null, dir = -1;
    function render() {
      const data = [...rows];
      if (key) {
        const c = cols.find(c => c.key === key);
        data.sort((a, b) => {
          const va = c.sort ? c.sort(a) : a[key], vb = c.sort ? c.sort(b) : b[key];
          if (va == null) return 1; if (vb == null) return -1;
          return (typeof va === 'string' ? va.localeCompare(vb, 'id', { numeric: true }) : va - vb) * dir;
        });
      }
      table.innerHTML = '<thead><tr>' + cols.map(c =>
        `<th class="sortable ${c.num ? 'num' : ''}" data-k="${c.key}" aria-sort="${key === c.key ? (dir > 0 ? 'ascending' : 'descending') : 'none'}">${c.label}${key === c.key ? (dir > 0 ? ' ▲' : ' ▼') : ''}</th>`).join('') +
        '</tr></thead><tbody>' + (data.length ? data.map(r =>
          `<tr class="${onRow ? 'clickable' : ''} ${rowClass ? rowClass(r) : ''}" data-i="${rows.indexOf(r)}">` + cols.map(c =>
            `<td class="${c.num ? 'num' : ''} ${c.wrap ? 'wrap-cell' : ''}">${c.render ? c.render(r) : esc(r[c.key])}</td>`).join('') + '</tr>').join('')
          : `<tr><td colspan="${cols.length}" style="color:var(--muted);text-align:center;padding:18px">Tidak ada data yang cocok.</td></tr>`) +
        '</tbody>';
      table.querySelectorAll('th').forEach(th => th.onclick = () => {
        const k = th.dataset.k; dir = key === k ? -dir : (cols.find(c => c.key === k).num ? -1 : 1); key = k; render();
      });
      if (onRow) table.querySelectorAll('tbody tr[data-i]').forEach(tr => tr.onclick = () => onRow(rows[+tr.dataset.i]));
    }
    render();
    return { update(newRows) { rows = newRows; render(); } };
  }

  // ---------------- grafik commit harian (stacked bar SVG) ----------------
  function dailyChart(g, colorOf, nameOf) {
    const d = g.daily; if (!d || !d.dates.length) return { html: '<p class="ev-sub">Tidak ada data.</p>', keys: [], totals: [] };
    const order = k => { const i = g.members.findIndex(m => (m.key || m.login) === k); return i < 0 ? 99 : i; };
    const keys = Object.keys(d.series).sort((a, b) => order(a) - order(b));
    const totals = d.dates.map((_, i) => keys.reduce((s, k) => s + d.series[k][i], 0));
    const max = Math.max(1, ...totals);
    const W = 640, H = 200, padL = 28, padB = 26, padT = 8, n = d.dates.length;
    const bw = (W - padL) / n, inner = Math.max(2, Math.min(28, bw - 3));
    const y = v => padT + (H - padT - padB) * (1 - v / max);
    const step = max <= 5 ? 1 : max <= 12 ? 2 : 5;
    let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="Commit harian per anggota">`;
    for (let t = 0; t <= max; t += step) {
      svg += `<line x1="${padL}" x2="${W}" y1="${y(t)}" y2="${y(t)}" stroke="var(--grid)" stroke-width="1"/>` +
        `<text x="${padL - 6}" y="${y(t) + 3}" font-size="10" text-anchor="end" fill="var(--text-secondary)">${t}</text>`;
    }
    const every = Math.ceil(n / 12);
    d.dates.forEach((dt, i) => {
      const x = padL + i * bw + (bw - inner) / 2;
      let acc = 0;
      const segs = keys.filter(k => d.series[k][i] > 0);
      segs.forEach((k, j) => {
        const v = d.series[k][i], y0 = y(acc), y1 = y(acc + v); acc += v;
        const h = Math.max(0, y0 - y1 - (j < segs.length - 1 ? 2 : 0));
        const top = j === segs.length - 1;
        svg += top
          ? `<path d="M${x},${y1 + h} V${y1 + Math.min(4, h)} Q${x},${y1} ${x + 4},${y1} H${x + inner - 4} Q${x + inner},${y1} ${x + inner},${y1 + Math.min(4, h)} V${y1 + h} Z" fill="${colorOf(k)}"/>`
          : `<rect x="${x}" y="${y1 + 2}" width="${inner}" height="${Math.max(0, h)}" fill="${colorOf(k)}"/>`;
      });
      if (i % every === 0) {
        const [, m, dd] = dt.split('-');
        svg += `<text x="${x + inner / 2}" y="${H - 8}" font-size="10" text-anchor="middle" fill="var(--text-secondary)">${dd}/${m}</text>`;
      }
      svg += `<rect class="hit" data-i="${i}" x="${padL + i * bw}" y="${padT}" width="${bw}" height="${H - padT - padB}" fill="transparent"/>`;
    });
    svg += `<line x1="${padL}" x2="${W}" y1="${y(0)}" y2="${y(0)}" stroke="var(--text-secondary)" stroke-width="1"/></svg>`;
    const legend = '<div class="legend">' + keys.map(k =>
      `<span><span class="swatch" style="background:${colorOf(k)}"></span>${esc(nameOf(k))}</span>`).join('') + '</div>';
    return { html: `<div class="chart-box">${svg}</div>${legend}`, keys, totals };
  }

  function bindChart(el, g, chart, nameOf, colorOf) {
    el.querySelectorAll('rect.hit').forEach(r => {
      r.addEventListener('mousemove', ev => {
        const i = +r.dataset.i;
        const rows = chart.keys.filter(k => g.daily.series[k][i] > 0).map(k =>
          `<div><span class="swatch" style="background:${colorOf(k)}"></span>${esc(nameOf(k))}: <b>${g.daily.series[k][i]}</b></div>`).join('');
        showTip(`<div><b>${g.daily.dates[i]}</b> · ${chart.totals[i]} commit</div>${rows || '<div>tidak ada commit</div>'}`, ev);
        r.setAttribute('fill', 'rgba(0,0,0,.04)');
      });
      r.addEventListener('mouseleave', () => { hideTip(); r.setAttribute('fill', 'transparent'); });
    });
  }

  // ---------------- rincian satu kelompok ----------------
  function groupCard(g) {
    const card = document.createElement('div');
    card.className = 'ev-card'; card.id = 'g-' + slug(g.kelompok);
    const warnHtml = (g.roster_warnings || []).length ? `<div class="note warn-note"><i class="fas fa-circle-info"></i> <b>Catatan roster:</b><ul>${g.roster_warnings.map(w => `<li>${esc(w)}</li>`).join('')}</ul></div>` : '';
    if (g.status !== 'ok') {
      card.innerHTML = `<p class="eyebrow" style="margin:0">${esc(g.kelompok)}</p><h3>${esc(g.judul)}</h3>
        <p class="err"><i class="fas fa-triangle-exclamation"></i> ${esc(g.error)}</p>
        <p class="ev-sub">Anggota: ${g.members.map(m => `${esc(m.nama)}${m.nim ? ' (' + esc(m.nim) + ')' : ''}`).join(', ')}</p>${warnHtml}`;
      return card;
    }
    const s = g.stats, keys = g.members.map(m => m.key || m.login);
    const colorOf = k => { const i = keys.indexOf(k); return i >= 0 && i < SERIES.length ? SERIES[i] : 'var(--series-other)'; };
    const nameOf = k => (g.members.find(m => (m.key || m.login) === k) || {}).nama || k + ' (di luar roster)';
    const chart = dailyChart(g, colorOf, nameOf);
    const labels = Object.entries(g.kesesuaian.labels).map(([k, v]) => `<span class="chip">${esc(k)}: ${v}</span>`).join('');
    const d0 = new Date(s.first).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' });
    const d1 = new Date(s.last).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' });

    card.innerHTML = `
      <div class="group-head">
        <div style="flex:1;min-width:260px">
          <p class="eyebrow" style="margin:0">${esc(g.kelompok)}</p>
          <h3>${esc(g.judul)}</h3>
          <p class="ev-sub"><a href="${esc(g.url)}" target="_blank" rel="noopener"><i class="fab fa-github"></i> ${esc(g.repo)}</a> · ${d0} – ${d1}</p>
        </div>
        <div style="text-align:right">
          <div class="score-big">${fmt(g.keseriusan.score, 1)}</div>
          <div class="ev-sub" style="margin:0">skor keseriusan / 100</div>
        </div>
      </div>
      <div class="chips">
        <span class="chip">${s.branches} branch</span><span class="chip">${s.commits_kerja} commit kerja + ${s.commits_merge} merge</span>
        <span class="chip">${s.prs_merged}/${s.prs} PR merged</span><span class="chip">${s.active_days} hari aktif dari ${s.span_days}</span>
        <span class="chip">jeda terpanjang ${s.max_gap} hari</span>
        <span class="chip">CI ${s.ci ? '✓' : '✗'} · tes ${s.tests ? '✓' : '✗'} · ${s.ci_runs} run</span>
      </div>

      <div class="ev-h4">1 · Kontribusi anggota</div>
      <div class="ev-table-wrap"><table class="ev tight">
        <thead><tr><th>Anggota</th><th>NIM</th><th>Tugas (branch)</th><th class="num">Commit</th>
        <th class="num">+/− baris</th><th class="num">File</th><th class="num">Hari aktif</th><th class="num">PR</th><th class="num">Review</th>
        <th class="num">Kesesuaian</th><th class="num">Tugas ✓</th><th class="num">Porsi</th><th class="num">Faktor</th></tr></thead>
        <tbody>${g.members.map(m => `<tr>
          <td><span class="swatch" style="background:${colorOf(m.key || m.login)}"></span>${esc(m.nama)}<br><span style="color:var(--muted);font-size:.76rem">${m.login ? '@' + esc(m.login) : '(akun GitHub kosong)'}</span></td>
          <td>${m.nim ? esc(m.nim) : '–'}</td><td class="tugas">${m.tugas ? esc(m.tugas).split(' + ').join(', ') : '–'}</td>
          <td class="num">${m.commits}</td>
          <td class="num">+${m.additions} / −${m.deletions}</td><td class="num">${m.files}</td><td class="num">${m.hari_aktif}</td>
          <td class="num">${m.pr_merged}/${m.pr_dibuat}</td><td class="num">${m.review}</td>
          <td class="num">${fmt(m.konsistensi)}</td><td class="num">${pct(m.pemenuhan)}</td>
          <td class="num">${pct(m.share)}</td><td class="num">${statusPill(m.faktor)}</td></tr>`).join('')}
        </tbody></table></div>
      ${warnHtml}
      ${g.unmapped.length ? `<div class="note"><i class="fas fa-user-question"></i> Commit dari akun di luar roster: ${g.unmapped.map(u => `${esc(u.identitas)} (${u.commits} commit)`).join(', ')}.</div>` : ''}
      ${g.members.some(m => m.commits === 0) ? `<div class="note" style="background:var(--bad-soft);color:var(--bad)"><i class="fas fa-triangle-exclamation"></i> Tidak ditemukan commit dari: ${g.members.filter(m => m.commits === 0).map(m => esc(m.nama)).join(', ')}.</div>` : ''}

      <div class="ev-grid2">
        <div>
          <div class="ev-h4">2 · Intensitas commit harian</div>
          ${chart.html}
        </div>
        <div>
          <div class="ev-h4">Komponen skor keseriusan</div>
          ${g.keseriusan.components.map(c => `<div class="comp-row"><span>${esc(c.nama)}</span>${bar(c.nilai)}<span class="num" style="text-align:right">${fmt(c.skor, 1)}/${c.bobot}</span><span class="ket">${esc(c.ket)}</span></div>`).join('')}
        </div>
      </div>

      <div class="ev-h4">3 · Kesesuaian pesan commit vs file (rata-rata ${fmt(g.kesesuaian.mean)})</div>
      <div class="chips">${labels}</div>
      ${g.kesesuaian.flagged.length ? `<details class="flag"><summary>${g.kesesuaian.flagged.length} commit perlu dicek</summary>
        <div class="ev-table-wrap scroll" style="max-height:360px;margin-top:8px"><table class="ev"><thead><tr><th>SHA</th><th>Anggota</th><th>Pesan commit</th><th>Label</th><th class="num">Skor</th></tr></thead>
        <tbody>${g.kesesuaian.flagged.map(f => `<tr><td><code>${esc(f.sha)}</code></td><td>${esc(nameOf(f.member))}</td>
          <td class="wrap-cell">${esc(f.subject)}</td><td>${esc(f.label)}</td><td class="num">${fmt(f.score)}</td></tr>`).join('')}</tbody></table></div></details>` : ''}
    `;
    bindChart(card, g, chart, nameOf, colorOf);
    return card;
  }


  // ---------------- jadwal presentasi (semua kelas, berurutan) ----------------
  // Sesi pagi 08.00–09.45, sesi siang mulai 13.00; tiap kelompok 15 menit = 10 presentasi + 5 tanya jawab.
  const JADWAL = { sesi: [{ nama: 'Sesi pagi', mulai: 8 * 60, selesai: 9 * 60 + 45 }, { nama: 'Sesi siang', mulai: 13 * 60, selesai: null }], slot: 15, presentasi: 10 };
  const hhmm = m => String(Math.floor(m / 60)).padStart(2, '0') + '.' + String(m % 60).padStart(2, '0');
  function buildSchedule(classes) {
    const queue = classes.flatMap(c => [...c.groups].sort((a, b) => gnum(a.kelompok) - gnum(b.kelompok)).map(g => ({ kelas: c.kelas, g })));
    const rows = []; let q = 0, no = 1;
    JADWAL.sesi.forEach(S => {
      let t = S.mulai;
      while (q < queue.length && (S.selesai == null || t + JADWAL.slot <= S.selesai)) {
        rows.push({ ...queue[q++], no: no++, sesi: S.nama, mulai: t, tanya: t + JADWAL.presentasi, selesai: t + JADWAL.slot });
        t += JADWAL.slot;
      }
    });
    return rows;
  }
  function renderSchedule(rows, kelasAktif, onPick) {
    const tbl = $('#jadwal');
    const first = rows[0], last = rows[rows.length - 1];
    const pagi = rows.filter(r => r.sesi === 'Sesi pagi'), siang = rows.filter(r => r.sesi !== 'Sesi pagi');
    $('#jd-sub').textContent = `${rows.length} kelompok dari semua kelas, masing-masing ${JADWAL.slot} menit (${JADWAL.presentasi} menit presentasi + ${JADWAL.slot - JADWAL.presentasi} menit tanya jawab). ` +
      `Mulai ${hhmm(first.mulai)}, selesai ${hhmm(last.selesai)}. Baris kelas yang sedang dipilih disorot; klik baris untuk membuka rincian kelompok.`;
    const per = {}; rows.forEach(r => { per[r.kelas] = per[r.kelas] || []; per[r.kelas].push(r); });
    $('#jd-legend').innerHTML = Object.entries(per).map(([k, a]) => `<span class="chip">Kelas ${esc(k)}: ${a.length} kelompok · ${hhmm(a[0].mulai)}–${hhmm(a[a.length - 1].selesai)}</span>`).join('');
    const row = r => `<tr class="grp ${r.kelas === kelasAktif ? 'hl' : ''}" data-k="${esc(r.kelas)}" data-g="${slug(r.g.kelompok)}">
      <td class="num">${r.no}</td><td class="t">${hhmm(r.mulai)}–${hhmm(r.selesai)}</td>
      <td class="sub">${hhmm(r.mulai)}–${hhmm(r.tanya)}</td><td class="sub">${hhmm(r.tanya)}–${hhmm(r.selesai)}</td>
      <td><span class="kls">${esc(r.kelas)}</span></td><td>${esc(r.g.kelompok)}</td>
      <td class="wrap-cell"><span class="clamp" title="${esc(r.g.judul)}">${esc(r.g.judul)}</span></td></tr>`;
    tbl.innerHTML = `<thead><tr><th class="num">No</th><th>Waktu</th><th>Presentasi</th><th>Tanya jawab</th><th>Kelas</th><th>Kelompok</th><th>Judul proyek</th></tr></thead><tbody>
      <tr class="sesi"><td colspan="7">Sesi pagi · ${hhmm(JADWAL.sesi[0].mulai)}–${hhmm(JADWAL.sesi[0].selesai)} · ${pagi.length} kelompok</td></tr>
      ${pagi.map(row).join('')}
      <tr class="istirahat"><td colspan="7">Jeda ${hhmm(JADWAL.sesi[0].selesai)}–${hhmm(JADWAL.sesi[1].mulai)}</td></tr>
      <tr class="sesi"><td colspan="7">Sesi siang · ${hhmm(JADWAL.sesi[1].mulai)}–${hhmm(last.selesai)} · ${siang.length} kelompok</td></tr>
      ${siang.map(row).join('')}</tbody>`;
    tbl.querySelectorAll('tr.grp').forEach(tr => tr.onclick = () => onPick(tr.dataset.k, tr.dataset.g));
    $('#jd-csv').onclick = () => {
      const q = v => '"' + String(v ?? '').replace(/"/g, '""') + '"';
      const lines = [['No', 'Sesi', 'Mulai', 'Selesai', 'Presentasi', 'Tanya jawab', 'Kelas', 'Kelompok', 'Judul proyek', 'Repositori'].map(q).join(',')]
        .concat(rows.map(r => [r.no, r.sesi, hhmm(r.mulai), hhmm(r.selesai), `${hhmm(r.mulai)}-${hhmm(r.tanya)}`, `${hhmm(r.tanya)}-${hhmm(r.selesai)}`,
          r.kelas, r.g.kelompok, r.g.judul, r.g.url || r.g.repo].map(q).join(',')));
      const blob = new Blob(['\ufeff' + lines.join('\n')], { type: 'text/csv;charset=utf-8' });
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'jadwal_presentasi_mlops.csv';
      document.body.appendChild(a); a.click(); a.remove(); URL.revokeObjectURL(a.href);
    };
  }

  // ---------------- render ----------------
  fetch('data/summary.json', { cache: 'no-store' }).then(r => r.json()).then(D => {
    const classes = D.classes || [{ kelas: D.kelas, generated: D.generated, groups: D.groups }];
    const tabs = $('#tabs');
    tabs.innerHTML = classes.map(c => {
      const n = c.groups.reduce((s, g) => s + g.members.length, 0);
      return `<button type="button" role="tab" data-k="${esc(c.kelas)}">Kelas ${esc(c.kelas)}<span>${c.groups.length} kelompok · ${n} mahasiswa</span></button>`;
    }).join('');
    // hash: #RA atau #RA/kelompok-3
    const parseHash = () => { const [k, g] = decodeURIComponent(location.hash.slice(1)).split('/'); return { k, g }; };
    let current = null;
    const pick = (k, gslug) => {
      const C = classes.find(c => c.kelas === k) || classes[0];
      tabs.querySelectorAll('button').forEach(b => b.setAttribute('aria-selected', b.dataset.k === C.kelas));
      renderSchedule(schedRows, C.kelas, (k, g) => { pick(k, g); selectGroup(g, true); });
      if (current !== C) { current = C; renderClass(C, gslug); }
      else if (gslug) selectGroup(gslug, false);
    };
    tabs.querySelectorAll('button').forEach(b => b.onclick = () => pick(b.dataset.k));
    // hanya hash kelas (#RA, #RA/kelompok-3) yang dipakai; tautan bagian (#sec-…) diabaikan
    window.addEventListener('hashchange', () => { const h = parseHash(); if (classes.some(c => c.kelas === h.k)) pick(h.k, h.g); });
    const schedRows = buildSchedule(classes);

    let selectGroup = () => {};

    function renderClass(C, gslug) {
      const G = [...C.groups].sort((a, b) => gnum(a.kelompok) - gnum(b.kelompok));
      $('#mk').textContent = `${D.mata_kuliah} · Kelas ${C.kelas}`;
      $('#gen').textContent = `Data diperbarui ${C.generated || D.generated}.`;
      const ok = G.filter(g => g.status === 'ok');
      const students = G.flatMap(g => g.members.map(m => ({ ...m, kelompok: g.kelompok, status: g.status })));
      const noCommit = students.filter(m => m.status === 'ok' && !m.commits);
      const lowF = students.filter(m => m.status === 'ok' && m.commits && m.faktor != null && m.faktor < 0.6);
      const failed = G.filter(g => g.status !== 'ok');
      const rosterW = G.filter(g => (g.roster_warnings || []).length);
      const meanSer = avg(ok.map(g => g.keseriusan.score));

      // ---- KPI ----
      $('#kpis').innerHTML = [
        [G.length, 'Kelompok'], [students.length, 'Mahasiswa'],
        [ok.reduce((s, g) => s + g.stats.commits_kerja, 0), 'Commit kerja'],
        [ok.reduce((s, g) => s + g.stats.prs_merged, 0), 'PR di-merge'],
        [fmt(meanSer, 1), 'Rata-rata keseriusan'],
        [noCommit.length, 'Mahasiswa tanpa commit', noCommit.length > 0],
        [failed.length, 'Repo gagal dianalisis', failed.length > 0],
      ].map(([v, l, a]) => `<div class="ev-kpi ${a ? 'alert' : ''}"><div class="v">${v}</div><div class="l">${l}</div></div>`).join('');

      // ---- hal yang perlu perhatian ----
      const gl = g => `<a data-g="${slug(g)}">${esc(g)}</a>`;
      const attn = [];
      if (noCommit.length) attn.push(['bad', `${noCommit.length} mahasiswa tanpa commit`, noCommit.map(m => `${esc(m.nama)} (${gl(m.kelompok)})`).join(', ')]);
      if (lowF.length) attn.push(['warn', `${lowF.length} mahasiswa faktor &lt; 0,6`, lowF.map(m => `${esc(m.nama)} ${fmt(m.faktor)} (${gl(m.kelompok)})`).join(', ')]);
      if (failed.length) attn.push(['bad', `${failed.length} repo gagal dianalisis`, failed.map(g => `${gl(g.kelompok)}: ${esc(g.error)}`).join('; ')]);
      if (rosterW.length) attn.push(['warn', `Catatan roster di ${rosterW.length} kelompok`, rosterW.map(g => `${gl(g.kelompok)} (${g.roster_warnings.length})`).join(', ')]);
      if (!attn.length) attn.push(['good', 'Tidak ada catatan', 'Semua mahasiswa memiliki commit dan faktor kontribusi minimal 0,6.']);
      const attnEl = $('#attn');
      attnEl.innerHTML = attn.map(([c, t, b]) => `<div class="attn-item ${c}"><b>${t}</b>${b}</div>`).join('');
      attnEl.querySelectorAll('a[data-g]').forEach(a => a.onclick = () => selectGroup(a.dataset.g, true));

      // ---- peta kelas: skor keseriusan ----
      const rank = $('#rank');
      const ranked = [...G].sort((a, b) => (b.keseriusan?.score ?? -1) - (a.keseriusan?.score ?? -1));
      rank.innerHTML = ranked.map(g => {
        const s = g.keseriusan?.score;
        return `<button type="button" data-g="${slug(g.kelompok)}"><span>${esc(g.kelompok)}</span>` +
          (s == null ? `<span class="na">tidak dianalisis</span><span></span>` :
            `<span class="rtrack"><span class="rfill" style="width:${s}%"></span>${meanSer != null ? `<span class="rmark" style="left:${meanSer}%"></span>` : ''}</span><span class="rv">${fmt(s, 1)}</span>`) +
          '</button>';
      }).join('');
      rank.querySelectorAll('button').forEach(b => {
        const g = G.find(x => slug(x.kelompok) === b.dataset.g);
        b.onclick = () => selectGroup(b.dataset.g, true);
        if (g.status === 'ok') hoverTip(b, `<b>${esc(g.kelompok)}</b> · ${esc(g.judul)}<br>keseriusan ${fmt(g.keseriusan.score, 1)} · kesesuaian ${fmt(g.kesesuaian.mean)}<br>${g.stats.commits_kerja} commit kerja · ${g.stats.prs_merged} PR merged · ${g.stats.active_days} hari aktif`);
      });

      // ---- peta kelas: matriks faktor anggota ----
      const mx = $('#matrix');
      mx.innerHTML = G.map(g => `<div class="mx-row" data-g="${slug(g.kelompok)}" role="button" tabindex="0"><span class="gl">${esc(g.kelompok)}</span><span class="mx-cells">` +
        g.members.map((m, i) => {
          const t = g.status === 'ok' ? tier(m.faktor) : 'na';
          const first = String(m.nama).replace(/\(.*?\)/g, '').trim().split(/\s+/)[0];
          return `<span class="mx-cell ${t}" data-m="${i}">${esc(first)}<b>${g.status === 'ok' ? fmt(m.faktor) : '–'}</b></span>`;
        }).join('') + '</span></div>').join('');
      mx.querySelectorAll('.mx-row').forEach(row => {
        const g = G.find(x => slug(x.kelompok) === row.dataset.g);
        row.onclick = () => selectGroup(row.dataset.g, true);
        row.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); selectGroup(row.dataset.g, true); } };
        row.querySelectorAll('.mx-cell').forEach(c => {
          const m = g.members[+c.dataset.m];
          hoverTip(c, g.status !== 'ok' ? `<b>${esc(m.nama)}</b><br>repo tidak dianalisis` :
            `<b>${esc(m.nama)}</b>${m.login ? ' · @' + esc(m.login) : ''}<br>faktor ${fmt(m.faktor)} (${tierTxt[tier(m.faktor)]}) · porsi ${pct(m.share)}<br>${m.commits} commit · ${m.pr_merged} PR merged · ${m.hari_aktif} hari aktif`);
        });
      });

      // ---- rekap kelompok ----
      const ov = G.map(g => ({
        g, kelompok: g.kelompok, judul: g.judul, repo: g.repo,
        commits: g.stats?.commits_kerja ?? null, prs: g.stats?.prs_merged ?? null,
        serius: g.keseriusan?.score ?? null, sesuai: g.kesesuaian?.mean ?? null,
        aktif: g.status === 'ok' ? g.members.filter(m => m.commits > 0).length : null,
        n: g.members.length,
        hari: g.stats ? g.stats.active_days : null,
        fmin: g.status === 'ok' ? Math.min(...g.members.map(m => m.faktor ?? 1)) : null,
      }));
      sortableTable($('#overview'), [
        { key: 'kelompok', label: 'Kelompok', sort: r => gnum(r.kelompok) },
        { key: 'judul', label: 'Judul proyek', wrap: true, render: r => `<span class="clamp" title="${esc(r.judul)}">${esc(r.judul)}</span>${r.g.url ? `<a href="${esc(r.g.url)}" target="_blank" rel="noopener" onclick="event.stopPropagation()" style="font-size:.78rem">${esc(r.repo)}</a>` : `<span class="err" style="font-size:.78rem">${esc(r.repo)}</span>`}` },
        { key: 'commits', label: 'Commit kerja', num: true, render: r => r.commits ?? '–' },
        { key: 'prs', label: 'PR merged', num: true, render: r => r.prs ?? '–' },
        { key: 'hari', label: 'Hari aktif', num: true, render: r => r.hari ?? '–' },
        { key: 'aktif', label: 'Anggota aktif', num: true, render: r => r.aktif == null ? '–' : `${r.aktif}/${r.n}` },
        { key: 'fmin', label: 'Faktor min.', num: true, render: r => r.fmin == null ? '–' : `<span class="pill ${tier(r.fmin)}" title="${tierTxt[tier(r.fmin)]}">${fmt(r.fmin)}</span>` },
        { key: 'sesuai', label: 'Kesesuaian', num: true, render: r => r.sesuai == null ? '–' : bar(r.sesuai, 1, fmt(r.sesuai)) },
        { key: 'serius', label: 'Keseriusan', num: true, render: r => r.g.status !== 'ok' ? `<span class="pill bad" title="${esc(r.g.error)}">tidak dianalisis</span>` : seriousPill(r.serius) },
      ], ov, r => selectGroup(slug(r.kelompok), true));

      // ---- tabel mahasiswa ----
      const sel = $('#f-group'), fst = $('#f-status'), fq = $('#f-search');
      sel.innerHTML = '<option value="">Semua kelompok</option>' + G.map(g => `<option>${esc(g.kelompok)}</option>`).join('');
      fq.value = ''; fst.value = '';
      const stTable = sortableTable($('#students'), [
        { key: 'kelompok', label: 'Kelompok', sort: r => gnum(r.kelompok) },
        { key: 'nama', label: 'Nama' }, { key: 'nim', label: 'NIM', render: r => r.nim ? esc(r.nim) : '–' },
        { key: 'login', label: 'GitHub', render: r => r.login ? `<a href="https://github.com/${esc(r.login)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">${esc(r.login)}</a>` : '<span style="color:var(--muted)">(kosong)</span>' },
        { key: 'commits', label: 'Commit', num: true, render: r => r.commits ?? '–' },
        { key: 'pr_merged', label: 'PR', num: true, render: r => r.pr_merged ?? '–' },
        { key: 'hari_aktif', label: 'Hari aktif', num: true, render: r => r.hari_aktif ?? '–' },
        { key: 'konsistensi', label: 'Kesesuaian', num: true, render: r => fmt(r.konsistensi) },
        { key: 'share', label: 'Porsi', num: true, render: r => r.share == null ? '–' : bar(r.share, 0.5, pct(r.share)) },
        { key: 'faktor', label: 'Faktor', num: true, render: r => statusPill(r.faktor) },
      ], students, r => selectGroup(slug(r.kelompok), true), r => r.status !== 'ok' ? 'dim' : '');
      const filt = () => {
        const q = fq.value.trim().toLowerCase(), k = sel.value, st = fst.value;
        const rows = students.filter(m => (!k || m.kelompok === k) &&
          (!st || (st === 'attn' ? needsAttn(m) : (m.faktor ?? 0) >= 0.9)) &&
          (!q || [m.nama, m.nim, m.login].some(x => String(x ?? '').toLowerCase().includes(q))));
        stTable.update(rows);
        $('#f-count').textContent = `${rows.length} dari ${students.length} mahasiswa`;
      };
      sel.onchange = filt; fst.onchange = filt; fq.oninput = filt; filt();

      // ---- rincian: satu kelompok per tampilan ----
      const gsel = $('#gsel'), host = $('#groups');
      gsel.innerHTML = G.map(g => {
        const t = g.status === 'ok' ? sTier(g.keseriusan.score) : 'bad';
        return `<button type="button" role="tab" data-g="${slug(g.kelompok)}" style="--c:var(--${t === 'na' ? 'muted' : t})" title="${g.status === 'ok' ? 'keseriusan ' + fmt(g.keseriusan.score, 1) : 'tidak dianalisis'}"><span class="dot"></span>${esc(g.kelompok)}</button>`;
      }).join('');
      gsel.querySelectorAll('button').forEach(b => b.onclick = () => selectGroup(b.dataset.g, false));
      let idx = 0;
      selectGroup = (gs, scroll) => {
        const i = G.findIndex(g => slug(g.kelompok) === gs);
        idx = i < 0 ? 0 : i;
        const g = G[idx];
        gsel.querySelectorAll('button').forEach((b, j) => b.setAttribute('aria-selected', j === idx));
        host.innerHTML = ''; host.appendChild(groupCard(g));
        $('#gprev').disabled = idx === 0; $('#gnext').disabled = idx === G.length - 1;
        history.replaceState(null, '', '#' + C.kelas + '/' + slug(g.kelompok));
        if (scroll) $('#sec-rincian').scrollIntoView({ behavior: 'smooth' });
      };
      $('#gprev').onclick = () => idx > 0 && selectGroup(slug(G[idx - 1].kelompok), false);
      $('#gnext').onclick = () => idx < G.length - 1 && selectGroup(slug(G[idx + 1].kelompok), false);
      selectGroup(gslug || slug(G[0].kelompok), false);
    }
    const h = parseHash();
    pick(h.k, h.g);
  }).catch(e => {
    $('#groups').innerHTML = `<p class="err">Gagal memuat data/summary.json: ${esc(e.message)}</p>`;
  });
})();
