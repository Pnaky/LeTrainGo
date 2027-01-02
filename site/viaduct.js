// The viaduct with two trains: on the home page the app in the phone drives them, in the blog they ride by themselves.
// The picture is 1920 x 1080. TRAINS with their drawings comes from site/trains.js, made by tools/demo.py.
const Viaduct = (() => {
  // no wires here, so no current collectors on the roofs
  const bare = (s) => s.replace(/<rect x="\d+" y="13" width="15" height="2"[^>]*><path d="M\d+ 13 l6 -4[^>]*>/g, '');
  const glow = (s) => s.replace(/<(rect|path)([^>]*?)fill="#1d2a3d"/g, (m, t, a) => `<${t}${a}fill="#ffdc85"`);
  const WIN = [
    [-32, 3],
    [-18, 0],
    [35, 5],
    [49, 1],
    [78, 2],
    [92, 4],
    [145, 6],
    [159, 7],
  ];
  const people = WIN.map(([x, i]) => `<svg x="${x}" y="22" width="11" height="9" viewBox="0 0 11 9"><g class="who" transform="translate(.6 .1) scale(.153)">${TRAINS.faces[i]}</g></svg>`).join('');
  const W = 840,
    H = (W * 66) / 372,
    UP = 480,
    LOW = 690,
    IN = 1340,
    IN2 = 1010; // IN = middle of the upper tunnel, IN2 of the lower one
  const hole = (y) => (y === UP ? `M1252 ${y + 2}V${y - 12}a88 154 0 0 1 176 0V${y + 2}z` : `M936 ${y + 2}V${y - 12}a74 137 0 0 1 148 0V${y + 2}z`);
  // the windows shine: of the whole first train and of the other locomotive, not of the cars it carries
  const fast = glow(bare(TRAINS.fast)),
    freight = TRAINS.wagons + glow(bare(TRAINS.freight)),
    [vx, , vw] = TRAINS.view.split(' ').map(Number);
  const html = () => `<defs><linearGradient id="bm"><stop offset="0" stop-color="#fff0b8" stop-opacity=".95"/><stop offset="1" stop-color="#fff0b8" stop-opacity="0"/></linearGradient><filter id="bl" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="5"/></filter>
<linearGradient id="ar"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient><linearGradient id="dk"><stop offset=".3" stop-color="#050d1d" stop-opacity="0"/><stop offset=".95" stop-color="#050d1d"/></linearGradient>
${[
  [1, UP, IN],
  [2, LOW, IN2],
]
  .map(([n, y, i]) => `<clipPath id="c${n}"><rect x="-900" y="${y - 205}" width="${i + 900}" height="210"/><path d="${hole(y)}"/></clipPath>`)
  .join('')}</defs>
<g clip-path="url(#c1)"><g id="exp" class="tap"><path id="l1" d="M${W - 20} ${H - 36}L${W + 390} ${H - 86}V${H + 2}L${W - 20} ${H - 28}z" fill="url(#bm)" filter="url(#bl)" opacity="0" pointer-events="none"/><g id="air" fill="#fff" pointer-events="none">${[
    [0.28, 300, 5],
    [0.42, 460, 4],
    [0.6, 380, 6],
    [0.78, 540, 4],
  ]
    .map(([t, l, h]) => `<rect x="${-l - 6}" y="${H * t}" width="${l}" height="${h}" rx="${h / 2}" fill="url(#ar)"/>`)
    .join(
      '',
    )}</g><rect width="${W}" height="${H}" fill="transparent"/><svg width="${W}" height="${H}" viewBox="${TRAINS.view}" overflow="visible">${fast}${people}</svg></g></g>
<g clip-path="url(#c2)"><g id="fre"><g transform="translate(${W} 0) scale(-1 1)"><path id="l2" d="M${W - 26} ${H - 36}L${W + 390} ${H - 86}V${H + 2}L${W - 26} ${H - 28}z" fill="url(#bm)" filter="url(#bl)" opacity="0"/><svg width="${W}" height="${H}" viewBox="${TRAINS.view}" overflow="visible">${freight}</svg></g></g></g>
<path d="${hole(UP)}" fill="url(#dk)" pointer-events="none"/><path d="${hole(LOW)}" fill="url(#dk)" pointer-events="none"/>`;
  // The sky behind the land follows the clock of the one who looks: where the sun or the moon stands, its colors and which light lies on the land.
  const LAT = 48,
    rad = Math.PI / 180,
    mixc = (a, b, t) =>
      '#' +
      [1, 3, 5]
        .map((i) =>
          Math.round(parseInt(a.substr(i, 2), 16) * (1 - t) + parseInt(b.substr(i, 2), 16) * t)
            .toString(16)
            .padStart(2, '0'),
        )
        .join(''),
    clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)),
    ease = (t) => t * t * (3 - 2 * t);
  const SKY = {
    day: ['#0f5cab', '#2a7fcf', '#69b1e6', '#a9d6f2', '#d8eef8'],
    gold: ['#0c2f63', '#1d5d9f', '#7d8fc0', '#f7a27a', '#ffd596'],
    night: ['#030a1c', '#071a3b', '#123262', '#24508a', '#3a6aa6'],
  };
  // The sun of the day: no place is asked for. The clock and the length of a day in the middle of Europe or the USA are enough, the other half of the world has it the other way round
  function when(date = new Date(), hour) {
    const y = date.getFullYear(),
      off = (m) => -new Date(y, m, 1).getTimezoneOffset() / 60,
      a = off(0),
      b = off(6),
      south = a > b,
      h = hour ?? date.getHours() + date.getMinutes() / 60,
      noon = 12 + (-date.getTimezoneOffset() / 60 - Math.min(a, b)),
      n = (date - new Date(y, 0, 1)) / 864e5,
      dec = -23.44 * Math.cos(((rad * 360) / 365) * (n + 10)) * rad * (south ? -1 : 1),
      la = LAT * rad;
    const half = Math.acos(clamp(-Math.tan(la) * Math.tan(dec), -1, 1)) / rad / 15 + 0.15,
      el = Math.asin(Math.sin(la) * Math.sin(dec) + Math.cos(la) * Math.cos(dec) * Math.cos((h - noon) * 15 * rad)) / rad,
      t = ((h - noon + 36) % 24) - 12; // hours from noon
    return { el, rise: noon - half, set: noon + half, sun: (t + half) / (2 * half), moon: (((t + 24) % 24) - half) / (24 - 2 * half) };
  }
  // A body comes up on the left behind the hills, stays under the title, is the highest beside it and goes down behind the mountain
  function way(p, v) {
    const r = 118 - 40 * ease(clamp(Math.sin(Math.PI * clamp(p)) * 1.25)),
      q = clamp(p),
      top = v.top + r + 26,
      cx = Math.min(1175, Math.max(1060, v.right + r + 48)),
      left = Math.max(v.left + 150, Math.min(620, v.left + 420));
    const x = q < 0.5 ? left + (cx - left) * ease(Math.min(1, q / 0.42)) : cx + (Math.max(1150, cx) - cx) * (q - 0.5) * 2;
    let y = 560 - (560 - top) * Math.pow(Math.sin(Math.PI * q), 0.75);
    const low = Math.max(y, Math.min(v.under + r + 12, 505));
    y = low + (y - low) * ease(clamp((x - r - v.right - 8) / 36));
    const out = p < 0 ? -p : p > 1 ? p - 1 : 0;
    return { x, y: y + out * 2600, r };
  }
  function sky(w, v) {
    const day = ease(clamp((w.el - 2) / 7)),
      night = ease(clamp((-w.el - 1.5) / 6));
    return { day, night, sun: way(w.sun > 1.5 ? w.sun - 2 : w.sun, v), moon: way(w.moon > 1.5 ? w.moon - 2 : w.moon, v) };
  }
  const stars = (() => {
    let q = 11;
    const r = () => (q = (q * 16807) % 2147483647) / 2147483647;
    return [...Array(120)]
      .map(() => `<circle r="${(1 + r() * 2.4).toFixed(1)}" cx="${Math.round(r() * 1920)}" cy="${Math.round(40 + Math.pow(r(), 1.3) * 440)}" opacity="${(0.35 + r() * 0.6).toFixed(2)}"/>`)
      .join('');
  })();
  const back =
    () => `<defs><linearGradient id="sg" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="0" y2="1080">${[0, 0.22, 0.38, 0.48, 0.58].map((o) => `<stop class="sk" offset="${o}"/>`).join('')}</linearGradient><radialGradient id="gs"><stop offset="0" stop-color="#ffe9b0" stop-opacity=".95"/><stop offset=".35" stop-color="#ffb98a" stop-opacity=".55"/><stop offset="1" stop-color="#ff9a86" stop-opacity="0"/></radialGradient><radialGradient id="gd"><stop offset="0" stop-color="#fffbe6" stop-opacity=".9"/><stop offset=".4" stop-color="#eaf6ff" stop-opacity=".4"/><stop offset="1" stop-color="#eaf6ff" stop-opacity="0"/></radialGradient><radialGradient id="gm"><stop offset="0" stop-color="#a9c6ee" stop-opacity=".55"/><stop offset=".35" stop-color="#6f97cf" stop-opacity=".28"/><stop offset="1" stop-color="#4a78b5" stop-opacity="0"/></radialGradient><clipPath id="wc"><rect y="880" width="1920" height="200"/></clipPath><clipPath id="ac"><rect y="0" width="1920" height="881"/></clipPath></defs>
<g id="air2" clip-path="url(#ac)"><rect width="1920" height="1080" fill="url(#sg)"/><g id="st" fill="#fff">${stars}</g><ellipse id="g1" rx="760" ry="330" fill="url(#gs)"/><circle id="g2" r="330" fill="url(#gd)"/><ellipse id="g3" rx="620" ry="330" fill="url(#gm)"/>
<circle id="sun" r="100"/><g id="moon"><circle r="118" fill="#f4f1e2"/><g fill="#d9d6c6"><circle cx="-40" cy="-47" r="20"/><circle cx="32" cy="-67" r="12"/><circle cx="48" cy="-23" r="17"/><circle cx="-4" cy="-13" r="9"/><circle cx="-68" cy="-9" r="10"/><circle cx="18" cy="48" r="23"/><circle cx="-36" cy="40" r="11"/></g></g>
<g id="cl" fill="#fff">${[
      [180, 330, 520, 9],
      [260, 352, 300, 6],
      [1480, 250, 420, 8],
      [1560, 270, 230, 5],
      [820, 300, 260, 6],
      [1060, 420, 520, 7],
      [640, 452, 300, 5],
    ]
      .map(([x, y, w, h]) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${h / 2}"/>`)
      .join('')}</g></g>
