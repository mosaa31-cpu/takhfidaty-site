(function () {
  var grid = document.getElementById('deals-grid');
  var buttons = document.querySelectorAll('.filter');
  if (grid && buttons.length) {
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var f = btn.getAttribute('data-filter');
        buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b === btn)); });
        grid.querySelectorAll('.deal').forEach(function (card) {
          var show = f === 'all' || card.getAttribute('data-cat') === f;
          card.style.display = show ? '' : 'none';
        });
      });
    });
  }
})();
