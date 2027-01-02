// The app with two pretended hubs, for the phone on the home page. Nothing is kept, counted or sent from here.
(() => {
  const saved = ([set, name, color], i) => ({ mac: '01:02:03:04:05:0' + (i + 1), name, color, icon: 0, set, light: 0, reversed: false, deviceId: 'device-' + (i + 1), seen: 1 });
  const box = new Map(Object.entries({
    vlaky: JSON.stringify([['expres', 'Express', 3], ['nakladni', 'Car train', 1]].map(saved)),
    'fake-known': '[1,2]', 'vlaky-settings': JSON.stringify({ lang: 'en' }), 'vlaky-guide': '1', 'vlaky-help': 'no', 'vlaky-version': '__VERSION__', 'vlaky-news': '__NEWS__'
  }));
  const keep = { getItem: (k) => box.get(k) ?? null, setItem: (k, v) => void box.set(k, String(v)), removeItem: (k) => void box.delete(k), clear: () => box.clear() };
  for (const name of ['localStorage', 'sessionStorage']) Object.defineProperty(window, name, { value: keep, configurable: true });
  Object.defineProperty(navigator, 'serviceWorker', { value: { register: async () => {}, getRegistration: async () => {}, addEventListener() {} }, configurable: true });
  navigator.sendBeacon = () => true;
  Object.defineProperty(navigator, 'wakeLock', { value: undefined, configurable: true });
  window.fetch = async () => { throw new TypeError('demo'); };
})();
