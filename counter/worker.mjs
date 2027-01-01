// Counts how the app is used. Runs on Cloudflare at its own address, the app sends it short messages.
// Only sums per day are stored: no addresses, no identifiers and no separate records of a visit or a play.
// The one exception is the connection log, which a person sends by a tap in the settings. It has a code and is deleted after 90 days.

const APP = 'https://letraingo.app';
const BOT = /bot|crawl|spider|slurp|preview|headless|lighthouse|facebookexternalhit|curl|wget|python/i;
// Everything the app may count, see count() in site/play/index.html
const COUNTS = new Set(['go', 'back', 'light', 'lost', 'install', 'connect', 'connect auto', 'connect cancelled', 'save failed',
  'stop button', 'stop all', 'stop slider', 'stop station', 'stop stuck', 'stop hidden', 'stop off', 'stop tile',
  'end 10', 'end 20', 'end 30', 'end reached', 'end more', 'together started', 'guest joined', 'two locomotives', 'game controller', 'switch thrown']);
const MOST = { count: 1000, minutes: 600, trains: 8, guests: 8, points: 6, counts: 60, size: 4000, log: 300000, logs: 300, days: 90 };

export default {
  async fetch(request, env) {
    const answer = (status) => new Response(null, { status, headers: { 'access-control-allow-origin': APP, 'cache-control': 'no-store' } });
    if (request.method !== 'POST') return answer(405);
    if (request.headers.get('origin') !== APP) return answer(403);
    const log = new URL(request.url).pathname === '/log', size = log ? MOST.log : MOST.size;
    if (Number(request.headers.get('content-length')) > size) return answer(413);
    if (env.LIMIT && !(await env.LIMIT.limit({ key: request.headers.get('cf-connecting-ip') || '' })).success) return answer(429);
    const text = await request.text();
    if (text.length > size) return answer(413);
    if (log) return keep(env, text, answer);
    let rows = null;
    try {
      const data = JSON.parse(text);
      rows = data.opened ? opened(request, data.opened) : summary(data);
    } catch {}
    if (!rows) return answer(400);
    try { if (rows.length) await add(env, rows); } catch (e) { console.error(e.message); return answer(503); } // the app sends a summary again later
    return answer(204);
  },
  // Every night, so that the logs disappear even when nobody sends another one
  async scheduled(event, env) { await env.DB.prepare(OLD).run(); }
};

// The connection log of one phone. It is only kept for the author to read, and only when it looks like one from the app.
const LOG = /^Le Train Go (\d{1,3}\.\d{1,3}\.\d{1,3}), connection log\n/;
const OLD = `DELETE FROM logs WHERE day <= date('now', '-${MOST.days} days')`;
const MANY = `DELETE FROM logs WHERE code NOT IN (SELECT code FROM logs ORDER BY day DESC, rowid DESC LIMIT ${MOST.logs})`; // somebody could fill the database
async function keep(env, text, answer) {
  const version = LOG.exec(text);
  if (!version) return answer(400);
  const letters = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'; // 32, without those that look alike
  const code = [...crypto.getRandomValues(new Uint8Array(5))].map((x) => letters[x % 32]).join('');
  try {
    await env.DB.batch([env.DB.prepare('INSERT INTO logs (code, day, version, text) VALUES (?1, ?2, ?3, ?4)').bind(code, new Date().toISOString().slice(0, 10), version[1], text), env.DB.prepare(OLD), env.DB.prepare(MANY)]);
  } catch (e) { console.error(e.message); return answer(503); }
  return new Response(code, { headers: answer(200).headers });
}

// The app was opened: "first" on this device, or "start" when it was there before
function opened(request, what) {
  if (what !== 'first' && what !== 'start') return null;
  const agent = request.headers.get('user-agent') || '';
  if (!agent || BOT.test(agent)) return [];
  const country = (request.cf && request.cf.country) || '';
  return [[what, '', 1], [what + ' country', /^[A-Z]{2}$/.test(country) ? country : 'unknown', 1], [what + ' device', device(agent), 1]];
}

