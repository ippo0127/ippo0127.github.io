// Shows deck.pdf (Beamer, one PDF page per overlay step) one step at a time, with PDF.js.
// deck.json: frames = [first page, last page] of each slide; anim[page] = videos placed over the still frame (rect in % of the page).
const $ = id => document.getElementById(id), stage = $('stage'), msg = $('msg');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
let pdfjs, pdf, deck, cur = 0, jumps = 0, canvases = new Map(), turn = 0;

const clamp = p => Math.min(Math.max(p, 1), deck.pages);
const frameOf = p => deck.frames.findIndex(f => p <= f[1]);
const fromHash = () => clamp(parseInt((location.hash.match(/^#p=(\d+)$/) || [])[1] || '1', 10));

async function canvasOf(p) {
  const w = Math.round(stage.clientWidth * Math.min(devicePixelRatio || 1, 3)), key = p + '@' + w;
  if (!canvases.has(key)) {
    canvases.set(key, (async () => {
      const page = await pdf.getPage(p), v = page.getViewport({ scale: w / page.getViewport({ scale: 1 }).width });
      const c = document.createElement('canvas'); c.width = Math.round(v.width); c.height = Math.round(v.height);
      await page.render({ canvas: c, viewport: v, annotationMode: pdfjs.AnnotationMode.DISABLE }).promise;
      return c;
    })());
    canvases.get(key).catch(() => canvases.delete(key));
    for (const k of canvases.keys()) { if (canvases.size <= 8) break; if (k !== key) canvases.delete(k); }
  }
  return canvases.get(key);
}
function videosOf(p) {
  return (deck.anim[p] || []).map(a => {
    const v = document.createElement('video');
    v.src = a.src; v.muted = true; v.playsInline = true; v.loop = a.loop; v.preload = 'auto';
    if (calm) v.controls = true; else v.autoplay = true;        // reduced motion: the reader starts it
    v.setAttribute('aria-hidden', calm ? 'false' : 'true');
    ['left', 'top', 'width', 'height'].forEach((k, i) => v.style[k] = a.rect[i] + '%');
    v.onerror = () => v.remove();                               // the still frame on the page stays
    setTimeout(() => { if (v.readyState < 2) v.style.background = 'none'; }, 2500);   // slow network: show the still frame meanwhile
    return v;
  });
}
async function linksOf(p) {
  const page = await pdf.getPage(p), [x0, y0, x1, y1] = page.view, out = [];
  for (const n of await page.getAnnotations()) {
    if (n.subtype !== 'Link') continue;
    const a = document.createElement('a'), [l, b, r, t] = n.rect;
    a.style.cssText = `left:${100 * (l - x0) / (x1 - x0)}%;top:${100 * (y1 - t) / (y1 - y0)}%;width:${100 * (r - l) / (x1 - x0)}%;height:${100 * (t - b) / (y1 - y0)}%`;
    a.tabIndex = -1;
    if (n.url) { a.href = n.url; a.target = '_blank'; a.rel = 'noopener'; a.title = n.url; }
    else if (n.action === 'GoBack') { a.href = '#'; a.title = 'Back'; a.onclick = e => { e.preventDefault(); back(); }; }
    else if (n.dest) {
      const d = typeof n.dest === 'string' ? await pdf.getDestination(n.dest) : n.dest;
      if (!d) continue;
      const q = typeof d[0] === 'object' ? await pdf.getPageIndex(d[0]) + 1 : d[0] + 1;
      a.href = '#p=' + q; a.onclick = e => { e.preventDefault(); jump(q); };
    } else continue;
    a.addEventListener('click', e => e.stopPropagation());
    out.push(a);
  }
  return out;
}
async function show(p) {
  cur = p; const t = ++turn;
  $('count').textContent = `${p} / ${deck.pages}`;
  $('prev').disabled = $('first').disabled = p === 1; $('next').disabled = p === deck.pages; $('skip').disabled = frameOf(p) === deck.frames.length - 1;
  try {
    const [c, links] = await Promise.all([canvasOf(p), linksOf(p)]);
    if (t !== turn) return;
    stage.replaceChildren(c, ...videosOf(p), ...links);
    if (!calm) for (const v of stage.querySelectorAll('video')) v.play().catch(e => { if (e.name === 'NotAllowedError') v.controls = true; });  // e.g. low power mode
    stage.setAttribute('aria-label', `Slide page ${p} of ${deck.pages}`);
    if (p < deck.pages) { canvasOf(p + 1); for (const a of deck.anim[p + 1] || []) fetch(a.src).catch(() => {}); }
  } catch (e) { if (t === turn) fail(e); }
}
function step(p) { p = clamp(p); if (p === cur) return; history.replaceState({ jumps }, '', '#p=' + p); show(p); }
function jump(p) { p = clamp(p); if (p === cur) return; jumps++; history.pushState({ jumps }, '', '#p=' + p); show(p); }
function back() { if (jumps > 0) history.back(); }
addEventListener('popstate', e => { jumps = e.state?.jumps || 0; if (deck) show(fromHash()); });
const next = () => step(cur + 1), prev = () => step(cur - 1);
const skip = d => {                                             // next slide / start of this slide, then the previous slide
  const i = frameOf(cur), f = deck.frames;
  step(d > 0 ? (f[i + 1] || [cur])[0] : cur > f[i][0] ? f[i][0] : (f[i - 1] || f[0])[0]);
};
function full() {
  const v = $('view'), on = document.fullscreenElement || document.webkitFullscreenElement;
  if (on) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
  else Promise.resolve((v.requestFullscreen || v.webkitRequestFullscreen).call(v)).catch(() => {});
}
function fail(e) {
  console.error(e);
  msg.innerHTML = 'The slides could not be loaded.<br><a href="' + document.body.dataset.pdf + '">Open the PDF</a>';
  stage.replaceChildren(msg);
}
$('next').onclick = next; $('prev').onclick = prev; $('skip').onclick = () => skip(1); $('first').onclick = () => skip(-1); $('full').onclick = full;
if (!($('view').requestFullscreen || $('view').webkitRequestFullscreen)) $('full').hidden = true;
addEventListener('keydown', e => {
  if (!deck || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === ' ' && e.target.closest('button, a, video')) return;
  const k = { ArrowRight: next, PageDown: next, ' ': e.shiftKey ? prev : next, ArrowLeft: prev, PageUp: prev, ArrowDown: () => skip(1), ArrowUp: () => skip(-1),
    Home: () => jump(1), End: () => jump(deck.pages), f: full, Backspace: back }[e.key];
  if (k) { e.preventDefault(); k(); }
});
let sx = null, sy = 0, swiped = false;
stage.addEventListener('touchstart', e => { sx = e.touches.length === 1 ? e.touches[0].clientX : null; sy = e.touches[0].clientY; swiped = false; }, { passive: true });
stage.addEventListener('touchend', e => {
  if (sx === null) return;
  const dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy;
  if (Math.abs(dx) > 40 && Math.abs(dx) > 1.5 * Math.abs(dy)) { swiped = true; dx < 0 ? next() : prev(); }
});
stage.addEventListener('click', e => {                          // left quarter: back one step; elsewhere: forward
  if (swiped) { swiped = false; return; }
  if (!deck || e.target.closest('video[controls]')) return;
  const r = stage.getBoundingClientRect(); (e.clientX - r.left) < r.width / 4 ? prev() : next();
});
let rt; new ResizeObserver(() => { clearTimeout(rt); rt = setTimeout(async () => {   // redraw sharply; the videos keep playing
  if (!cur) return; const t = turn, c = await canvasOf(cur); if (t === turn) stage.querySelector('canvas')?.replaceWith(c); }, 150); }).observe(stage);

const get = async (u, as) => { const r = await fetch(u); if (!r.ok) throw new Error(u + ' ' + r.status); return r[as](); };
try {
  const worker = new URL('./pdfjs/pdf.worker.mjs', import.meta.url).href;
  const files = [get('deck.json', 'json'), get('deck.pdf', 'arrayBuffer')];   // everything in parallel
  files.forEach(f => f.catch(() => {})); fetch(worker).catch(() => {});       // (the worker: into the browser cache)
  pdfjs = await import('./pdfjs/pdf.mjs');
  pdfjs.GlobalWorkerOptions.workerSrc = worker;
  deck = await files[0];
  pdf = await pdfjs.getDocument({ data: await files[1] }).promise;
  jumps = history.state?.jumps || 0;
  await show(fromHash());
} catch (e) { fail(e); }
