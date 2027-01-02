// The viaduct above the list of articles. It is the one from the home page, the trains ride by themselves and only while somebody sees them
{
  const V = Viaduct, scene = document.getElementById('scene'), back = document.getElementById('back'), place = scene.parentElement;
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, ride = V.fresh(), drive = V.alone(ride);
  back.innerHTML = V.back(); scene.innerHTML = V.html();
  const hour = parseFloat(new URLSearchParams(location.search).get('h')); // ?h=17.5 shows another hour, for trying out
  let view;
  const light = () => V.paint(V.sky(V.when(new Date(), Number.isNaN(hour) ? undefined : hour), view));
  function fit() {
    const box = place.getBoundingClientRect(), small = matchMedia('(max-width:720px)').matches, k = Math.max(box.width / (small ? 1060 : 1920), box.height / 672);
    const vw = box.width / k, vh = box.height / k, x = (small ? 1480 : 1920) - vw, y = Math.max(200, 886 - vh);
    for (const e of [back, scene]) e.setAttribute('viewBox', `${x} ${y} ${vw} ${vh}`);
    ride.L = x;
    view = { left: x, top: y, right: -999, under: -999 };
    light();
  }
  fit();
  if (calm) V.still(ride); else { ride.e.x = ride.L - V.W - 40; drive({ train: 0, speed: 100 }); }
  let last = 0, near = true;
  function move(now) {
    if (!near) { last = 0; return; }
    V.step(ride, last ? Math.min(.05, (now - last) / 1000) : 0, drive);
    last = now;
    V.draw(ride);
    if (!calm) requestAnimationFrame(move);
  }
  requestAnimationFrame(move);
  new IntersectionObserver(([e]) => { const was = near; near = e.isIntersecting; if (near && !was) requestAnimationFrame(move); }).observe(place);
  setInterval(light, 60000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) light(); });
  addEventListener('resize', fit);
  document.fonts.ready.then(fit);
}
