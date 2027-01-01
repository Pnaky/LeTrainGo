// Pretends to be Web Bluetooth with several City Hubs, so the app can be tested without trains.
// window.fake: { on, log, pick, stall, motor, twin, names, signal(n, dBm), button(n) } lets a test switch hubs on and off, read sent commands,
// hold a motor, give a hub a second motor instead of lights (twin: [1]), read the names saved in the hubs, change the signal and turn a hub off by its button.
// Number 9 is the remote control 88010, press(port, value) pushes and releases its button.
// duplo: { 3: 0 } makes hub 3 a DUPLO train with the motor on port 0, silent: [3] lets it not tell its address.
// late: true sends the parts of DUPLO and of the remote control only after the address, as the real ones do.
// wheels(n, speed) is what the speedometer of DUPLO says, it follows the motor until then. brick(n, color) = it went over a colored brick.
// bare: [2] = hub 2 has only lights and no motor.
// moves: 'power' or 'order' = the only command that moves a DUPLO train from 2025, without it both do. mute: true = it does not say what its
// motor does. volume = how loud it is. engine = the power its motor has now.
// young: [3] makes hub 3 a DUPLO train from 2025, tile(n, power) is its motor driven by a tile on the track. unpaired: [3] = it says nothing
// until the page reads or writes something that makes the phone pair with it, answering that is up to the test: pair(n).
// hush: [1] = hub 1 leaves commands without an answer and goes on running, until it is connected again. A phone ends that only after 30 seconds.
// delay = how long an answer takes, ms.
// jam: { 1: 2 } = the next two connections to hub 1 get stuck while the phone looks for its service, and the hub still announces itself.
// deaf: [1] = the phone does not hear hub 1.
// cling: { 1: 4100 } = the phone lets the connection of hub 1 go only so many ms after it was last used. Until then it does not hear the hub and every
// attempt to connect gets stuck on the old connection and prolongs it.
(() => {
  const REMEMBER = __REMEMBER__;
  const store = (key, value) => value === undefined ? JSON.parse(localStorage.getItem('fake-' + key) || 'null') : localStorage.setItem('fake-' + key, JSON.stringify(value));
  const fake = window.fake = { on: { 1: true, 2: true, 3: true, 4: true, 5: true, 6: true, 7: true, 8: true, 9: true }, log: [], pick: null, stall: null, motor: 2, twin: [], duplo: {}, bare: [], young: [], unpaired: [], moves: '', mute: false, hush: [], jam: {}, deaf: [], cling: {}, delay: 4, volume: 50, engine: 0, silent: [], late: false, devices: {}, names: store('names') || {}, emit: {}, start: {} };
  fake.signal = (n, dBm) => fake.emit[n]([6, 0, 1, 5, 6, dBm & 255]);
  fake.button = (n) => { fake.emit[n]([4, 0, 2, 0x30]); fake.on[n] = false; setTimeout(() => fake.devices[n].gatt.disconnect(), 50); };
  fake.wheels = (n, speed) => fake.emit[n]([6, 0, 0x45, 0x13, speed & 255, speed >> 8 & 255]);
  fake.tile = (n, power) => { fake.engine = power; fake.emit[n]([7, 0, 0x45, 0x34, 1, 0xa0, 100 + power]); fake.emit[n]([5, 0, 0x45, 0x36, power]); };
  fake.pair = (n) => { fake.unpaired = fake.unpaired.filter((x) => x !== n); fake.start[n](); };
  fake.gone = (t) => { t.talk.since -= 60000; t.device.gatt.disconnect(); }; // out of range after a while, the app connects one that drops out at once by itself
  fake.alert = (n, type, on = 255) => fake.emit[n]([6, 0, 3, type, 4, on]);
  fake.press = (port, value) => { for (const x of [value & 255, 0]) fake.emit[9]([5, 0, 0x45, port, x]); };
  fake.brick = (n, color) => { for (const x of [color, 255]) fake.emit[n]([5, 0, 0x45, 0x12, x]); };
  const signed = (x) => x > 127 ? x - 256 : x;
  function device(n) {
    if (fake.devices[n]) return fake.devices[n];
    const d = new EventTarget();
    let up = false, power = 0, timer = null;
    let late = null, meter = false;
    const parts = () => { for (const [port, type] of [[fake.duplo[n], 41], [1, 42], [0x11, 23], [0x12, 43], [0x13, 44], [0x14, 20]]) emit([15, 0, 4, port, 1, type, 0, 0, 0, 0, 0, 0, 0, 0, 0]); };
    const young = () => { for (const [port, type] of [[0x32, 41], [0x33, 91], [0x34, 90], [0x35, 20], [0x36, 44]]) emit([15, 0, 4, port, 1, type, 0, 0, 0, 0, 0, 0, 0, 0, 0]); };
    const channel = { readValue: async () => { fake.asked = n; throw new Error('not permitted'); }, startNotifications: async () => {
      if (fake.unpaired.includes(n)) return;
      if (fake.young.includes(n)) { if (fake.late) late = young; else young(); return; }
      if (n === 9) {
        const own = () => { for (const [port, type] of [[0, 55], [1, 55], [0x34, 23], [0x3b, 20], [0x3c, 56]]) emit([15, 0, 4, port, 1, type, 0, 0, 0, 0, 0, 0, 0, 0, 0]); };
        if (fake.late) late = own; else own();
        return;
      }
      if (n in fake.duplo) {
        if (fake.late) { late = parts; return; }
        parts();
        return;
      }
      if (fake.bare.includes(n)) { emit([15, 0, 4, 1, 1, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0]); return; }
      emit([15, 0, 4, 0, 1, fake.motor, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
      if (fake.twin.includes(n)) emit([15, 0, 4, 1, 1, fake.motor, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
      else if (n <= 2) emit([15, 0, 4, 1, 1, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
    } };
    const emit = (bytes) => channel.oncharacteristicvaluechanged && channel.oncharacteristicvaluechanged({ target: { value: new DataView(new Uint8Array(bytes).buffer) } });
    fake.emit[n] = emit;
    fake.start[n] = young;
    let stuck = null, free = 0;
    const clings = () => performance.now() < free;
    const drop = () => { if (stuck || up) free = performance.now() + (fake.cling[n] || 0); if (stuck) { stuck(); stuck = null; } if (!up) return; up = false; power = 0; clearInterval(timer); if (d.ongattserverdisconnected) d.ongattserverdisconnected(); d.dispatchEvent(new Event('gattserverdisconnected')); };
    channel.writeValueWithResponse = async (data) => {
      if (!up) throw new Error('disconnected');
      const m = [...data];
      await new Promise((r) => setTimeout(r, fake.delay));
      if (fake.hush.includes(n)) await new Promise((r, reject) => {
        const since = performance.now(), end = () => { clearInterval(watch); reject(new DOMException('gone', 'NetworkError')); };
        const watch = setInterval(() => { if (performance.now() - since > 30000) drop(); if (!up || !fake.hush.includes(n)) end(); }, 20);
      });
      fake.log.push({ n, time: performance.now(), m: m.slice(2), power: m[2] === 0x81 && m[3] === (fake.young.includes(n) ? 0x32 : fake.duplo[n] ?? 0) ? signed(m[7]) : null });
      if (fake.unpaired.includes(n)) return;
      if (fake.young.includes(n)) {
        const order = m[2] === 0x81 && m[3] === 0x34 && m[8] === 1 && m[7] < 4, now = m[2] === 0x81 && m[3] === 0x32 ? signed(m[7]) : order ? [0, 1, -1, 0][m[7]] * m[9] : null;
        if (now !== null && now !== fake.engine && fake.moves !== (order ? 'power' : 'order')) {
          fake.engine = now;
          if (!fake.mute) { emit([7, 0, 0x45, 0x34, 1, 0xa0, 100 + now]); emit([5, 0, 0x45, 0x36, now & 255]); }
        }
        if (m[2] === 1 && m[3] === 0x12) { if (m[4] === 1) fake.volume = m[5]; else emit([6, 0, 1, 0x12, 6, fake.volume]); }
      }
      if (m[2] === 1 && m[3] === 0x0d && !fake.silent.includes(n)) emit([11, 0, 1, 0x0d, 6, 1, 2, 3, 4, 5, n]);
      if (m[2] === 1 && m[3] === 0x0b) emit([6, 0, 1, 0x0b, 6, n === 9 ? 0x42 : 0x41]);
      if (m[2] === 1 && m[3] === 0x0d && late) { setTimeout(late, 30); late = null; }
      if (m[2] === 1 && m[3] === 3) emit([9, 0, 1, 3, 6, 0x10, 0x15, 0x37, 0x17]); // 1.7.37.1510, the example from the documentation
      if (m[2] === 3 && m[4] === 1) emit([6, 0, 3, m[3], 4, 0]);
      if (m[2] === 1 && m[3] === 6) emit([6, 0, 1, 6, 6, 77]);
      if (m[2] === 1 && m[3] === 5 && m[4] === 2) emit([6, 0, 1, 5, 6, -55 & 255]);
      if (m[2] === 1 && m[3] === 1 && m[4] === 1) { fake.names[n] = String.fromCharCode(...m.slice(5)); store('names', fake.names); }
      if (m[2] === 1 && m[3] === 1 && m[4] === 5 && !(n in fake.duplo)) { const name = [...(fake.names[n] || 'HUB NO.4')].map((c) => c.charCodeAt(0)); emit([5 + name.length, 0, 1, 1, 6, ...name]); }
      if (m[2] === 0x81 && m[3] === 0) power = m[7] === 127 ? 0 : Math.abs(signed(m[7])); // 127 = brake
      if (m[2] === 2 && m[3] === 1) { fake.on[n] = false; setTimeout(drop, 20); }
      if (n in fake.duplo && m[2] === 0x41 && m[3] === 0x13) meter = !!m[9];
      if (meter && m[2] === 0x81 && m[3] === fake.duplo[n]) fake.wheels(n, signed(m[7]) * 2);
      if (m[2] === 0x41 && m[3] === 0x3b) {
        clearInterval(timer);
        if (m[9]) timer = setInterval(() => {
          const ma = 32 + power * 1.4 + (power ? Math.random() * 4 : 0) + (fake.stall === n ? 0.06 * power * power : 0);
          const raw = Math.round(ma * 4095 / 2444);
          emit([6, 0, 0x45, 0x3b, raw & 255, raw >> 8]);
        }, 100);
      }
    };
    d.id = 'device-' + n;
    d.gatt = {
      get connected() { return up; },
      connect: async () => { await new Promise((r) => setTimeout(r, 10)); if (!fake.on[n]) throw new Error('out of range'); if (clings() || fake.jam[n] > 0) { fake.jam[n]--; free = Infinity; return { getPrimaryService: () => new Promise((r, reject) => { stuck = () => reject(new DOMException('GATT Server is disconnected.', 'NetworkError')); }) }; } up = true; fake.hush = fake.hush.filter((x) => x !== n); return { getPrimaryService: async () => ({ getCharacteristic: async () => channel }) }; },
      disconnect: drop
    };
    d.forget = async () => store('known', (store('known') || []).filter((x) => x !== n));
    if (REMEMBER) d.watchAdvertisements = async ({ signal }) => {
      const t = setInterval(() => { if (fake.on[n] && !up && !clings() && !fake.deaf.includes(n)) d.dispatchEvent(Object.assign(new Event('advertisementreceived'), { rssi: -61 })); }, 100);
      signal.addEventListener('abort', () => clearInterval(t));
    };
    return fake.devices[n] = d;
  }
  let next = 0;
  const bluetooth = {
    getAvailability: async () => true,
    requestDevice: async () => {
      const n = fake.pick || ++next;
      store('known', [...new Set([...(store('known') || []), n])]);
      return device(n);
    }
  };
  if (REMEMBER) bluetooth.getDevices = async () => (store('known') || []).map(device);
  Object.defineProperty(navigator, 'bluetooth', { value: bluetooth, configurable: true });
})();
