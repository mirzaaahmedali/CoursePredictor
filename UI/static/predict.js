// Loads predicted courses only when the user requests them.
(function () {
  function show(slot, className, text) {
    var p = document.createElement('p');
    p.className = className;
    p.textContent = text;
    slot.replaceChildren(p);
  }

  document.querySelectorAll('section.predicted[data-url]').forEach(function (section) {
    var slot = section.querySelector('.slot');
    var button = slot.querySelector('button.predict');

    function load() {
      show(slot, 'muted', 'Predicting courses…');
      fetch(section.dataset.url, { headers: { Accept: 'text/html' } })
        .then(function (r) { return r.text(); })
        .then(function (html) { slot.innerHTML = html; })   // server-rendered and already HTML-escaped
        .catch(function () { show(slot, 'empty', 'Could not load the predicted courses. Try again.'); });
    }

    button.addEventListener('click', load);
  });
})();
