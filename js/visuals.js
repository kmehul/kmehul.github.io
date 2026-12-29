// Station map hover: the nearest station within reach shows its numbers, read from the
// table under the map so the page holds them once. Loaded by the designs that draw the map
(function () {
  var map = document.querySelector('.map');
  if (!map) return;
  var box = map.querySelector('.map-box'), svg = box.querySelector('svg'), tip = map.querySelector('.map-tip');
  var dots = [].slice.call(svg.querySelectorAll('.st')), rows = map.querySelectorAll('tbody tr'), on = null;

  function clear() {
    if (on) on.classList.remove('on');
    on = null;
    map.classList.remove('is-active');
  }
  function show(dot) {
    if (dot === on) return;
    if (on) on.classList.remove('on');
    on = dot;
    dot.classList.add('on');
    map.classList.add('is-active');
    var cells = rows[dot.getAttribute('data-i')].children;
    tip.textContent = '';
    [['strong', cells[1].textContent === '-' ? 'Under 6 qualifying days' : cells[1].textContent + ' bikes a day'], ['b', cells[0].textContent],
     ['span', cells[1].textContent === '-' ? '' : cells[2].textContent + ' imbalance · ' + cells[3].textContent + ' qualifying days']].forEach(function (p) {
      if (!p[1]) return;
      var el = document.createElement(p[0]);
      if (p[0] === 'b') el.className = 'tip-name';
      el.textContent = p[1];
      tip.appendChild(el);
    });
    var b = box.getBoundingClientRect(), d = dot.getBoundingClientRect();
    var scale = b.width / box.offsetWidth || 1;
    var x = (d.left + d.width / 2 - b.left) / scale, y = (d.top - b.top) / scale;
    tip.style.left = Math.max(8, Math.min(box.offsetWidth - tip.offsetWidth - 8, x - tip.offsetWidth / 2)) + 'px';
    tip.style.top = (y - tip.offsetHeight - 8 > 4 ? y - tip.offsetHeight - 8 : y + d.height / scale + 8) + 'px';
  }
  function near(e) {
    var best = null, dist = 26;
    for (var i = 0; i < dots.length; i++) {
      var r = dots[i].getBoundingClientRect();
      var gap = Math.hypot(e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2) - r.width / 2;
      if (gap < dist) { dist = gap; best = dots[i]; }
    }
    if (best) show(best); else clear();
  }
  box.addEventListener('pointermove', near);
  box.addEventListener('pointerdown', near);
  box.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') clear(); });
  document.addEventListener('pointerdown', function (e) { if (!box.contains(e.target)) clear(); });
})();
