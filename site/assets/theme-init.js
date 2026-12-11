// Sincrono nel <head>: evita il lampo del tema sbagliato. Deve restare minimale.
// Prefisso progetto "omnimcp_studio_" (l'host marcoand75.github.io serve piu' siti).
(function () {
  var root = document.documentElement;
  var saved = null;
  try { saved = localStorage.getItem('omnimcp_studio_theme'); } catch (e) {}
  if (saved !== 'dark' && saved !== 'light') {
    saved = matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  }
  root.dataset.theme = saved;
  root.classList.add('js');
})();
