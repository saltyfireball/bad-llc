/* Our work: click a still to see it large. Without this the stills are plain links to the file. */
(function () {
  var links = document.querySelectorAll('a[data-gallery]');
  if (!links.length || !window.HTMLDialogElement) return;
  var dlg = document.createElement('dialog');
  dlg.className = 'work-lightbox';
  dlg.innerHTML = '<img alt=""><button type="button">Close</button>';
  document.body.appendChild(dlg);
  var img = dlg.querySelector('img');
  dlg.querySelector('button').addEventListener('click', function () { dlg.close(); });
  dlg.addEventListener('click', function (ev) { if (ev.target === dlg) dlg.close(); });
  links.forEach(function (a) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault();
      img.src = a.href;
      img.alt = a.querySelector('img').alt;
      dlg.showModal();
    });
  });
})();
