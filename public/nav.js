/* The site header on a phone: a Menu button that opens and closes the list (BAD-1402).
   Without this script the links simply wrap under the mark. ASCII only. */
(function () {
  var bar = document.querySelector('.topbar');
  var btn = bar && bar.querySelector('.topbar-menu');
  var nav = document.getElementById('site-nav');
  if (!bar || !nav) return;

  /* The Bad ___ dropdown: a button that opens its list on a tap, Enter or Space, and closes on
     Escape, on a tap elsewhere, or when focus leaves it. Without this script the list shows open. */
  var dd = nav.querySelector('.topbar-dd');
  var ddBtn = dd && dd.querySelector('.topbar-dd-btn');
  if (ddBtn) {
    bar.classList.add('has-dd');
    var setDd = function (open) {
      ddBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      dd.classList.toggle('is-open', open);
    };
    ddBtn.addEventListener('click', function () { setDd(ddBtn.getAttribute('aria-expanded') !== 'true'); });
    document.addEventListener('click', function (ev) { if (!dd.contains(ev.target)) setDd(false); });
    dd.addEventListener('focusout', function (ev) { if (!dd.contains(ev.relatedTarget)) setDd(false); });
    dd.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && dd.classList.contains('is-open')) { ev.stopPropagation(); setDd(false); ddBtn.focus(); }
    });
  }

  if (!btn) return;
  btn.hidden = false;
  bar.classList.add('has-menu');
  function set(open) {
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    bar.classList.toggle('is-open', open);
  }
  btn.addEventListener('click', function () { set(btn.getAttribute('aria-expanded') !== 'true'); });
  nav.addEventListener('click', function (ev) { if (ev.target.closest('a')) set(false); });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && bar.classList.contains('is-open') && !ev.defaultPrevented) { set(false); btn.focus(); }
  });
})();
