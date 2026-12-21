// Screenshot gallery: opens each picture in a lightbox. Without JS the links open the full image.
(function () {
    var links = Array.prototype.slice.call(document.querySelectorAll('.gallery-link'));
    var box = document.querySelector('.lightbox');
    if (!links.length || !box || typeof box.showModal !== 'function') return;
    var img = box.querySelector('.lb-img'), cap = box.querySelector('.lb-cap'), current = 0, opener = null;
    function show(i) {
        current = (i + links.length) % links.length;
        var a = links[current];
        img.src = a.getAttribute('href');
        img.alt = a.querySelector('img').alt;
        cap.textContent = a.dataset.caption + '  (' + (current + 1) + ' / ' + links.length + ')';
    }
    links.forEach(function (a, i) {
        a.addEventListener('click', function (e) {
            if (e.metaKey || e.ctrlKey || e.shiftKey) return;
            e.preventDefault(); opener = a; show(i); box.showModal();
        });
    });
    box.querySelector('.lb-close').addEventListener('click', function () { box.close(); });
    box.querySelector('.lb-prev').addEventListener('click', function () { show(current - 1); });
    box.querySelector('.lb-next').addEventListener('click', function () { show(current + 1); });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
    box.addEventListener('close', function () { img.removeAttribute('src'); if (opener) opener.focus(); });
    document.addEventListener('keydown', function (e) {
        if (!box.open) return;
        if (e.key === 'ArrowLeft') show(current - 1);
        if (e.key === 'ArrowRight') show(current + 1);
    });
    var x0 = null;
    box.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    box.addEventListener('touchend', function (e) {
        if (x0 === null) return;
        var dx = e.changedTouches[0].clientX - x0; x0 = null;
        if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
    });
})();
