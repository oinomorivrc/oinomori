// nav toggle (mobile)
document.addEventListener('DOMContentLoaded', () => {
  const t = document.querySelector('.nav-toggle');
  const n = document.querySelector('.nav');
  if (t && n) t.addEventListener('click', () => {
    const open = n.classList.toggle('open');
    t.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  // residents page
  const root = document.getElementById('residents');
  if (root && window.RESIDENTS) renderResidents(root, window.RESIDENTS);

  // fade-in
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => {
    es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px' }) : null;
  document.querySelectorAll('.reveal').forEach(el => io ? io.observe(el) : el.classList.add('in'));
});

function esc(s) {
  return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

/* ---------- 在籍する人々達: 目元ギャラリー + 紹介オーバーレイ ---------- */
const FRAME = { w: 1597, h: 1171 };
function allMembers() { return (window.RESIDENTS || []).flatMap(g => g.members.map(m => ({ ...m, group: g.role }))); }

function renderResidents(root, groups) {
  const nav = document.createElement('nav');
  nav.className = 'role-nav';
  nav.setAttribute('aria-label', '役職ごとに見る');
  nav.innerHTML = groups.map(g => `<a href="#${g.key}">${esc(g.role)}</a>`).join('');
  root.appendChild(nav);
  const media = window.CAST_MEDIA || {};
  groups.forEach(g => {
    const sec = document.createElement('section');
    sec.className = 'role-group';
    sec.id = g.key;
    sec.innerHTML = `<h2><span class="ink">${esc(g.role)}</span></h2><div class="eyes stagger"></div>`;
    const wrap = sec.querySelector('.eyes');
    g.members.forEach((m, i) => { const t = eyeTile(m, media[m.key]); t.style.setProperty('--i', i); wrap.appendChild(t); });
    root.appendChild(sec);
  });
  // スクロールで見えたら、目元にキャラが右から滑り込む
  const eio = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); eio.unobserve(e.target); }
  }), { rootMargin: '0px 0px -12% 0px' }) : null;
  root.querySelectorAll('.eye').forEach(el => eio ? eio.observe(el) : el.classList.add('in'));
  // 大きな紹介画像は、カーソルを乗せた・触れた人の分だけ先に読み込む（全員分を一度に読まない）
  const warm = e => { const t = e.target.closest && e.target.closest('.eye[data-key]'); if (t) preloadCast(t.dataset.key); };
  document.addEventListener('pointerover', warm, { passive: true });
  document.addEventListener('focusin', warm);
  document.addEventListener('touchstart', warm, { passive: true });
  setupOverlay();
}

const _warmed = new Set();
function preloadCast(key) {
  const md = (window.CAST_MEDIA || {})[key];
  if (!md || _warmed.has(key)) return; _warmed.add(key);
  [md.bg, md.chara].forEach(src => { const i = new Image(); i.decoding = 'async'; i.src = src; });
}

function eyeTile(m, md) {
  const a = document.createElement(md ? 'button' : 'div');
  a.className = 'eye' + (md ? '' : ' soon');
  if (md) { a.type = 'button'; a.dataset.key = m.key; a.setAttribute('aria-label', m.name + 'の紹介を開く'); }
  let pic = `<span class="eye-ph">${esc(m.name.replace(/[\s・]/g, '').slice(0, 1))}</span>`;
  if (md && md.eye) {
    const dir = md.chara.replace(/[^/]+$/, '');   // 目元サムネイル（tools/make_eye_thumbs.py で作成）
    const st = 'width:100%;left:0;top:0';
    pic = `<img class="eb" src="${dir}eye_bg.webp" alt="" loading="lazy" decoding="async" width="720" height="180" style="${st}"><img class="ec" src="${dir}eye_ch.webp" alt="" loading="lazy" decoding="async" width="720" height="180" style="${st}">`;
  }
  a.innerHTML = `<span class="eye-pic">${pic}</span><span class="eye-cap">${m.kana ? `<i class="eye-kana">${esc(m.kana)}</i>` : ''}<b>${esc(m.name)}</b>${m.title ? `<small>${esc(m.title)}</small>` : ''}</span>`;
  return a;
}