<g clip-path="url(#wc)"><use href="#air2" transform="translate(0 1196.8) scale(1 -.36)"/></g><image id="la" width="1920" height="1080"/><image id="lb" width="1920" height="1080"/>`;
  let now = { glow: null };
  function paint(k) {
    const $ = (i) => document.getElementById(i),
      set = (e, o) => {
        for (const a in o) e.setAttribute(a, o[a]);
      },
      { day, night, sun, moon } = k,
      gold = 1 - Math.max(day, night);
    document.querySelectorAll('.sk').forEach((e, i) => e.setAttribute('stop-color', day ? mixc(SKY.gold[i], SKY.day[i], day) : mixc(SKY.gold[i], SKY.night[i], night)));
    set($('st'), { opacity: ease(clamp(night * 1.4 - 0.4)) });
    set($('cl'), { opacity: 0.22 + 0.3 * day });
    set($('g1'), { cx: sun.x, cy: Math.min(sun.y + 45, 560), opacity: gold });
    set($('g2'), { cx: sun.x, cy: sun.y, opacity: day });
    set($('g3'), { cx: moon.x, cy: moon.y + 45, opacity: night });
    set($('sun'), { cx: sun.x, cy: sun.y, r: sun.r, fill: mixc('#fff3cf', '#ffe98a', day) });
    set($('moon'), { transform: `translate(${moon.x} ${moon.y}) scale(${moon.r / 118})`, opacity: clamp(night * 1.5) });
    // one picture of the land, or two that change into each other
    const one = day === 1 ? 'day' : night === 1 ? 'night' : 'gold',
      two = one !== 'gold' ? '' : day ? 'day' : night ? 'night' : '',
      src = (e, n) => {
        const u = n && '/img/land-' + n + '.webp';
        if (n && e.getAttribute('href') !== u) e.setAttribute('href', u);
      };
    src($('la'), one);
    src($('lb'), two);
    set($('lb'), { opacity: two ? day || night : 0 });
    const s = night > 0.5,
      o = s ? moon : sun;
    now.glow = o.y < 620 && { x: o.x, r: o.r, c: s ? '213,227,245' : day > 0.5 ? '255,255,255' : '255,226,168', a: s ? night * 0.9 : 1 - 0.45 * day };
  }
  const OUT = IN + 105,
    OUT2 = IN2 + 90,
    PX = 6.5; // px a second at speed 1
  // Who drives: the app in the phone. It says what it sends to the two trains, and until somebody touches it, it gets these jobs for its finger.
  function direct(s, d, job) {
    const { e, f } = s,
      nose = e.x + W,
      lamp = (i, on) => {
        const n = [e, f][i].lamp;
        for (let k = on ? +!n : n === 100 ? 2 : n ? 1 : 0; k--;) job({ train: i, tap: '.lamp' });
      }; // the lamp goes full, dim, off
    if (e.x >= OUT) {
      e.rest += d;
      if (e.rest > 0.5 && e.todo === 2) {
        e.todo = 3;
        lamp(0, 0);
      }
      if (e.rest > 3 && e.todo === 3) {
        e.todo = 4;
        job({ train: 0, speed: 100 });
      }
      if (e.rest > 4.3) {
        e.x = s.L - W - 40;
        e.rest = 0;
        e.todo = 0;
      }
    } else {
      if (nose > IN - 1180 && e.todo === 0) {
        e.todo = 1;
        lamp(0, 1);
      }
      if (nose > IN - 820 && e.todo === 1) {
        e.todo = 2;
        job({ train: 0, speed: 40 });
      }
    }
    if (f.todo === 0 && e.x + W * 0.5 > IN && e.x < OUT) {
      f.todo = 1;
      lamp(1, 1);
      job({ train: 1, speed: 50 });
    }
    if (f.todo === 1 && f.x + W < IN2 - 110) {
      f.todo = 2;
      lamp(1, 0);
    }
    if (f.todo === 2 && f.x < s.L - W - 40) {
      f.todo = 3;
      f.x = OUT2;
      job({ train: 1, tap: '.halt' });
    }
    if (f.todo === 3 && !f.want && !f.v && e.x < IN - W) f.todo = 0;
  }
  function step(s, d, job) {
    s.now += d;
    const { e, f } = s;
    if (s.calm && !s.free) return light(s, d);
    if (!s.free && job) direct(s, d, job);
    for (const [t, dir, o] of [
      [e, 1, OUT],
      [f, -1, OUT2],
    ]) {
      t.v += (t.sent - t.v) * (1 - Math.exp(-d / 0.16));
      if (Math.abs(t.v) < 0.4 && !t.sent) t.v = 0;
      if (s.free) {
        t.x += t.v * PX * dir * d;
        if (t.x > o + 10) t.x = s.L - W - 30;
        if (t.x < s.L - W - 40) t.x = o;
      } else if (!(t === e && t.x >= OUT) && !(t === f && (t.todo === 3 || t.todo === 0))) t.x += t.v * PX * dir * d;
    }
    light(s, d);
  }
  const light = (s, d) => {
    for (const t of [s.e, s.f]) t.light += Math.max(-d / 0.7, Math.min(d / 0.7, t.lit - t.light));
  };
  function draw(s) {
    const $ = (i) => document.getElementById(i),
      { e, f } = s;
    $('exp').setAttribute('transform', `translate(${e.x} ${UP - H + 1})`);
    $('fre').setAttribute('transform', `translate(${f.x} ${LOW - H + 1})`);
    $('l1').setAttribute('opacity', e.light);
    $('l2').setAttribute('opacity', f.light);
    $('air').setAttribute('opacity', Math.max(0, ((Math.abs(e.v) - 55) / 45) * 0.7) * (e.v > 0 && e.x + W < IN + 200));
    document.querySelectorAll('.who').forEach((w, i) => {
      const a = s.hop ? s.now - s.hop - i * 0.09 : 9,
        h = a > 0 && a < 1.4 ? Math.abs(Math.sin((a * Math.PI) / 0.35)) * 2.6 * (1 - a / 1.4) : 0;
      w.setAttribute('transform', `translate(.6 ${0.1 - h}) scale(.153)`);
    });
    water(s);
  }
  // The reflection: the trains turned over, squeezed like the rest of the water and torn into waves, with the lights drawn long by them.
  const WY = 880,
    K = 0.36,
    pic = (body, flip) => {
      const i = new Image();
      i.src =
        'data:image/svg+xml,' +
        encodeURIComponent(
          `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="${TRAINS.view}">${flip ? `<g transform="translate(${2 * vx + vw} 0) scale(-1 1)">${body}</g>` : body}</svg>`,
        );
      return i;
    };
  const shine = (s) => (s.match(/<(rect|path)[^>]*fill="#ffdc85"[^>]*>/g) || []).join('');
  let cv, cx, im;
  function setWater(c) {
    cv = c;
    cv.width = 1920;
    cv.height = 200;
    cx = cv.getContext('2d');
    im = { e: pic(fast + people), ew: pic(shine(fast)), f: pic(freight, 1), fw: pic(shine(freight), 1), pines: Object.assign(new Image(), { src: '/img/pines.webp' }) };
  }
  // the path of light under the sun or the moon, up to the foot of the mountain
  const bits = (() => {
    let q = 5;
    const r = () => (q = (q * 16807) % 2147483647) / 2147483647;
    return [...Array(30)].map(() => [8 + r() * 184, 40 + r() * 200, (r() - 0.5) * 150, 0.2 + r() * 0.5, r() * 6.3]);
  })();
  function glitter(n) {
    const g = now.glow;
    if (!g) return;
    for (const [y, w, o, a, p] of bits) {
      const l = g.x + o - w / 2 + Math.sin(n * 0.9 + p) * 7,
        r = Math.min(l + w, 905);
      if (r - l < 8) continue;
      cx.fillStyle = `rgba(${g.c},${(a * g.a * (0.72 + 0.28 * Math.sin(n * 1.8 + p))).toFixed(3)})`;
      cx.beginPath();
      cx.roundRect(l, y, r - l, 3, 1.5);
      cx.fill();
    }
  }
  const ok = (i) => i.complete && i.naturalWidth;
  function water(s) {
    if (!cx) return;
    const n = s.now,
      { e, f } = s;
    cx.globalCompositeOperation = 'source-over';
    cx.globalAlpha = 1;
    cx.clearRect(0, 0, 1920, 200);
    glitter(n);
    const wave = (r) => Math.sin(r * 0.42 + n * 2.3) * (1.5 + r * 0.022) + Math.sin(r * 0.13 - n * 1.5) * 3.2;
    for (const [t, img, win, rail, end, dir] of [
      [f, im.f, im.fw, LOW, IN2 - 30, -1],
      [e, im.e, im.ew, UP, IN - 40, 1],
    ]) {
      if (!ok(img) || t.x > end) continue;
      const top = rail - H + 1,
        a = Math.round((WY - rail) * K),
        b = Math.min(199, Math.round((WY - top) * K));
      cx.save();
      cx.beginPath();
      cx.rect(0, 0, end, 200);
      cx.clip();
      for (let r = a; r < b; r += 2) {
        cx.globalAlpha = 0.66 + 0.2 * Math.sin(r * 0.8 + n * 1.7);
        const sy = WY - (r + 2) / K - top;
        cx.drawImage(img, 0, Math.max(0, sy), W, 2 / K, t.x + wave(r), r, W, 2);
      }
      cx.globalCompositeOperation = 'lighter';
      if (ok(win))
        for (let r = a + 14; r < Math.min(200, b + 46); r += 2) {
          const k = (r - a - 14) / (b + 32 - a);
          cx.globalAlpha = Math.max(0, 0.34 * (1 - k)) * (0.6 + 0.4 * Math.sin(r * 1.1 - n * 2.6));
          cx.drawImage(win, 0, H * 0.32, W, H * 0.14, t.x + wave(r) * 1.7, r, W, 2);
        }
      if (t.light > 0.004) {
        const q0 = t.light,
          lx = dir > 0 ? t.x + W - 22 : t.x + 22,
          ly = (WY - (top + 106)) * K;
        for (let r = Math.round(ly - 3); r < 200; r += 2) {
          const k = (r - ly) / (200 - ly),
            j = wave(r) * 2.2,
            w = (20 + 34 * Math.max(0, k)) * (0.65 + 0.35 * Math.sin(r * 1.3 + n * 3.1)),
            g = cx.createLinearGradient(lx + j - w, 0, lx + j + w, 0);
          g.addColorStop(0, '#ffdf9000');
          g.addColorStop(0.5, '#fff0c0');
          g.addColorStop(1, '#ffdf9000');
          cx.globalAlpha = Math.max(0, 0.95 * (1 - k * 0.8)) * q0;
          cx.fillStyle = g;
          cx.fillRect(lx + j - w, r, 2 * w, 2);
        }
        for (let r = Math.round(ly - 8); r < Math.min(200, ly + 26); r += 2) {
          const q = (r - ly + 8) / 34,
            j = wave(r) * 1.6,
            len = dir > 0 ? Math.max(1, Math.min(360, end - lx - j)) : 360,
            g = cx.createLinearGradient(lx + j, 0, lx + j + dir * len, 0);
          g.addColorStop(0, '#fff0b8');
          g.addColorStop(1, '#fff0b800');
          cx.globalAlpha = q0 * 0.42 * Math.sin(Math.PI * q) * (0.7 + 0.3 * Math.sin(r * 0.9 + n * 2));
          cx.fillStyle = g;
          cx.fillRect(dir > 0 ? lx + j : lx + j - len, r, len, 2);
        }
      }
      cx.restore();
    }
    if (ok(im.pines)) {
      cx.globalCompositeOperation = 'destination-out';
      cx.globalAlpha = 1;
      cx.drawImage(im.pines, 0, 0);
    }
  }
  // a phone with the app from tools/demo.py. The frame is closed, so the app in it cannot reach anything of the visitor
  const phone = () =>
    `<div class="phone"><i class="key a"></i><i class="key b"></i><div class="scr"><iframe scrolling="no" sandbox="allow-scripts"></iframe></div><i class="cam"></i><i class="glare"></i></div>`;
  const fresh = (L = 0) => ({
    now: 0,
    hop: 0,
    L,
    free: 0,
    ready: 0,
    e: { x: L - W - 40, v: 0, sent: 0, want: 0, light: 0, lit: 0, lamp: 0, todo: 0, rest: 0 },
    f: { x: OUT2, v: 0, sent: 0, want: 0, light: 0, lit: 0, lamp: 0, todo: 0, rest: 0 },
  });
  // joins the scene with the phone
  function link(s, box, onfirst) {
    const fr = box.querySelector('iframe'),
      scr = box.querySelector('.scr'),
      fit = () => {
        const k = scr.clientWidth / 360;
        fr.style.transform = `scale(${k})`;
        fr.style.height = (scr.clientHeight - parseFloat(getComputedStyle(scr).paddingTop)) / k + 'px';
      };
    fit();
    addEventListener('resize', fit);
    addEventListener('message', (m) => {
      if (m.source !== fr.contentWindow || !m.data) return;
      if (m.data.free) s.free = 1;
      const t = m.data.trains;
      if (!t || t.length < 2) return;
      [s.e, s.f].forEach((x, i) => {
        x.sent = +t[i].speed || 0;
        x.want = +t[i].want || 0;
        x.lamp = t[i].light;
        x.lit = t[i].lit / 100;
      });
      if (!s.ready && t[0].on && t[1].on) {
        s.ready = 1;
        onfirst && !s.free && onfirst();
      }
    });
    return (j) => fr.contentWindow.postMessage({ jobs: [j] }, '*');
  }
  // a picture that stands, and the ride that goes on from it
  const still = (s) => {
      s.calm = 1;
      s.e.x = Math.max(s.L - 330, 90);
      s.f.x = 720;
    },
    go = (s, job) => {
      s.calm = 0;
      s.e.todo = 2;
      s.f.todo = 1;
      for (const j of [
        { train: 0, tap: '.lamp' },
        { train: 0, speed: 40 },
        { train: 1, tap: '.lamp' },
        { train: 1, speed: 50 },
      ])
        job(j);
    };
  // drives without a phone: what the finger would do happens at once
  const alone = (s) => (j) => {
    const t = [s.e, s.f][j.train];
    if ('speed' in j) t.sent = t.want = j.speed;
    else if (j.tap === '.halt') t.sent = t.want = 0;
    else t.lit = (t.lamp = { 0: 100, 100: 30, 30: 0 }[t.lamp]) / 100;
  };
  return { alone, when, sky, paint, back, still, go, html, phone, draw, step, fresh, link, setWater, W, IN, OUT, OUT2 };
})();
