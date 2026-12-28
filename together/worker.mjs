// Playing together: passes messages between the phone that holds the trains and the phones that joined it by a code.
// Runs on Cloudflare at its own address. It does not read the messages and keeps only the key of the game, until the game ends.

const APP = 'https://letraingo.app';
const MOST = { guests: 8, fromHost: 8000, fromGuest: 300, burst: 40 };
const HOUR = 3600000;
// Why a connection was closed, the app knows the same numbers. Lower ones mean a lost connection and the app tries again.
export const CLOSED = { unknown: 4001, full: 4002, taken: 4003, removed: 4004, over: 4005, tooMany: 4006, replaced: 4007 };

export default {
  async fetch(request, env) {
    const answer = (status) => new Response(null, { status, headers: { 'cache-control': 'no-store' } });
    const code = /^\/(\d{6})$/.exec(new URL(request.url).pathname);
    if (!code) return answer(404);
    if (request.headers.get('upgrade') !== 'websocket') return answer(426);
    if (request.headers.get('origin') !== (env.APP || APP)) return answer(403);
    if (env.LIMIT && !(await env.LIMIT.limit({ key: request.headers.get('cf-connecting-ip') || '' })).success) return refuse(CLOSED.tooMany); // nobody may guess the codes
    return env.GAMES.get(env.GAMES.idFromName(code[1])).fetch(request);
  }
};

// A page cannot read why a connection was refused, only why it was closed
function refuse(why) {
  const [client, server] = Object.values(new WebSocketPair());
  server.accept();
  server.close(why);
  return new Response(null, { status: 101, webSocket: client });
}

// One game. Between messages it sleeps, the connections stay open (WebSocket Hibernation).
export class Game {
  constructor(state) {
    this.state = state;
    this.bursts = new Map(); // guest → [second, messages]
    state.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); // answered without waking up
  }

  async fetch(request) {
    const query = new URL(request.url).searchParams, key = query.get('host'), me = query.get('me');
    if (!/^[\w-]{20,64}$/.test(key || me || '')) return new Response(null, { status: 400 });
    const known = await this.state.storage.get('key');
    let tags = ['host'];
    if (key) {
      if (known && known !== key) return refuse(CLOSED.taken);
      await this.state.storage.put('key', key);
      await this.state.storage.setAlarm(Date.now() + 24 * HOUR);
      for (const old of this.open('host')) old.close(CLOSED.replaced);
    } else {
      if (!known) return refuse(CLOSED.unknown);
      const id = await digest(me); // the others never see what the guest proves itself with
      if (((await this.state.storage.get('removed')) || []).includes(id)) return refuse(CLOSED.removed);
      if (!this.guests().includes(id) && this.guests().length >= MOST.guests) return refuse(CLOSED.full);
      for (const old of this.open(id)) old.close(CLOSED.replaced);
      tags = ['guest', id];
    }
    const [client, server] = Object.values(new WebSocketPair());
    this.state.acceptWebSocket(server, tags);
    server.serializeAttachment(Date.now());
    if (key) {
      send(server, { on: this.guests() });
      for (const guest of this.open('guest')) send(guest, { host: true });
    } else {
      send(server, { host: this.open('host').length > 0 });
      this.tellHost({ in: tags[1] });
    }
    return new Response(null, { status: 101, webSocket: client });
  }

  open(tag, except) { return this.state.getWebSockets(tag).filter((s) => s !== except && s.readyState === 1); }
  id(socket) { return this.state.getTags(socket)[1]; }
  guests(except) { return [...new Set(this.open('guest', except).map((s) => this.id(s)))]; }
  tellHost(data) { for (const host of this.open('host')) send(host, data); }

  async webSocketMessage(socket, text) {
    const id = this.id(socket);
    if (typeof text !== 'string' || text.length > (id ? MOST.fromGuest : MOST.fromHost)) { socket.close(1009); return; }
    if (id) {
      const second = Math.floor(Date.now() / 1000), [last, n] = this.bursts.get(id) || [0, 0];
      this.bursts.set(id, [second, last === second ? n + 1 : 1]);
      if (last !== second || n < MOST.burst) this.tellHost({ from: id, text });
      return;
    }
    let order = null;
    try { order = JSON.parse(text); } catch {}
    if (!order || typeof order !== 'object') return;
    if (typeof order.to === 'string') for (const guest of this.open(order.to)) send(guest, order.say);
    else if ('all' in order) for (const guest of this.open('guest')) send(guest, order.all);
    else if (order.who) this.tellHost({ on: this.answering() });
    else if (typeof order.remove === 'string') {
      const removed = (await this.state.storage.get('removed')) || [];
      await this.state.storage.put('removed', [...removed, order.remove].slice(-50));
      for (const guest of this.open(order.remove)) guest.close(CLOSED.removed);
    } else if (order.over) await this.end();
  }

  // A phone without signal does not say goodbye, it only stops asking "ping"
  answering() {
    const heard = (s) => Math.max(Number(this.state.getWebSocketAutoResponseTimestamp(s)) || 0, s.deserializeAttachment() || 0);
    return [...new Set(this.open('guest').filter((s) => Date.now() - heard(s) < 12000).map((s) => this.id(s)))];
  }

  async webSocketClose(socket) {
    const id = this.id(socket);
    try { socket.close(); } catch {}
    if (id) {
      if (!this.guests(socket).includes(id)) this.tellHost({ gone: id });
    } else if (!this.open('host', socket).length && await this.state.storage.get('key')) {
      for (const guest of this.open('guest')) send(guest, { host: false });
      await this.state.storage.setAlarm(Date.now() + 2 * HOUR); // it may come back
    }
  }
  webSocketError(socket) { return this.webSocketClose(socket); }

  async alarm() {
    if (this.open('host').length) await this.state.storage.setAlarm(Date.now() + 24 * HOUR);
    else await this.end();
  }

  async end() {
    await this.state.storage.deleteAlarm();
    await this.state.storage.deleteAll();
    for (const socket of this.open()) socket.close(CLOSED.over);
  }
}

function send(socket, data) { try { socket.send(JSON.stringify(data)); } catch {} }
async function digest(text) {
  const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
  return [...new Uint8Array(hash)].slice(0, 8).map((x) => x.toString(16).padStart(2, '0')).join('');
}