let OV = null;
function setupOverlay() {
  OV = document.createElement('div');
  OV.className = 'cast-ov';
  OV.setAttribute('role', 'dialog'); OV.setAttribute('aria-modal', 'true'); OV.hidden = true;
  OV.innerHTML = `
    <div class="cast-ov-bg"></div>
    <button class="ov-close" type="button" aria-label="閉じる">✕</button>
    <button class="ov-prev" type="button" aria-label="前の人物">‹</button>
    <button class="ov-next" type="button" aria-label="次の人物">›</button>
    <div class="ov-inner">
      <div class="ov-frame"><div class="ov-layers"></div></div>
      <p class="ov-hito"></p>
    </div>`;
  document.body.appendChild(OV);
  const list = allMembers().filter(m => (window.CAST_MEDIA || {})[m.key]);
  const idx = k => list.findIndex(m => m.key === k);
  document.addEventListener('click', e => {
    const t = e.target.closest('.eye[data-key]');
    if (t) { location.hash = 'c-' + t.dataset.key; }
  });
  OV.querySelector('.ov-close').onclick = () => close();
  OV.querySelector('.cast-ov-bg').onclick = () => close();
  OV.querySelector('.ov-prev').onclick = () => step(-1);
  OV.querySelector('.ov-next').onclick = () => step(1);
  addEventListener('keydown', e => {
    if (OV.hidden) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') step(-1);
    if (e.key === 'ArrowRight') step(1);
  });
  function step(d) { const cur = (location.hash.match(/^#c-(.+)$/) || [])[1]; const i = idx(cur); if (i < 0) return; location.hash = 'c-' + list[(i + d + list.length) % list.length].key; }
  function close() { if (location.hash.startsWith('#c-')) history.pushState('', document.title, location.pathname + location.search); route(); }
  function route() {
    const k = (location.hash.match(/^#c-(.+)$/) || [])[1];
    const m = k && list.find(x => x.key === k);
    if (m) { const i = idx(k); preloadCast(k); setTimeout(() => { preloadCast(list[(i + 1) % list.length].key); preloadCast(list[(i - 1 + list.length) % list.length].key); }, 800); }
    if (!m) { OV.classList.remove('open', 'settled'); document.body.classList.remove('ov-lock'); setTimeout(() => { if (!OV.classList.contains('open')) OV.hidden = true; }, 500); return; }
    open(m);
  }
  addEventListener('hashchange', route);
  route();
}

function open(m) {
  const md = window.CAST_MEDIA[m.key];
  const fr = OV.querySelector('.ov-frame'), L = OV.querySelector('.ov-layers');
  const W = md.w || FRAME.w, H = md.h || FRAME.h;
  fr.style.aspectRatio = `${W} / ${H}`;
  OV.querySelector('.ov-inner').style.setProperty('--ar', (W / H).toFixed(4));
  const pct = (v, t) => (v / t * 100).toFixed(3) + '%';
  let text = '';
  if (!md.textBaked && m.box) {
    const b = m.box;
    const pos = (bx, extra = '') => `left:${pct(bx[0], W)};top:${pct(bx[1], H)};width:${pct(bx[2], W)};${extra}`;
    const fs = px => `font-size:calc(var(--u) * ${px})`;
    text = `<div class="layer t">
      <div class="t-title tl" style="${pos(b.title, 'width:auto;')}${fs(64)}">${esc(m.title)}</div>
      <div class="t-body" style="${pos(b.body)}${fs(50)}">${m.body.split('\n').map((l, i) => `<span class="tl" style="--d:${(i * 0.08 + .55).toFixed(2)}s">${esc(l)}</span>`).join('')}</div>
      <div class="t-name" style="left:${pct(1245, W)};top:${pct(b.name[1] + 72, H)};${fs(Math.min(140, Math.round(720 / [...m.name].length)))}">${esc(m.name)}</div>
    </div>`;
  }
  L.innerHTML = `
    <img class="layer bg" src="${md.bg}" alt="" decoding="async">
    <img class="layer chara" src="${md.chara}" alt="${esc(m.name)}" decoding="async">
    ${md.fg ? `<img class="layer fg" src="${md.fg}" alt="">` : ''}
    ${text}
    <div class="layer shine"></div>`;
  OV.querySelector('.ov-hito').textContent = (m.hitokoto || []).join('\n');
  OV.setAttribute('aria-label', m.name);
  OV.hidden = false; document.body.classList.add('ov-lock');
  OV.classList.remove('open', 'settled');
  OV.dataset.w = W;
  // 演出が始まる前に（まだ透明なうちに）文字の大きさを合わせ、画像の展開も済ませてから開く
  fr.style.setProperty('--u', (fr.clientWidth / W).toFixed(5) + 'px'); fitText(fr, W);
  const token = OV._token = {};
  const imgs = [...L.querySelectorAll('img.layer')].map(i => (i.decode ? i.decode() : Promise.resolve()).catch(() => {}));
  Promise.race([Promise.all(imgs), new Promise(r => setTimeout(r, 700))]).then(() => {
    if (OV._token !== token) return;
    requestAnimationFrame(() => { void OV.offsetWidth; OV.classList.add('open'); });
    setTimeout(() => { if (OV._token === token) OV.classList.add('settled'); }, 1600);
  });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { if (OV._token === token) fitText(fr, W); });
}

// 紹介文が枠からはみ出したり名前に重ならないよう、文字の大きさと位置を合わせる。
// まず元の改行のまま入る一番大きい字を探し、入らない行だけ読点・句点で折り返して大きさを保つ。
function fitText(fr, W) {
  const body = fr.querySelector('.t-body'), name = fr.querySelector('.t-name'), title = fr.querySelector('.t-title');
  if (!body || !name) return;
  const F = fr.getBoundingClientRect(), u = F.width / W;
  if (!u) return;
  if (!body.dataset.top) { body.dataset.top = body.style.top; body._lines = [...body.querySelectorAll('.tl')].map(l => l.textContent); body._t0 = performance.now(); }
  const baseTop = parseFloat(body.dataset.top), orig = body._lines;
  const late = performance.now() - body._t0 > 500; // 出現の動きが始まった後の組み直しは、動きをやり直さない
  // 名前：帯からはみ出さない大きさに
  for (let ns = 140; ns >= 70; ns -= 6) {
    name.style.fontSize = `calc(var(--u) * ${ns})`;
    const r = name.getBoundingClientRect();
    if (r.width <= 590 * u && r.right <= F.right - 50 * u) break;
  }
  const N0 = name.getBoundingClientRect(), T = title.getBoundingClientRect();
  const N = { top: N0.top + N0.height * 0.14, bottom: N0.bottom, left: N0.left };
  const minTop = (T.bottom - F.top + 8 * u) / F.height * 100;
  const draw = lines => {
    if (lines.join('\n') === body._cur) return;
    body._cur = lines.join('\n');
    body.innerHTML = lines.map((l, i) => `<span class="tl${late ? ' shown' : ''}" style="--d:${(i * 0.08 + .55).toFixed(2)}s">${esc(l)}</span>`).join('');
  };
  const rows = () => [...body.querySelectorAll('.tl')];
  // その行で文字を置ける右端（名前と同じ高さなら名前の手前まで）
  const limit = r => (r.bottom > N.top && r.top < N.bottom) ? N.left - 30 * u : F.right - 24 * u;
  const wide = l => { const r = l.getBoundingClientRect(); return r.right > limit(r); };
  const ok = () => rows().every(l => !wide(l) && l.getBoundingClientRect().bottom <= F.bottom - 14 * u);
  // はみ出す行を、収まる範囲でいちばん後ろの切れ目で折り返す（足すのは2行まで）
  const wrap = () => {
    let lines = orig.slice();
    for (let n = 0; n < 2; n++) {
      draw(lines);
      const els = rows(), i = els.findIndex(wide);
      if (i < 0) return true;
      const el = els[i], node = el.firstChild, s = lines[i], r = el.getBoundingClientRect(), lim = limit(r);
      // 切れ目の候補：読点・句点の後ろ。無ければ「ひらがな→漢字・カタカナ」の境目（語の途中で切らないため）
      let cut = 0, soft = 0;
      const rg = document.createRange();
      for (let k = 8; k <= s.length - 8; k++) {
        const p = '、。'.includes(s[k - 1]), w = /[ぁ-ん]/.test(s[k - 1]) && /[一-龠々ァ-ヶ]/.test(s[k]);
        if (!p && !w) continue;
        rg.setStart(node, 0); rg.setEnd(node, k);
        if (rg.getBoundingClientRect().right > lim) break;
        if (p) cut = k; else soft = k;
      }
      cut = cut || soft;
      if (!cut) return false;
      lines.splice(i, 1, s.slice(0, cut), s.slice(cut));
    }
    draw(lines);
    return true;
  };
  const set = (size, top) => { body.style.fontSize = `calc(var(--u) * ${size})`; body.style.top = top + '%'; };
  const tops = [baseTop, Math.max(minTop, baseTop - 3), minTop];
  // 1) 元の改行のまま入る一番大きい字
  let plain = null;
  draw(orig);
  for (let size = 50; size >= 32 && !plain; size -= 2)
    for (const top of tops) { set(size, top); if (ok()) { plain = [size, top]; break; } }
  // 2) 折り返すのは、それで字がはっきり大きくなるときだけ（元の改行をなるべく保つ）
  for (let size = 50; size >= (plain ? plain[0] + 6 : 32); size -= 2)
    for (const top of tops) { set(size, top); if (wrap() && ok()) return; }
  draw(orig);
  if (plain) set(plain[0], plain[1]);
}

// resize: keep text unit in sync
// 紹介文の文字（フォントB）は開いたときに初めて読み込まれるので、届いたら大きさを合わせ直す
if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', () => {
  if (!OV || OV.hidden) return; const fr = OV.querySelector('.ov-frame'); if (fr) fitText(fr, +OV.dataset.w || FRAME.w); });
addEventListener('resize', () => { if (!OV || OV.hidden) return; const fr = OV.querySelector('.ov-frame'); fr.style.setProperty('--u', (fr.clientWidth / (+OV.dataset.w || FRAME.w)).toFixed(5) + 'px'); fitText(fr, +OV.dataset.w || FRAME.w); });

/* =========================================================
   MOTION
   ========================================================= */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(pointer: fine)').matches;

  document.addEventListener('DOMContentLoaded', () => {
    // --- opening veil: once per session ---
    const veil = document.querySelector('.veil');
    let seen = false;
    try { seen = sessionStorage.getItem('oino-veil') === '1'; sessionStorage.setItem('oino-veil', '1'); } catch (e) {}
    if (veil && (seen || reduce)) { veil.classList.add('skip'); document.documentElement.style.setProperty('--logo-delay', '.9s'); }
    const base = veil && !veil.classList.contains('skip') ? 2.4 : 0.2;

    // --- catch copy: char by char ---
    document.querySelectorAll('.catch').forEach(el => {
      let i = 0;
      el.innerHTML = el.innerHTML.split(/(<br\s*\/?>)/).map(part => part.startsWith('<br') ? part :
        [...part].map(c => `<span class="ch" style="animation-delay:${(base + (i++) * 0.07).toFixed(2)}s">${c}</span>`).join('')).join('');
      if (!veil || veil.classList.contains('skip')) document.documentElement.style.setProperty('--logo-delay', (base + i * 0.07 + .1).toFixed(2) + 's');
      else document.documentElement.style.setProperty('--logo-delay', (base + i * 0.07 + .1).toFixed(2) + 's');
    });

    // --- header shrink + progress bar ---
    const header = document.querySelector('.site-header');
    const bar = document.createElement('div'); bar.className = 'progress'; document.body.appendChild(bar);
    const feats = [...document.querySelectorAll('.feature img')];
    const heroBg = document.querySelector('.hero-bg');
    let ticking = false, wasScrolled = null;
    const update = () => {
      ticking = false;
      const y = scrollY, h = document.documentElement.scrollHeight - innerHeight;
      const rs = feats.map(img => img.parentElement.getBoundingClientRect());   // 先に全部読む
      const sc = y > 40;
      if (sc !== wasScrolled) { header && header.classList.toggle('scrolled', sc); wasScrolled = sc; }
      bar.style.setProperty('--p', h > 0 ? (y / h).toFixed(4) : 0);
      if (heroBg && y < innerHeight * 1.2) heroBg.style.translate = `0 ${(y * .35).toFixed(1)}px`;   // 背景を少し遅らせて奥行きを出す
      feats.forEach((img, i) => {                                               // そのあと書く
        const r = rs[i];
        if (r.bottom < -200 || r.top > innerHeight + 200) return;
        const t = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
        img.style.setProperty('--py', (t * -40).toFixed(1) + 'px');
      });
    };
    const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
    addEventListener('scroll', onScroll, { passive: true }); update();
    // 上の大きな背景が画面外に出たら、ゆっくり拡大と霧を止める
    const heroEl = document.querySelector('.hero');
    if (heroEl && 'IntersectionObserver' in window) new IntersectionObserver(es => es.forEach(e =>
      document.body.classList.toggle('hero-off', !e.isIntersecting))).observe(heroEl);

    // --- extra observers: stagger, role-groups, headings ---
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -10% 0px' });
    const watch = () => document.querySelectorAll('.stagger:not(.in), .role-group:not(.in), .card.reveal:not(.in)').forEach(el => io.observe(el));
    watch(); setTimeout(watch, 300);

    if (reduce) return;

    // --- tilt for cards ---
    if (fine) document.addEventListener('pointermove', e => {
      const c = e.target.closest && e.target.closest('.card, .role-card');
      document.querySelectorAll('.card.tilting, .role-card.tilting').forEach(x => { if (x !== c) { x.style.transform = ''; x.classList.remove('tilting'); } });
      if (!c || !c.classList.contains('in')) return;
      const r = c.getBoundingClientRect(), px = (e.clientX - r.left) / r.width, py = (e.clientY - r.top) / r.height;
      c.classList.add('tilting');
      const k = c.classList.contains('role-card') ? 3 : 7;
      c.style.transform = `perspective(900px) rotateX(${((.5 - py) * k).toFixed(2)}deg) rotateY(${((px - .5) * k).toFixed(2)}deg) translateY(-3px)`;
      c.style.setProperty('--mx', (px * 100).toFixed(1) + '%'); c.style.setProperty('--my', (py * 100).toFixed(1) + '%');
    });

    // --- cursor lantern glow ---
    if (fine) {
      const g = document.createElement('div'); g.className = 'cursor-glow'; document.body.appendChild(g);
      let tx = innerWidth / 2, ty = innerHeight / 2, x = tx, y = ty;
      addEventListener('pointermove', e => { tx = e.clientX; ty = e.clientY; document.body.classList.add('has-pointer'); }, { passive: true });
      document.addEventListener('pointerleave', () => document.body.classList.remove('has-pointer'));
      (function loop() { x += (tx - x) * .12; y += (ty - y) * .12; g.style.transform = `translate(${x}px,${y}px)`; requestAnimationFrame(loop); })();
    }

    // --- particles: petals + fireflies ---
    const cv = document.createElement('canvas'); cv.id = 'fx'; document.body.appendChild(cv);
    const ctx = cv.getContext('2d'); let W, H, dpr;
    const resize = () => { dpr = 1; W = cv.width = innerWidth * dpr; H = cv.height = innerHeight * dpr; cv.style.width = innerWidth + 'px'; cv.style.height = innerHeight + 'px'; };
    resize(); addEventListener('resize', resize);
    const small = innerWidth < 700;
    const rnd = (a, b) => a + Math.random() * (b - a);
    const petals = Array.from({ length: small ? 14 : 26 }, () => newPetal(true));
    const flies = Array.from({ length: small ? 10 : 18 }, () => ({ x: rnd(0, 1), y: rnd(.3, 1), r: rnd(1, 2.4), p: rnd(0, 6.28), s: rnd(.4, 1) }));
    function newPetal(init) { return { x: rnd(-.1, 1.1), y: init ? rnd(-1, 1) : rnd(-.15, -.05), s: rnd(5, 10), vy: rnd(.0006, .0014), vx: rnd(-.0004, .0008), rot: rnd(0, 6.28), vr: rnd(-.03, .03), sw: rnd(0, 6.28), hue: rnd(340, 360), l: rnd(82, 92) }; }
    const spr = document.createElement('canvas'); spr.width = spr.height = 64;   // 蛍の光（一度だけ描く）
    { const s = spr.getContext('2d'), gr = s.createRadialGradient(32, 32, 0, 32, 32, 32);
      gr.addColorStop(0, 'rgba(255,214,150,1)'); gr.addColorStop(.3, 'rgba(232,162,90,.35)'); gr.addColorStop(1, 'rgba(232,162,90,0)');
      s.fillStyle = gr; s.fillRect(0, 0, 64, 64); }
    let mouseX = .5, mouseY = .5;
    addEventListener('pointermove', e => { mouseX = e.clientX / innerWidth; mouseY = e.clientY / innerHeight; }, { passive: true });
    let last = performance.now(), visible = true;
    document.addEventListener('visibilitychange', () => { visible = !document.hidden; last = performance.now(); if (visible) requestAnimationFrame(tick); });
    function tick(now) {
      if (!visible) return;
      if (document.body.classList.contains('ov-lock')) { last = now; requestAnimationFrame(tick); return; }
      const dt = Math.min(50, now - last) / 16.7; last = now;
      ctx.clearRect(0, 0, W, H);
      // fireflies
      flies.forEach(f => {
        f.p += .02 * dt * f.s; f.x += Math.cos(f.p * .7) * .0006 * dt; f.y += Math.sin(f.p) * .0005 * dt;
        if (f.x < -.05) f.x = 1.05; if (f.x > 1.05) f.x = -.05; if (f.y < .2) f.y = 1; if (f.y > 1.05) f.y = .25;
        const a = (Math.sin(f.p * 1.7) + 1) / 2 * .8 + .1, x = f.x * W, y = f.y * H, R = f.r * dpr * 7;
        ctx.globalAlpha = a; ctx.drawImage(spr, x - R, y - R, R * 2, R * 2);
      });
      ctx.globalAlpha = 1;
      // petals
      petals.forEach((p, i) => {
        p.sw += .02 * dt; p.y += p.vy * dt; p.x += (p.vx + Math.sin(p.sw) * .0006 + (mouseX - .5) * .0004) * dt; p.rot += p.vr * dt;
        if (p.y > 1.08 || p.x < -.15 || p.x > 1.15) petals[i] = newPetal(false);
        const x = p.x * W, y = p.y * H, s = p.s * dpr;
        ctx.save(); ctx.translate(x, y); ctx.rotate(p.rot); ctx.scale(1, Math.abs(Math.cos(p.sw * 1.3)) * .7 + .3);
        ctx.fillStyle = `hsla(${p.hue},70%,${p.l}%,.85)`;
        ctx.beginPath(); ctx.moveTo(0, -s); ctx.bezierCurveTo(s * .9, -s * .6, s * .7, s * .7, 0, s); ctx.bezierCurveTo(-s * .7, s * .7, -s * .9, -s * .6, 0, -s); ctx.fill();
        ctx.restore();
      });
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });
})();

/* ---------- cast page parallax ---------- */
document.addEventListener('DOMContentLoaded', () => {
  const sc = document.querySelector('.cast-scroll');
  if (!sc) return;
  const fr = sc.querySelector('.cast-frame');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce) return;
  let mx = 0, my = 0, tx = 0, ty = 0, p = 0;
  const ease = t => 1 - Math.pow(1 - t, 3);
  const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  addEventListener('pointermove', e => { tx = e.clientX / innerWidth - .5; ty = e.clientY / innerHeight - .5; }, { passive: true });
  addEventListener('deviceorientation', e => { if (e.gamma == null) return; tx = clamp(e.gamma / 40, -.5, .5); ty = clamp((e.beta - 40) / 40, -.5, .5); }, { passive: true });
  const read = () => { const r = sc.getBoundingClientRect(); p = clamp(-r.top / (r.height - innerHeight)); };
  addEventListener('scroll', read, { passive: true }); read();
  (function loop() {
    mx += (tx - mx) * .08; my += (ty - my) * .08;
    const s = fr.style, w = fr.clientWidth / 100;
    const pc = ease(clamp(p / .45)), pf = ease(clamp((p - .3) / .4));
    s.setProperty('--bs', (1.12 - .1 * ease(clamp(p / .8))).toFixed(4));
    s.setProperty('--bb', (.55 + .45 * pc).toFixed(3));
    s.setProperty('--bx', (-mx * 1.2 * w).toFixed(1) + 'px'); s.setProperty('--by', (-my * 1.2 * w).toFixed(1) + 'px');
    s.setProperty('--cin', ((1 - pc) * 35).toFixed(2) + '%'); s.setProperty('--co', pc.toFixed(3));
    s.setProperty('--cx', (mx * 2.2 * w).toFixed(1) + 'px'); s.setProperty('--cy', (my * 1.6 * w).toFixed(1) + 'px');
    s.setProperty('--fin', ((1 - pf) * 40).toFixed(1) + 'px'); s.setProperty('--fo', pf.toFixed(3));
    s.setProperty('--fx', (mx * 3.6 * w).toFixed(1) + 'px'); s.setProperty('--fy', (my * 2.6 * w).toFixed(1) + 'px');
    s.setProperty('--fs', (.9 + .1 * pc).toFixed(4));
    s.setProperty('--ry', (mx * 6).toFixed(2) + 'deg'); s.setProperty('--rx', (-my * 4).toFixed(2) + 'deg');
    s.setProperty('--mx', (50 + mx * 80).toFixed(1) + '%'); s.setProperty('--my', (40 + my * 80).toFixed(1) + '%');
    sc.style.setProperty('--ho', (1 - clamp(p / .15)).toFixed(2));
    requestAnimationFrame(loop);
  })();
});

