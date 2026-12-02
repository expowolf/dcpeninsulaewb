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

  // ---- Pricing slot machine -------------------------------------------
  // Cycles through real representative project totals rather than random
  // digits, so it reads as "here's the range" instead of "prices are a
  // lottery". Reels settle left-to-right the way a real machine does.
  (function slotMachine() {
    var reels = document.getElementById('reels');
    var caption = document.getElementById('slotCaption');
    if (!reels) return;

    var VALUES = [
      { n: 2900,  label: 'A one-page site for a single-location business.' },
      { n: 4800,  label: 'Three pages, contact forms, and local SEO.' },
      { n: 7500,  label: 'Five pages with a CMS you can edit yourself.' },
      { n: 12000, label: 'A full site with online booking wired in.' },
      { n: 18000, label: 'Ten-plus pages, e-commerce, copywriting.' },
      { n: 24000, label: 'A large custom build with ongoing support.' }
    ];
    var WIDTH = 5;                      // digits, e.g. 24,000 -> 2 4 0 0 0
    var SEP_AFTER = 1;                  // comma sits after the first digit

    // Build the reels: each is a strip of 0-9 repeated so it can spin
    // downward through whole cycles before settling.
    var SETS = 8, strips = [];
    for (var i = 0; i < WIDTH; i++) {
      var reel = document.createElement('div');
      reel.className = 'reel';
      var strip = document.createElement('div');
      strip.className = 'reel-strip';
      for (var s = 0; s < SETS; s++) {
        for (var d = 0; d <= 9; d++) {
          var cell = document.createElement('span');
          cell.textContent = String(d);
          strip.appendChild(cell);
        }
      }
      reel.appendChild(strip);
      reels.appendChild(reel);
      strips.push({ el: strip, cycle: 0 });

      if (i === SEP_AFTER) {
        var sep = document.createElement('div');
        sep.className = 'reel is-sep';
        var sc = document.createElement('span');
        sc.textContent = ',';
        sep.appendChild(sc);
        reels.appendChild(sep);
      }
    }

    function cellHeight() {
      var c = strips[0].el.firstChild;
      return c ? c.getBoundingClientRect().height : 0;
    }

    function show(value, animate) {
      var digits = String(value).padStart(WIDTH, '0').split('').map(Number);
      var h = cellHeight();
      if (!h) return;
      strips.forEach(function (st, i) {
        // Always advance at least one full cycle so it spins forward.
        st.cycle += 1;
        if (st.cycle > SETS - 2) {              // re-seat without animation
          st.el.style.transition = 'none';
          st.el.style.transform = 'translateY(0px)';
          void st.el.offsetHeight;              // force reflow
          st.cycle = 1;
        }
        var offset = (st.cycle * 10 + digits[i]) * h;
        st.el.style.transition = animate
          ? 'transform ' + (1100 + i * 260) + 'ms cubic-bezier(.16,.9,.24,1)'
          : 'none';
        st.el.style.transform = 'translateY(-' + offset + 'px)';
      });

      // Fade a leading padding zero once the first reel has landed.
      var lead = strips[0].el.parentElement;
      var dim = digits[0] === 0;
      if (animate) {
        setTimeout(function () { lead.classList.toggle('is-dim', dim); }, 1100);
      } else {
        lead.classList.toggle('is-dim', dim);
      }
    }

    var idx = 0;
    function cycle(animate) {
      var v = VALUES[idx % VALUES.length];
      show(v.n, animate);
      if (caption) {
        caption.style.opacity = 0;
        setTimeout(function () {
          caption.textContent = v.label;
          caption.style.opacity = 1;
        }, animate ? 900 : 0);
      }
      idx++;
    }
    if (caption) caption.style.transition = 'opacity 300ms ease';

    if (reduce) {
      // Respect the preference: show the top of the range, no motion.
      show(VALUES[VALUES.length - 1].n, false);
      if (caption) caption.textContent = 'Projects range from $2,900 to $24,000.';
      return;
    }

    // Wait for fonts so cell height is measured correctly.
    var start = function () {
      cycle(false);
      setTimeout(function () { cycle(true); }, 600);
      setInterval(function () { cycle(true); }, 3400);
    };
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(start);
    } else {
      window.addEventListener('load', start);
    }
    window.addEventListener('resize', function () { show(VALUES[(idx - 1 + VALUES.length) % VALUES.length].n, false); });
  })();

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
