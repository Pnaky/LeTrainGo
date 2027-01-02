// The menu and the languages in the header are two panels of one kind, only one of them is open. Used by the home page and the blog
{
  const el = (id) => document.getElementById(id), head = document.querySelector('header');
  const panels = [[el('more'), el('menu')], [el('lang'), el('langs')]];
  const open = (n) => panels.forEach(([button, panel], i) => { panel.classList.toggle('open', i === n); button.setAttribute('aria-expanded', i === n); });
  panels.forEach(([button, panel], i) => {
    button.addEventListener('click', () => open(panel.classList.contains('open') ? -1 : i));
    panel.addEventListener('click', (e) => {
      const link = e.target.closest('a');
      if (!link) return;
      if (link.hreflang) try { localStorage.setItem('web-lang', link.hreflang); } catch {} // the other pages keep the language too
      open(-1);
      if (link.hreflang) button.focus({ focusVisible: false });
    });
  });
  addEventListener('keydown', (e) => {
    const [button, panel] = panels.find(([, p]) => p.classList.contains('open')) ?? [];
    if (!panel) return;
    if (e.key === 'Escape') { open(-1); button.focus(); }
    else if (panel.id === 'langs' && /^Arrow(Up|Down)$/.test(e.key)) {
      e.preventDefault();
      const all = [...panel.children], at = all.indexOf(document.activeElement);
      all[at < 0 ? all.findIndex((a) => a.hasAttribute('aria-current')) : (at + (e.key === 'ArrowDown' ? 1 : all.length - 1)) % all.length].focus();
    }
  });
  addEventListener('pointerdown', (e) => { if (!e.target.closest('header')) open(-1); });
  addEventListener('blur', () => open(-1)); // a tap into the phone on the page
  addEventListener('pageshow', () => open(-1)); // after going back
  head.addEventListener('focusout', (e) => { if (e.relatedTarget && !head.contains(e.relatedTarget)) open(-1); });
}
