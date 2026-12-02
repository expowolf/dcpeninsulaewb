// Peninsula Web Services — interactions
(function () {
  // Current year
  var yr = document.getElementById('yr');
  if (yr) yr.textContent = new Date().getFullYear();

  // Sticky nav shadow on scroll
  var nav = document.querySelector('.nav');
  function onScroll() {
    if (!nav) return;
    nav.classList.toggle('is-scrolled', window.scrollY > 8);
  }
  document.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile nav toggle
  var toggle = document.querySelector('.nav-toggle');
  var navInner = document.querySelector('.nav-inner');
  if (toggle && navInner) {
    toggle.addEventListener('click', function () {
      var open = navInner.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    navInner.querySelectorAll('.nav-links a, .nav-cta').forEach(function (a) {
      a.addEventListener('click', function () {
        navInner.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---- Slot-machine price (featured plan only) -------------------------
  // The reels spin through whole cycles and always land back on the plan's
  // real price, so the motion draws the eye without ever showing a number
  // the package doesn't actually cost.
  document.querySelectorAll('.slot-price').forEach(function (box) {
    var value = parseInt(box.getAttribute('data-value'), 10);
    var reelsEl = box.querySelector('.reels');
    if (!reelsEl || isNaN(value)) return;

    var text = value.toLocaleString('en-US');      // "3,500"
    var SETS = 8, strips = [];

    text.split('').forEach(function (ch) {
      var reel = document.createElement('span');
      if (ch === ',') {
        reel.className = 'reel is-sep';
        var c = document.createElement('span');
        c.textContent = ',';
        reel.appendChild(c);
        reelsEl.appendChild(reel);
        return;
      }
      reel.className = 'reel';
      var strip = document.createElement('span');
      strip.className = 'reel-strip';
      for (var s = 0; s < SETS; s++) {
        for (var d = 0; d <= 9; d++) {
          var cell = document.createElement('span');
          cell.textContent = String(d);
          strip.appendChild(cell);
        }
      }
      reel.appendChild(strip);
      reelsEl.appendChild(reel);
      strips.push({ el: strip, digit: Number(ch), cycle: 0 });
    });

    function cellHeight() {
      var c = strips[0] && strips[0].el.firstChild;
      return c ? c.getBoundingClientRect().height : 0;
    }

    function spin(animate) {
      var h = cellHeight();
      if (!h) return;
      strips.forEach(function (st, i) {
        st.cycle += 1;
        if (st.cycle > SETS - 2) {                   // re-seat silently
          st.el.style.transition = 'none';
          st.el.style.transform = 'translateY(-' + (st.digit * h) + 'px)';
          void st.el.offsetHeight;
          st.cycle = 1;
        }
        st.el.style.transition = animate
          ? 'transform ' + (1000 + i * 240) + 'ms cubic-bezier(.16,.9,.24,1)'
          : 'none';
        st.el.style.transform = 'translateY(-' + ((st.cycle * 10 + st.digit) * h) + 'px)';
      });
    }

    var startLoop = function () {
      spin(false);
      if (reduce) return;                            // static price, no motion
      setTimeout(function () { spin(true); }, 700);
      setInterval(function () { spin(true); }, 4200);
    };
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(startLoop);
    else window.addEventListener('load', startLoop);
    window.addEventListener('resize', function () { spin(false); });
  });

  // Scroll reveal
  var els = document.querySelectorAll('.reveal');
  if (reduce || !('IntersectionObserver' in window)) {
    els.forEach(function (el) { el.classList.add('is-in'); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) {
        e.target.classList.add('is-in');
        io.unobserve(e.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  els.forEach(function (el) { io.observe(el); });
})();
