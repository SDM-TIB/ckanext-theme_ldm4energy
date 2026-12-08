/*
 * Decrypts obfuscated mailto links (see obfuscated_mailto_link() in plugin.py).
 * The e-mail address is not part of the page markup; it is only assembled when
 * the link is used: <a href="#" data-mailto-token="..." data-mailto-vector="-4">
 */
(function () {
  'use strict';

  var RANGES = [[0x2B, 0x3A], [0x40, 0x5A], [0x61, 0x7A]];

  function shift(code, offset) {
    for (var i = 0; i < RANGES.length; i++) {
      var start = RANGES[i][0], end = RANGES[i][1], size = end - start + 1;
      if (code >= start && code <= end) {
        return start + (((code - start + offset) % size) + size) % size;
      }
    }
    return code;
  }

  // The token was encrypted with `vector`; decrypting shifts back by the same amount.
  function decrypt(token, vector) {
    var result = '';
    for (var i = 0; i < token.length; i++) {
      result += String.fromCharCode(shift(token.charCodeAt(i), -vector));
    }
    return result;
  }

  document.addEventListener('click', function (event) {
    var link = event.target && event.target.closest ? event.target.closest('a[data-mailto-token]') : null;
    if (!link) { return; }
    event.preventDefault();
    var vector = parseInt(link.getAttribute('data-mailto-vector'), 10);
    if (isNaN(vector)) { return; }
    var target = decrypt(link.getAttribute('data-mailto-token') || '', vector);
    if (target.indexOf('mailto:') === 0) {
      window.location.href = target;
    }
  });
})();
