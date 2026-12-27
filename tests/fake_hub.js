// Pretends to be Web Bluetooth with several City Hubs, so the app can be tested without trains.
// window.fake: { on, log, pick, stall, motor } lets a test switch hubs on and off, read sent commands and hold a motor.
(() => {
  const REMEMBER = __REMEMBER__;
  const store = (key, value) => value === undefined ? JSON.parse(localStorage.getItem('fake-' + key) || 'null') : localStorage.setItem('fake-' + key, JSON.stringify(value));
  const fake = window.fake = { on: { 1: true, 2: true, 3: true, 4: true, 5: true, 6: true, 7: true }, log: [], pick: null, stall: null, motor: 2, devices: {} };
  const signed = (x) => x > 127 ? x - 256 : x;
  function device(n) {
    if (fake.devices[n]) return fake.devices[n];
    const d = new EventTarget();
    let up = false, power = 0, timer = null;
    const channel = { startNotifications: async () => {
      emit([15, 0, 4, 0, 1, fake.motor, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
      if (n <= 2) emit([15, 0, 4, 1, 1, 8, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
    } };
    const emit = (bytes) => channel.oncharacteristicvaluechanged && channel.oncharacteristicvaluechanged({ target: { value: new DataView(new Uint8Array(bytes).buffer) } });
    const drop = () => { if (!up) return; up = false; power = 0; clearInterval(timer); if (d.ongattserverdisconnected) d.ongattserverdisconnected(); };
    channel.writeValueWithResponse = async (data) => {
      if (!up) throw new Error('disconnected');
      const m = [...data];
      await new Promise((r) => setTimeout(r, 4));
      fake.log.push({ n, time: performance.now(), m: m.slice(2), power: m[2] === 0x81 && m[3] === 0 ? signed(m[7]) : null });
      if (m[2] === 1 && m[3] === 0x0d) emit([11, 0, 1, 0x0d, 6, 1, 2, 3, 4, 5, n]);
      if (m[2] === 1 && m[3] === 6) emit([6, 0, 1, 6, 6, 77]);
      if (m[2] === 0x81 && m[3] === 0) power = Math.abs(signed(m[7]));
      if (m[2] === 2 && m[3] === 1) { fake.on[n] = false; setTimeout(drop, 20); }
      if (m[2] === 0x41) {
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
      connect: async () => { await new Promise((r) => setTimeout(r, 10)); if (!fake.on[n]) throw new Error('out of range'); up = true; return { getPrimaryService: async () => ({ getCharacteristic: async () => channel }) }; },
      disconnect: drop
    };
    d.forget = async () => store('known', (store('known') || []).filter((x) => x !== n));
    if (REMEMBER) d.watchAdvertisements = async ({ signal }) => {
      const t = setInterval(() => { if (fake.on[n] && !up) d.dispatchEvent(new Event('advertisementreceived')); }, 100);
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
