// Google Analytics on the home page and in the blog, only with consent and never in the app. The app has its own counting, see docs/development.md
{
// Google tag with Analytics, loaded only after consent. Empty: no question and no measuring
const TAG = 'GTM-MSSJ2XT8';
const ask = document.getElementById('ask');
let choice; try { choice = localStorage.getItem('web-consent'); } catch {}
function measure() {
  if (!TAG || window.gtag) return;
  window.dataLayer = [];
  window.gtag = function () { window.dataLayer.push(arguments); }; // the tag needs the arguments object, not an array
  gtag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
  gtag('set', { allow_google_signals: false, allow_ad_personalization_signals: false });
  gtag('js', new Date());
  document.head.append(Object.assign(document.createElement('script'), { async: true, src: 'https://www.googletagmanager.com/gtm.js?id=' + TAG }));
}
if (choice === 'granted') measure(); else ask.hidden = !TAG || choice === 'denied';
ask.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
  try { localStorage.setItem('web-consent', b.value); } catch {}
  ask.hidden = true;
  if (b.value === 'granted') measure();
  else if (window.gtag) { // consent taken back: remove the cookies and load the page without measuring
    for (const c of document.cookie.split('; ')) if (c.startsWith('_ga')) for (const d of ['', ';domain=.' + location.hostname]) document.cookie = c.split('=')[0] + '=;path=/;max-age=0' + d;
    location.reload();
  }
}));
document.getElementById('cookies').addEventListener('click', () => { ask.hidden = false; ask.querySelector('button').focus(); });
document.querySelectorAll('a.go').forEach((a) => a.addEventListener('click', () => { window.gtag?.('event', 'open_app', { page_language: document.documentElement.lang }); }));
}
