/* Halaman ringkasan evaluasi proyek – membaca data/summary.json
   (dihasilkan oleh evaluate_repo.py). */
(function () {
  const SERIES = ['var(--series-1)', 'var(--series-2)', 'var(--series-3)', 'var(--series-4)', 'var(--series-5)'];
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fmt = (v, d = 2) => v == null || Number.isNaN(v) ? '–' : Number(v).toFixed(d);
  const pct = v => v == null ? '–' : Math.round(v * 100) + '%';
  const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-');
  const tip = $('#tip');

  function showTip(html, ev) {
    tip.innerHTML = html; tip.style.opacity = 1;
    const x = ev.pageX + 14, y = ev.pageY - 10;
    const w = tip.offsetWidth;
    tip.style.left = (x + w > window.scrollX + innerWidth - 10 ? ev.pageX - w - 14 : x) + 'px';
    tip.style.top = y + 'px';
  }
  const hideTip = () => { tip.style.opacity = 0; };

  const bar = (v, max = 1, label) =>
    `<span class="bar"><span class="track"><span class="fill" style="width:${Math.max(0, Math.min(1, (v ?? 0) / max)) * 100}%"></span></span>${label ?? ''}</span>`;

  function statusPill(f) {
    if (f == null) return '–';
    const cls = f >= 0.9 ? 'good' : f >= 0.6 ? 'warn' : 'bad';
    const txt = f >= 0.9 ? 'penuh' : f >= 0.6 ? 'sedang' : 'rendah';
    return `<span class="pill ${cls}" title="${txt}">${fmt(f)} · ${txt}</span>`;
  }
  function seriousPill(s) {
    if (s == null) return '–';
    const cls = s >= 80 ? 'good' : s >= 60 ? 'warn' : 'bad';
    return `<span class="pill ${cls}">${fmt(s, 1)}</span>`;
  }

  // ---------------- tabel yang bisa diurutkan ----------------
  function sortableTable(table, cols, rows, onRow) {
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
        `<th class="sortable ${c.num ? 'num' : ''}" data-k="${c.key}">${c.label}${key === c.key ? (dir > 0 ? ' ▲' : ' ▼') : ''}</th>`).join('') +
        '</tr></thead><tbody>' + data.map((r, i) =>
          `<tr class="${onRow ? 'clickable' : ''}" data-i="${rows.indexOf(r)}">` + cols.map(c =>
            `<td class="${c.num ? 'num' : ''} ${c.wrap ? 'wrap-cell' : ''}">${c.render ? c.render(r) : esc(r[c.key])}</td>`).join('') + '</tr>').join('') +
        '</tbody>';
      table.querySelectorAll('th').forEach(th => th.onclick = () => {
        const k = th.dataset.k; dir = key === k ? -dir : (cols.find(c => c.key === k).num ? -1 : 1); key = k; render();
      });
      if (onRow) table.querySelectorAll('tbody tr').forEach(tr => tr.onclick = () => onRow(rows[+tr.dataset.i]));
    }
    render();
    return { update(newRows) { rows = newRows; render(); } };
  }

  // ---------------- grafik commit harian (stacked bar SVG) ----------------
  function dailyChart(g, colorOf, nameOf) {
    const d = g.daily; if (!d || !d.dates.length) return '<p class="ev-sub">Tidak ada data.</p>';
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
        // segmen teratas: ujung membulat 4px; lainnya persegi, dipisah celah 2px
        svg += top
          ? `<path d="M${x},${y1 + h} V${y1 + 4} Q${x},${y1} ${x + 4},${y1} H${x + inner - 4} Q${x + inner},${y1} ${x + inner},${y1 + 4} V${y1 + h} Z" fill="${colorOf(k)}"/>`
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

  // ---------------- render ----------------
  fetch('data/summary.json', { cache: 'no-store' }).then(r => r.json()).then(D => {
    const classes = D.classes || [{ kelas: D.kelas, generated: D.generated, groups: G }];
    const tabs = $('#tabs');
    tabs.innerHTML = classes.map(c => `<button type="button" data-k="${esc(c.kelas)}">Kelas ${esc(c.kelas)}<span>${c.groups.length} kelompok</span></button>`).join('');
    const pick = k => {
      const C = classes.find(c => c.kelas === k) || classes[0];
      tabs.querySelectorAll('button').forEach(b => b.setAttribute('aria-selected', b.dataset.k === C.kelas));
      if (location.hash.slice(1) !== C.kelas) history.replaceState(null, '', '#' + C.kelas);
      renderClass(C);
    };
    tabs.querySelectorAll('button').forEach(b => b.onclick = () => pick(b.dataset.k));
    window.addEventListener('hashchange', () => pick(location.hash.slice(1)));

    function renderClass(C) {
    const G = C.groups;
    $('#mk').textContent = `${D.mata_kuliah} · Kelas ${C.kelas}`;
    $('#gen').textContent = `Data diperbarui ${C.generated || D.generated}.`;
    const ok = G.filter(g => g.status === 'ok');
    const students = G.flatMap(g => g.members.map(m => ({ ...m, kelompok: g.kelompok, status: g.status })));
    const warnCount = G.reduce((n, g) => n + (g.roster_warnings || []).filter(w => /tertukar|kosong di roster;/.test(w)).length, 0);
    const avg = a => a.length ? a.reduce((s, x) => s + x, 0) / a.length : null;

    $('#kpis').innerHTML = [
      [G.length, 'Kelompok'], [students.length, 'Mahasiswa'],
      [ok.reduce((s, g) => s + g.stats.commits_kerja, 0), 'Commit kerja'],
      [ok.reduce((s, g) => s + g.stats.prs_merged, 0), 'PR di-merge'],
      [fmt(avg(ok.map(g => g.keseriusan.score)), 1), 'Rata-rata keseriusan'],
      [students.filter(m => m.commits === 0).length, 'Mahasiswa tanpa commit'],
      [G.filter(g => g.status !== 'ok').length, 'Repo gagal dianalisis'],
    ].map(([v, l]) => `<div class="ev-kpi"><div class="v">${v}</div><div class="l">${l}</div></div>`).join('');

    // rekap kelompok
    const ov = G.map(g => ({
      g, kelompok: g.kelompok, judul: g.judul, repo: g.repo,
      commits: g.stats?.commits_kerja ?? null, prs: g.stats?.prs_merged ?? null,
      serius: g.keseriusan?.score ?? null, sesuai: g.kesesuaian?.mean ?? null,
      aktif: g.status === 'ok' ? g.members.filter(m => m.commits > 0).length : null,
      n: g.members.length,
      hari: g.stats ? g.stats.active_days : null,
    }));
    sortableTable($('#overview'), [
      { key: 'kelompok', label: 'Kelompok', sort: r => +r.kelompok.replace(/\D/g, '') },
      { key: 'judul', label: 'Judul proyek', wrap: true, render: r => `${esc(r.judul)}<br>${r.g.url ? `<a href="${esc(r.g.url)}" target="_blank" rel="noopener" onclick="event.stopPropagation()" style="font-size:.78rem">${esc(r.repo)}</a>` : `<span class="err" style="font-size:.78rem">${esc(r.repo)}</span>`}` },
      { key: 'commits', label: 'Commit kerja', num: true },
      { key: 'prs', label: 'PR merged', num: true },
      { key: 'hari', label: 'Hari aktif', num: true },
      { key: 'aktif', label: 'Anggota aktif', num: true, render: r => r.aktif == null ? '–' : `${r.aktif}/${r.n}` },
      { key: 'sesuai', label: 'Kesesuaian pesan', num: true, render: r => r.sesuai == null ? '–' : bar(r.sesuai, 1, fmt(r.sesuai)) },
      { key: 'serius', label: 'Keseriusan', num: true, render: r => r.g.status !== 'ok' ? `<span class="pill bad" title="${esc(r.g.error)}">tidak dianalisis</span>` : seriousPill(r.serius) },
    ], ov, r => document.getElementById('g-' + slug(r.kelompok)).scrollIntoView({ behavior: 'smooth' }));

    // tabel mahasiswa
    const sel = $('#f-group');
    sel.innerHTML = '<option value="">Semua kelompok</option>'; $('#f-search').value = '';
    G.forEach(g => sel.insertAdjacentHTML('beforeend', `<option>${esc(g.kelompok)}</option>`));
    const stTable = sortableTable($('#students'), [
      { key: 'kelompok', label: 'Kelompok', sort: r => +r.kelompok.replace(/\D/g, '') },
      { key: 'nama', label: 'Nama' }, { key: 'nim', label: 'NIM', render: r => r.nim ? esc(r.nim) : '–' },
      { key: 'login', label: 'GitHub', render: r => r.login ? `<a href="https://github.com/${esc(r.login)}" target="_blank" rel="noopener">${esc(r.login)}</a>` : '<span style="color:var(--muted)">(kosong)</span>' },
      { key: 'commits', label: 'Commit', num: true, render: r => r.commits ?? '–' },
      { key: 'pr_merged', label: 'PR', num: true, render: r => r.pr_merged ?? '–' },
      { key: 'konsistensi', label: 'Kesesuaian', num: true, render: r => fmt(r.konsistensi) },
      { key: 'share', label: 'Porsi', num: true, render: r => r.share == null ? '–' : bar(r.share, 0.5, pct(r.share)) },
      { key: 'faktor', label: 'Faktor', num: true, render: r => statusPill(r.faktor) },
    ], students);
    const filt = () => {
      const q = $('#f-search').value.trim().toLowerCase(), k = sel.value;
      stTable.update(students.filter(m => (!k || m.kelompok === k) &&
        (!q || [m.nama, m.nim, m.login].some(x => String(x).toLowerCase().includes(q)))));
    };
    sel.onchange = filt; $('#f-search').oninput = filt;

    // rincian kelompok
    const host = $('#groups');
    host.innerHTML = '';
    const warnHtml = g => (g.roster_warnings || []).length ? `<div class="note warn-note"><i class="fas fa-circle-info"></i> <b>Catatan roster:</b><ul>${g.roster_warnings.map(w => `<li>${esc(w)}</li>`).join('')}</ul></div>` : '';
    G.forEach(g => {
      const card = document.createElement('div');
      card.className = 'ev-card'; card.id = 'g-' + slug(g.kelompok);
      if (g.status !== 'ok') {
        card.innerHTML = `<p class="eyebrow" style="margin:0">${esc(g.kelompok)}</p><h3>${esc(g.judul)}</h3>
          <p class="err"><i class="fas fa-triangle-exclamation"></i> ${esc(g.error)}</p>
          <p class="ev-sub">Anggota: ${g.members.map(m => `${esc(m.nama)}${m.nim ? ' (' + esc(m.nim) + ')' : ''}`).join(', ')}</p>${warnHtml(g)}`;
        host.appendChild(card); return;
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
            <td>${m.nim ? esc(m.nim) : '–'}</td><td>${esc(m.tugas) || '–'}</td>
            <td class="num">${m.commits}</td>
            <td class="num">+${m.additions} / −${m.deletions}</td><td class="num">${m.files}</td><td class="num">${m.hari_aktif}</td>
            <td class="num">${m.pr_merged}/${m.pr_dibuat}</td><td class="num">${m.review}</td>
            <td class="num">${fmt(m.konsistensi)}</td><td class="num">${pct(m.pemenuhan)}</td>
            <td class="num">${pct(m.share)}</td><td class="num">${statusPill(m.faktor)}</td></tr>`).join('')}
          </tbody></table></div>
        ${warnHtml(g)}
        ${g.unmapped.length ? `<div class="note"><i class="fas fa-user-question"></i> Commit dari akun di luar roster: ${g.unmapped.map(u => `${esc(u.identitas)} (${u.commits} commit)`).join(', ')}.</div>` : ''}
        ${g.members.some(m => m.commits === 0) ? `<div class="note" style="background:#fbeceb;color:var(--bad)"><i class="fas fa-triangle-exclamation"></i> Tidak ditemukan commit dari: ${g.members.filter(m => m.commits === 0).map(m => esc(m.nama)).join(', ')}.</div>` : ''}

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
          <div class="ev-table-wrap"><table class="ev"><thead><tr><th>SHA</th><th>Anggota</th><th>Pesan commit</th><th>Label</th><th class="num">Skor</th></tr></thead>
          <tbody>${g.kesesuaian.flagged.map(f => `<tr><td><code>${esc(f.sha)}</code></td><td>${esc(nameOf(f.member))}</td>
            <td class="wrap-cell">${esc(f.subject)}</td><td>${esc(f.label)}</td><td class="num">${fmt(f.score)}</td></tr>`).join('')}</tbody></table></div></details>` : ''}
      `;
      host.appendChild(card);
      bindChart(card, g, chart, nameOf, colorOf);
    });
    }
    pick(location.hash.slice(1));
  }).catch(e => {
    $('#groups').innerHTML = `<p class="err">Gagal memuat data/summary.json: ${esc(e.message)}</p>`;
  });
})();
