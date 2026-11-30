// Peeking Seals: start each Seal's sneak-and-peek when its text box scrolls into view (see .seal-peek in styles.css).
(function () {
  var seals = document.querySelectorAll('.seal-peek');
  if (!seals.length) return;
  if (!('IntersectionObserver' in window)) {
    for (var i = 0; i < seals.length; i++) seals[i].classList.add('in');
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    });
  }, { rootMargin: '0px 0px -15% 0px', threshold: 0.6 });
  for (var j = 0; j < seals.length; j++) io.observe(seals[j]);
})();