function device(agent) {
  if (/android/i.test(agent)) return 'android';
  if (/iphone|ipad/i.test(agent)) return 'ios';
  if (/windows/i.test(agent)) return 'windows';
  if (/macintosh/i.test(agent)) return 'mac'; // also an iPad, it pretends to be a Mac
  return 'other';
}

// The summary after a play, sent only by people who agreed. Takes only what it knows. Returns [what, detail, how many], or null when it is not a summary from the app.
function summary(data) {
  const whole = (x, max) => Number.isInteger(x) && x >= 0 ? Math.min(x, max) : 0;
  const list = (x, ok) => (Array.isArray(x) ? x.slice(0, MOST.trains).map(String).filter((v) => ok.test(v)) : []);
  if (!data || !/^\d{1,3}\.\d{1,3}\.\d{1,3}$/.test(data.version) || !/^[a-z]{2}$/.test(data.lang) || !data.counts || typeof data.counts !== 'object') return null;
  const minutes = whole(data.minutes, MOST.minutes);
  const rows = [['play', '', 1], ['play version', data.version, 1], ['play language', data.lang, 1], ['play from', data.icon === true ? 'icon' : 'browser', 1],
    ['play length', minutes < 5 ? '0-4' : minutes < 15 ? '5-14' : minutes < 30 ? '15-29' : minutes < 60 ? '30-59' : '60+', 1], ['minutes', '', minutes],
    ['play trains', String(whole(data.trains, MOST.trains)), 1], ['play moving at once', String(whole(data.moving, MOST.trains)), 1],
    ...list(data.pictures, /^[a-z]{1,20}$/).map((x) => ['picture', x, 1]),
    ...list(data.motors, /^\d{1,3}$/).map((x) => ['motor', x, 1])];
  if (data.kid === true) rows.push(['play in child mode', '', 1]);
  const guests = whole(data.guests, MOST.guests);
  if (guests) rows.push(['play guests', String(guests), 1]);
  const points = whole(data.points, MOST.points); // switches connected at once, since 1.12.2
  if (points) rows.push(['play switches', String(points), 1]);
  const top = whole(data.top, 100);
  if (top) rows.push(['play top speed', top <= 40 ? '1-40' : top <= 60 ? '41-60' : top <= 80 ? '61-80' : '81-100', 1]);
  const seen = new Set();
  for (const [name, n] of Object.entries(data.counts).slice(0, MOST.counts)) {
    const many = whole(n, MOST.count);
    const failed = /^connect failed ([A-Za-z]{1,40})(?: ([a-z]{1,10}) (\d))?$/.exec(name); // step and connected trains since 1.10.2
    const error = /^error ([A-Za-z]{1,40}) (\d{1,5})$/.exec(name), unsent = /^send failed ([A-Za-z]{1,40})$/.exec(name), hung = /^hung (\d)$/.exec(name);
    if (!many) continue;
    if (failed) {
      seen.add('connect failed');
      rows.push(['connect failed', failed[1], many]);
      if (failed[2]) rows.push(['connect failed at', failed.slice(1).join(' '), many]);
    } else if (error) {
      seen.add('app error');
      rows.push(['app error', [data.version, error[1], error[2]].join(' '), many]); // a line means something only with the version
    } else if (unsent) rows.push(['send failed', unsent[1], many]);
    else if (hung) {
      seen.add('hung');
      rows.push(['hung', hung[1], many]);
    } else if (COUNTS.has(name)) rows.push([name, '', many]);
    else continue;
    if (name === 'go' || name === 'lost') seen.add(name);
  }
  for (const name of seen) rows.push(['play with ' + name, '', 1]);
  if (seen.has('connect failed') && !whole(data.trains, MOST.trains) && !data.counts.connect) rows.push(['play never connected', '', 1]);
  return rows.filter(([, , n]) => n > 0);
}

const SQL = 'INSERT INTO counts (day, what, detail, n) VALUES (?1, ?2, ?3, ?4) ON CONFLICT (day, what, detail) DO UPDATE SET n = n + excluded.n';
function add(env, rows) {
  const day = new Date().toISOString().slice(0, 10);
  const statement = env.DB.prepare(SQL);
  return env.DB.batch(rows.map((row) => statement.bind(day, ...row)));
}
