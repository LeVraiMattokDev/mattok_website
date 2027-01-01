(function () {
  var clock = document.querySelector('[data-clock]');
  if (clock) {
    var label = clock.getAttribute('data-label') || '';
    function tick() {
      var time = new Intl.DateTimeFormat(document.documentElement.lang === 'en' ? 'en-GB' : 'fr-CH', {
        hour: '2-digit',
        minute: '2-digit',
        timeZone: 'Europe/Zurich',
        hourCycle: 'h23',
      }).format(new Date());
      clock.textContent = label.replace('{time}', time);
    }
    tick();
    setInterval(tick, 30000);
  }

  document.querySelectorAll('[data-copy]').forEach(function (button) {
    var original = button.textContent;
    button.addEventListener('click', function () {
      var value = button.getAttribute('data-copy');
      function done() {
        button.textContent = button.getAttribute('data-copied') || 'ok';
        button.classList.add('is-done');
        setTimeout(function () {
          button.textContent = original;
          button.classList.remove('is-done');
        }, 1600);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(value).then(done).catch(function () {
          window.location.href = 'mailto:' + value;
        });
      } else {
        window.location.href = 'mailto:' + value;
      }
    });
  });

  var year = document.querySelector('[data-year]');
  if (year) year.textContent = String(new Date().getFullYear());
})();
