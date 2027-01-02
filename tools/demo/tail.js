// Tells the page around what the two trains are doing, and a finger shows how they are driven until somebody touches the phone.
(() => {
  navigator.bluetooth.requestDevice = async () => { throw new DOMException('demo', 'NotFoundError'); }; // there is no third train
  const style = document.createElement('style');
  style.textContent = '#finger{position:fixed;inset:auto;left:0;top:0;margin:-23px;width:46px;height:46px;padding:0;border-radius:50%;border:3px solid #fff;background:#ffffff66;box-shadow:0 2px 10px #0008;pointer-events:none;z-index:99;opacity:0}#finger.d{background:#ffffffaa;box-shadow:0 0 0 9px #ffffff55,0 3px 12px #000a}body{user-select:none}html,body{overscroll-behavior:auto!important}';
  document.head.append(style);
  const finger = document.createElement('div'); finger.id = 'finger'; document.body.append(finger);
  const jobs = []; let job = null, at = [200, 620], seen = 0, last = 0, free = false;
  const mid = (e) => { const r = e.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; };
  const knob = (t, v) => { const e = t.el.querySelector('input'), r = e.getBoundingClientRect(); return [r.x + 19 + (r.width - 38) * (v - e.min) / (e.max - e.min), r.y + r.height / 2]; };
  const ease = (k) => k * k * (3 - 2 * k);
  function begin(j) {
    const t = trains[j.train];
    if (!t || !t.connected) return null;
    return { ...j, t, from: at, to: 'speed' in j ? knob(t, t.speed) : mid(t.el.querySelector(j.tap)), start: last, was: t.speed };
  }
  function play(now) {
    last = now;
    if (!job && jobs.length && !document.querySelector('dialog[open]')) job = begin(jobs.shift());
    if (job) {
      const way = (now - job.start) / 380, hold = (now - job.start - 380) / ('speed' in job ? 420 : 130);
      if (way < 1) at = job.from.map((x, i) => x + (job.to[i] - x) * ease(way));
      else if (hold < 1) {
        finger.className = 'd';
        if ('speed' in job) { const v = Math.round((job.was + (job.speed - job.was) * ease(hold)) / 5) * 5; if (v !== job.t.speed) go(job.t, v); at = knob(job.t, job.t.speed); } else at = job.to;
      } else {
        if ('speed' in job) { go(job.t, job.speed); at = knob(job.t, job.speed); } else job.t.el.querySelector(job.tap).click();
        finger.className = ''; job = null; seen = now;
      }
    }
    const show = job || jobs.length ? 1 : Math.max(0, 1 - Math.max(0, now - seen - 250) / 350);
    finger.style.opacity = free || !seen && !job ? 0 : show; finger.style.translate = at[0] + 'px ' + at[1] + 'px';
    parent.postMessage({ trains: trains.slice(0, 2).map((t) => ({ on: !!t.connected, speed: t.sent || 0, want: t.speed, light: t.light, lit: t.lit || 0 })) }, '*');
    requestAnimationFrame(play);
  }
  // the page around changes the language; the trains keep a name that a person gave them
  addEventListener('message', (e) => {
    const l = e.source === parent && e.data && e.data.lang;
    if (!l || !Object.hasOwn(TEXT, l) || l === lang) return;
    const same = trains.filter((t) => t.name === T('set_' + t.set));
    prefs.lang = l; applyPrefs();
    same.forEach((t) => { t.name = T('set_' + t.set); render(t); });
  });
  addEventListener('message', (e) => { if (e.source === parent && e.data && Array.isArray(e.data.jobs) && !free) jobs.push(...e.data.jobs); });
  // a mouse takes over at once, a finger with a tap or the slider: who only scrolls the page over the phone changes nothing
  const take = (e) => { if (!e.isTrusted || free) return; free = true; jobs.length = 0; job = null; parent.postMessage({ free: true }, '*'); };
  addEventListener('pointerdown', (e) => { if (e.pointerType === 'mouse') take(e); }, true);
  for (const kind of ['click', 'input']) addEventListener(kind, take, true);
  addEventListener('keydown', (e) => { if (e.key !== 'Tab') take(e); }, true);
  document.activeElement?.blur();
  requestAnimationFrame(play);
})();