/* ---------- PR動画: タブ・矢印・スワイプで切り替え、押したらその場で再生 ---------- */
// 埋め込みが使えるのは GitHub Pages と手元の確認だけ。それ以外（claude.ai など）では YouTube を開く
const canEmbed = /github\.io$/.test(location.hostname) || location.protocol === 'file:';
const ytThumb = id => `<img src="https://i.ytimg.com/vi/${id}/maxresdefault.jpg" alt="" onerror="if(!this.dataset.f){this.dataset.f=1;this.src='https://i.ytimg.com/vi/${id}/hqdefault.jpg'}else{this.remove()}"><span class="yt-play" aria-hidden="true"></span>`;
const stopVideo = a => { if (a.querySelector('iframe')) { a.innerHTML = ytThumb(a.dataset.yt); a.href = 'https://www.youtube.com/watch?v=' + a.dataset.yt; } };
document.addEventListener('click', e => {
  const a = e.target.closest('a.yt[data-yt]');
  if (!a || a.querySelector('iframe') || !canEmbed) return;
  e.preventDefault();
  const f = document.createElement('iframe');
  f.src = `https://www.youtube-nocookie.com/embed/${a.dataset.yt}?autoplay=1&rel=0`;
  f.title = 'PR動画';
  f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
  f.allowFullscreen = true;
  a.replaceChildren(f);
  a.removeAttribute('href');
});
document.querySelectorAll('.pr-slider').forEach(sl => {
  const track = sl.querySelector('.pr-track'), slides = [...sl.querySelectorAll('.pr-slide')], tabs = [...sl.querySelectorAll('.pr-tabs button')];
  let i = 0;
  const go = n => {
    i = (n + slides.length) % slides.length;
    track.style.transform = `translate3d(${-i * 100}%,0,0)`;
    tabs.forEach((t, k) => t.setAttribute('aria-selected', k === i ? 'true' : 'false'));
    slides.forEach((s, k) => { s.setAttribute('aria-hidden', k === i ? 'false' : 'true'); if (k !== i) s.querySelectorAll('a.yt').forEach(stopVideo); });
  };
  tabs.forEach((t, k) => t.addEventListener('click', () => go(k)));
  sl.querySelector('.pr-prev').addEventListener('click', () => go(i - 1));
  sl.querySelector('.pr-next').addEventListener('click', () => go(i + 1));
  // スワイプ（再生中の動画の上は除く）
  const view = sl.querySelector('.pr-view'); let x0 = null;
  view.addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') x0 = e.clientX; });
  view.addEventListener('pointerup', e => { if (x0 === null) return; const dx = e.clientX - x0; x0 = null; if (Math.abs(dx) > 50) go(i + (dx < 0 ? 1 : -1)); });
  view.addEventListener('pointercancel', () => { x0 = null; });
  go(0);
});
