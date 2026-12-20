/* Product-page images: the server asks Amazon for a 500px rendition instead of
   the 320px thumbnail. Amazon only serves the larger file for some IDs, so an
   image that fails drops back to the 320px URL it used before; if that fails
   too the image is hidden rather than left as a broken icon. */
(function () {
  document.addEventListener('error', function (e) {
    var img = e.target;
    if (!img || img.tagName !== 'IMG') return;
    var src = img.getAttribute('src') || '';
    if (src.indexOf('m.media-amazon.com') < 0) return;
    var token = src.match(/_AC_[A-Z0-9,_]+_\./);
    if (!token) return;
    if (img.dataset.imgFallback === '2') return;
    if (img.dataset.imgFallback === '1') {
      img.dataset.imgFallback = '2';
      img.style.visibility = 'hidden';
      return;
    }
    img.dataset.imgFallback = '1';
    img.setAttribute('src', src.replace(token[0], '_AC_UL320_.'));
  }, true);
})();
