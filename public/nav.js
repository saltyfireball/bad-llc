/* The site header on a phone: a Menu button that opens and closes the list (BAD-1402).
   Without this script the links simply wrap under the mark. ASCII only. */
(function () {
  var bar = document.querySelector('.topbar');
  var btn = bar && bar.querySelector('.topbar-menu');
  var nav = document.getElementById('site-nav');
  if (!btn || !nav) return;
  btn.hidden = false;
  bar.classList.add('has-menu');
  function set(open) {
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    bar.classList.toggle('is-open', open);
  }
  btn.addEventListener('click', function () { set(btn.getAttribute('aria-expanded') !== 'true'); });
  nav.addEventListener('click', function (ev) { if (ev.target.closest('a')) set(false); });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && bar.classList.contains('is-open')) { set(false); btn.focus(); }
  });
})();
