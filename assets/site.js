/* EA UNSW shared behaviour. No dependencies, no tracking, nothing leaves the browser. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var still = /[?&]still\b/.test(location.search);
  var calm = still || (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  if (still) root.classList.add('still');
  /* the load-time rise (CSS) only runs in the first moments; after that nothing rises again on its own */
  setTimeout(function () { root.classList.add('settled'); }, 2500);
  function $(s, el) { return (el || doc).querySelector(s); }
  function $$(s, el) { return Array.prototype.slice.call((el || doc).querySelectorAll(s)); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  /* Canvas sharpness. devicePixelRatio is not trusted on its own: some privacy browsers (LibreWolf's fingerprint protection) report a fixed value
     whatever the zoom, which left the dots blocky when zoomed in. Browser zoom shrinks the window in CSS pixels, so on a mouse/trackpad device a narrow
     window means a high zoom: assume a roughly 1920px-wide screen and use at least that ratio. Phones (coarse pointer) keep the reported ratio.
     The whole canvas is also kept under about 4 million pixels (every frame redraws all of it). */
  function sharpness(w, h) {
    var est = (window.matchMedia && window.matchMedia('(pointer: coarse)').matches) ? 1 : 1920 / Math.max(window.innerWidth, 320);
    if (w < 700 && est === 1) return clamp(window.devicePixelRatio || 1, 1, 2);   /* phones: 2 is sharp enough, and 3 means over twice the pixels to redraw every frame */
    return Math.max(1, Math.min(Math.max(window.devicePixelRatio || 1, est), 6, Math.sqrt(4e6 / Math.max(w * h, 1))));
  }

  /* Mobile menu and header border */
  var toggle = $('.menu-toggle'), links = $('#nav-links'), head = $('.site-head');
  if (toggle && links) {
    toggle.addEventListener('click', function () {
      var open = head.classList.toggle('nav-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.textContent = open ? 'Close' : 'Menu';
    });
    /* a tap on the page behind it, Escape, or coming Back to this page also closes the open menu */
    var shut = function () { if (head.classList.contains('nav-open')) toggle.click(); };
    doc.addEventListener('click', function (e) { if (!head.contains(e.target)) shut(); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && head.classList.contains('nav-open')) { shut(); toggle.focus(); } });
    window.addEventListener('pageshow', function (e) { if (e.persisted) shut(); });
  }
  /* Light / dark switch in the header. The choice is remembered in this browser only. */
  var themeBtn = $('.theme-toggle'), themeMeta = $('meta[name="theme-color"]');
  function showTheme() {
    var dark = doc.documentElement.getAttribute('data-theme') === 'dark';
    if (themeBtn) { themeBtn.setAttribute('aria-pressed', dark ? 'true' : 'false'); }
    if (themeMeta) themeMeta.setAttribute('content', dark ? '#04282f' : '#ffda1f');
  }
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var html = doc.documentElement, next = html.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      function apply() {
        html.setAttribute('data-theme', next);
        try { localStorage.setItem('theme', next); } catch (e) {}
        showTheme();
        window.dispatchEvent(new Event('themechange'));
      }
      /* Fade between themes: a cross-fade of the whole page where the browser can do it,
         otherwise every colour eases across. Instant when motion is reduced. */
      if (calm) { apply(); return; }
      if (doc.startViewTransition) {
        html.classList.add('theme-swap');
        var vt = doc.startViewTransition(apply);
        var done = function () { html.classList.remove('theme-swap'); };
        vt.finished.then(done, done);
      } else {
        html.classList.add('theme-fade');
        apply();
        setTimeout(function () { html.classList.remove('theme-fade'); }, 520);
      }
    });
  }
  showTheme();
  function onScrollHead() {
    if (!head) return;
    head.classList.toggle('scrolled', window.scrollY > 8);
  }
  onScrollHead();
  window.addEventListener('scroll', onScrollHead, { passive: true });

  /* Reveal on scroll. Only elements that start below the fold are hidden, so the
     first screen is always complete and the page works without this script. */
  if (!calm && 'IntersectionObserver' in window) {
    function show(el) {
      if (el.classList.contains('in')) return;
      el.classList.add('in'); io.unobserve(el);
      /* drop both classes afterwards so hover transforms on the element work again */
      setTimeout(function () { el.classList.remove('reveal', 'in'); }, 1400);
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) show(e.target); });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    /* Backup: if the observer misses one (it can, after a big jump), anything hidden that is on screen still appears */
    var sweeping = false;
    function sweep() {
      sweeping = false;
      /* at the very end of the page nothing can scroll any higher, so show whatever is left */
      var atEnd = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 40;
      $$('.reveal:not(.in)').forEach(function (el) { var r = el.getBoundingClientRect(); if (r.height && r.top < window.innerHeight * (atEnd ? 1.05 : 0.95) && r.bottom > 0) show(el); });
    }
    window.addEventListener('scroll', function () { if (!sweeping) { sweeping = true; setTimeout(sweep, 150); } }, { passive: true });
    $$('[data-reveal]').forEach(function (el) {
      if (el.getBoundingClientRect().top > window.innerHeight * 0.92) {
        el.classList.add('reveal', 'later');
        io.observe(el);
      }
    });
  }

  /* Hero: dots that gather into the EA lightbulb */
  (function () {
    var canvas = $('#bulb-canvas');
    if (!canvas || !canvas.getContext) return;
    var hero = canvas.closest('.hero'), art = $('.hero-art', hero), ctx = canvas.getContext('2d');
    /* the standard EA lightbulb (CEA's mark, effectivealtruism.org/logo.svg, 16 x 24 units): two coils, left half of the heart, bulb + right half of the heart */
    var BULB = [
      'M5.11613 20.6938C6.63767 20.6938 7.97567 20.6931 9.09038 20.9384C10.1457 21.1707 11.0141 21.6264 11.6649 22.5142L11.7929 22.6974C12.0445 23.0853 11.9385 23.6069 11.5502 23.8632L11.5475 23.865C11.4085 23.9534 11.247 24.0001 11.0877 24.0001C10.8493 24.0001 10.6133 23.899 10.4492 23.7076L10.3834 23.6204C10.0008 23.0382 9.46314 22.7267 8.62884 22.5604C7.7828 22.3919 6.65507 22.3772 5.11346 22.3772C4.64816 22.3772 4.27153 22.0012 4.2713 21.536C4.2713 21.5205 4.27301 21.505 4.27664 21.4906C4.29993 21.0463 4.66588 20.694 5.11613 20.6938Z',
      'M5.11127 18.0376C6.68063 18.0376 8.17671 18.0371 9.35497 18.2377C10.522 18.4364 11.4552 18.8456 11.7934 19.7317C11.8193 19.7788 11.8392 19.8308 11.8512 19.8739C11.8681 19.9344 11.881 20.0016 11.8912 20.0633C11.9015 20.1256 11.9095 20.1862 11.9144 20.235C11.9173 20.2642 11.918 20.2961 11.9188 20.323C11.9202 20.3343 11.9206 20.3459 11.9206 20.3568L11.9197 20.3559C11.9198 20.3702 11.9203 20.3832 11.9197 20.3924C11.9183 20.4131 11.9158 20.4377 11.9126 20.4635C11.9062 20.5154 11.8965 20.5793 11.8832 20.6449C11.8701 20.7101 11.8534 20.7805 11.8325 20.8441C11.8174 20.8903 11.7928 20.9435 11.7632 20.9917L11.7641 20.9926C11.4785 21.6283 10.834 22.0185 9.91434 22.1914C9.02701 22.3592 7.79951 22.3719 6.17219 22.3719H5.11393C4.64871 22.3718 4.27283 21.9958 4.27266 21.5306C4.27266 21.0653 4.6486 20.6886 5.11393 20.6885H6.94143C8.11379 20.6825 8.99403 20.6532 9.60309 20.5382L9.78184 20.5009C9.94196 20.4631 10.0483 20.4236 10.1189 20.387C10.1503 20.3708 10.1725 20.355 10.1891 20.3417C10.134 20.2667 10.0307 20.1872 9.85031 20.1123C9.61105 20.0129 9.27052 19.9345 8.82673 19.8757C7.94044 19.7582 6.68753 19.7245 5.11393 19.7245C4.66195 19.7244 4.29516 19.3692 4.27444 18.9224C4.27112 18.9087 4.26914 18.8944 4.2691 18.8797C4.2691 18.4143 4.64582 18.0376 5.11127 18.0376Z',
      'M6.10985 6.47412C6.80847 6.47425 7.38312 6.92893 7.78705 7.3705C7.81997 7.40654 7.83679 7.45426 7.83419 7.503C7.83157 7.55153 7.81001 7.59699 7.77371 7.62928C7.77334 7.62962 7.7722 7.63089 7.77105 7.63195C7.76874 7.63406 7.76462 7.6377 7.75948 7.64262C7.74915 7.65252 7.73311 7.66805 7.71324 7.68886C7.67324 7.73078 7.61666 7.79442 7.55228 7.87827C7.42286 8.04691 7.26379 8.29622 7.14765 8.61636C7.12388 8.68189 7.06489 8.72823 6.99558 8.73553C6.9262 8.74276 6.85897 8.70941 6.82217 8.65016C6.73814 8.51486 6.61037 8.38655 6.47268 8.29267C6.33192 8.19676 6.20092 8.15049 6.10985 8.15039C5.74955 8.15039 5.47551 8.28742 5.31482 8.51766C5.11536 8.80361 5.06776 9.25865 5.23033 9.83199L5.31304 10.0845C5.53697 10.6995 6.16708 11.5577 6.99558 12.4029C7.32078 12.7323 7.31641 13.2625 6.98758 13.5874C6.65801 13.9126 6.12698 13.9085 5.80215 13.5794C5.11076 12.8779 4.14873 11.7698 3.74255 10.6661C3.32029 9.51167 3.36813 8.41926 3.9204 7.59727C3.92567 7.5831 3.9327 7.56933 3.94175 7.55636C4.42378 6.86776 5.21855 6.47412 6.10985 6.47412Z',
      'M7.63992 0C11.851 0 15.2764 3.42565 15.2798 7.62991C15.2798 9.53127 14.5873 11.4723 13.4221 12.8232L13.4177 12.8286L13.4159 12.8295L13.4132 12.8357L13.3928 12.8561C13.3928 12.8561 13.3872 12.8622 13.3768 12.8739C13.3668 12.8851 13.3528 12.9013 13.3358 12.9219C13.3017 12.9635 13.255 13.0243 13.1998 13.1033C13.0891 13.2619 12.9443 13.4952 12.8014 13.8041C12.5156 14.4217 12.234 15.3425 12.234 16.5706C12.234 17.1842 11.9787 17.9851 10.9419 18.6221C9.91947 19.2502 8.14429 19.715 5.11255 19.715C4.64728 19.7148 4.27128 19.3382 4.27128 18.8729C4.27147 18.4078 4.6474 18.0319 5.11255 18.0317C7.04398 18.0317 8.42788 17.8267 9.32158 17.5274C9.76864 17.3777 10.0828 17.2076 10.282 17.0366C10.4804 16.8662 10.5504 16.7079 10.5506 16.5742C10.5506 13.6268 11.9047 11.9961 12.1451 11.7285C13.0343 10.7003 13.5936 9.13035 13.5937 7.63702C13.5937 4.35355 10.9235 1.68338 7.63992 1.68338C4.35645 1.68352 1.68378 4.35651 1.68699 7.63969C1.68699 9.06795 2.19866 10.4481 3.13298 11.5293C3.19778 11.6028 3.94474 12.4905 4.402 14.1927L4.47315 14.4088C4.5526 14.6046 4.65536 14.7433 4.77906 14.8392C4.94364 14.9666 5.1692 15.0357 5.48783 15.0357L6.50252 15.0419C6.76107 15.0418 6.88674 14.9295 6.98718 14.8205C7.41595 14.3483 8.19784 13.5329 9.02722 12.1385C9.40917 11.4997 9.79061 10.6659 9.98321 10.0523C10.2164 9.30664 10.1811 8.78962 9.9672 8.49783C9.75753 8.21124 9.40962 8.18396 9.29401 8.18392C9.18433 8.18392 9.01661 8.23259 8.83869 8.33065C8.69063 8.4123 8.55175 8.52086 8.44651 8.63923C8.50342 8.85487 8.53544 9.06873 8.53544 9.26705C8.53534 9.51421 8.43214 9.77989 8.27488 9.9838C8.11857 10.1864 7.88286 10.3591 7.5999 10.3591C7.39599 10.359 7.16661 10.2464 6.99252 10.0656C6.81306 9.87912 6.6778 9.60701 6.67771 9.26705C6.67771 9.00578 6.72967 8.74382 6.81555 8.49694L6.81644 8.49517C6.948 8.13249 7.1268 7.85045 7.27353 7.65926C7.347 7.56354 7.41317 7.48988 7.46117 7.43961C7.48507 7.41458 7.50497 7.39521 7.51898 7.3818C7.5259 7.37519 7.53182 7.37041 7.53587 7.36669C7.53792 7.3648 7.53906 7.36248 7.54032 7.36135L7.5421 7.36046L7.54299 7.35957C8.01019 6.92398 8.63823 6.51032 9.29045 6.51032C10.0946 6.51033 10.8531 6.88013 11.3145 7.50808C11.6942 8.02241 12.0214 8.90296 11.664 10.2755L11.583 10.5565C11.3039 11.445 10.8247 12.4509 10.4136 13.0847C9.3071 14.7921 8.59089 15.6997 8.05344 16.1793C7.78205 16.4215 7.5496 16.5608 7.32956 16.6373C7.10906 16.7139 6.91306 16.7227 6.72929 16.7227H5.48783C4.80517 16.7227 4.21421 16.5388 3.74748 16.1784C3.28096 15.8182 2.95206 15.2917 2.7746 14.6293C2.59472 13.9572 2.36389 13.4546 2.17877 13.1211C2.0862 12.9544 2.00512 12.8298 1.94755 12.7476C1.91881 12.7066 1.89626 12.6759 1.88086 12.656L1.85862 12.6294C0.661913 11.2441 0 9.47097 0 7.63969C0.000137462 3.42555 3.42566 0.000137782 7.63992 0Z'
    ];
    var shapes = BULB.map(function (d) { return new Path2D(d); });
    var probe = doc.createElement('canvas').getContext('2d');
    /* the logo paints the outline (shape 4) last, on top of the coils, so look from the top shape down */
    function inBulb(x, y) { for (var k = shapes.length - 1; k >= 0; k--) { if (probe.isPointInPath(shapes[k], x, y)) return k + 1; } return 0; }
    /* the heart filament: all of shape 3, plus the right half of the heart inside shape 4 */
    function isHeart(k, x, y) { return k === 3 || (k === 4 && x > 6.3 && y > 6.3 && y < 16.8 && x < (y > 11 ? 12.05 - (y - 11) * 0.55 : 12.1)); }
    /* how yellow a dot is, 0 to 1. The blue line runs along the bottom of the bulb and becomes the heart at x = 6.3. The colour changes gradually
       (in 10 steps) along FADE, the middle of that line, from the bulb's bottom left bend to just after it turns up into the heart. It goes by how far along the
       line a dot is, so the bands of colour cut straight across the line as it bends (20 Dec) */
    var FADE = [[4.08, 15.38], [4.37, 15.58], [4.93, 15.82], [5.5, 15.88], [6.09, 15.88], [6.69, 15.88], [7.34, 15.65], [7.9, 15.1], [8.22, 14.72]];
    function warmth(k, x, y) {
      if (k !== 4 || y < 11.5 || y > 16.8 || x < 3.7 || x > 10.5) return isHeart(k, x, y) ? 1 : 0;
      var best = 1e9, far = 0, len = 0;
      for (var i = 0; i < FADE.length - 1; i++) {
        var a = FADE[i], vx = FADE[i + 1][0] - a[0], vy = FADE[i + 1][1] - a[1], l = Math.sqrt(vx * vx + vy * vy);
        var t = clamp(((x - a[0]) * vx + (y - a[1]) * vy) / (l * l), 0, 1), ex = x - a[0] - vx * t, ey = y - a[1] - vy * t, d = ex * ex + ey * ey;
        if (d < best) { best = d; far = len + l * t; }
        len += l;
      }
      return Math.round(far / len * 10) / 10;
    }
    function blend(a, b, t) {
      return '#' + [1, 3, 5].map(function (i) { var u = parseInt(a.substr(i, 2), 16), v = parseInt(b.substr(i, 2), 16); return ('0' + Math.round(u + (v - u) * t).toString(16)).slice(-2); }).join('');
    }
    /* 8 Dec: the bulb's lines drawn 80% as thick: keep only points at least a tenth of the line width (1.68) inside the shape, i.e. the middle 80% of each line */
    var CORE = 0.168, RING = [[1, 0], [-1, 0], [0, 1], [0, -1], [.7071, .7071], [-.7071, .7071], [.7071, -.7071], [-.7071, -.7071]];
    function core(x, y) { for (var i = 0; i < RING.length; i++) { if (!inBulb(x + RING[i][0] * CORE, y + RING[i][1] * CORE)) return false; } return true; }
    /* The real logo's shading, from CEA's lightbulb SVG (same 16 x 24 units as BULB): each shaded part runs from
       #33CCDA at (x0, y0) to a darker stop at (x1, y1), padded past both ends like SVG. The site's dots keep their own
       colours (teal bulb, yellow heart), so each dot is darkened by the brightness ratio of the logo's colour there:
       #008FA3 / #33CCDA = 0.748 for the coils, #1B5266 / #33CCDA = 0.468 for the left half of the heart.
       [shape, x0, y0, x1, y1, darkest]; the bulb outline (shape 4) is flat in the logo. */
    var SHADE = [[1, 8.76166, 25.0197, 8.76166, 23.4191, 0.252], [2, 8.00189, 21.4117, 8.00189, 18.7037, 0.252], [3, 5.64778, 8.59558, 10.0613, 9.24659, 0.532]];
    function shadeAt(k, x, y) {
      for (var i = 0; i < SHADE.length; i++) {
        var g = SHADE[i]; if (g[0] !== k) continue;
        var vx = g[3] - g[1], vy = g[4] - g[2];
        return g[5] * clamp(((x - g[1]) * vx + (y - g[2]) * vy) / (vx * vx + vy * vy), 0, 1);
      }
      return 0;
    }
    function shadeCol(hex, d) {
      var n = parseInt(hex.slice(1), 16), f = 1 - d;
      return 'rgb(' + Math.round((n >> 16) * f) + ',' + Math.round((n >> 8 & 255) * f) + ',' + Math.round((n & 255) * f) + ')';
    }
    var AREA = 144.44;   /* the filled bulb's area in logo units; counted once on a 0.1 grid (counting it on every visit held phones up) */
    /* dots spread evenly through the filled bulb (jittered grid), n of them */
    function samples(n) {
      var g = Math.sqrt(AREA / n), out = [];
      for (var y = g / 2; y < 24; y += g) for (var x = g / 2; x < 15.3; x += g) {
        var jx = x + (Math.random() - 0.5) * g * 0.6, jy = y + (Math.random() - 0.5) * g * 0.6, k = inBulb(jx, jy);
        if (k && core(jx, jy)) out.push({ x: jx, y: jy, heart: isHeart(k, jx, jy), warm: warmth(k, jx, jy), shade: shadeAt(k, jx, jy) });
      }
      return out;
    }

    var W = 0, H = 0, dpr = 1, parts = [], glow = { x: 0, y: 0, r: 0, a: 0 }, lamp = null;
    var mouse = { x: -9999, y: -9999 }, running = false, visible = true, t0 = 0, raf = 0;
    /* 10 Dec: the dots are made ONCE (in logo units, with their own random sizes and timings). A resize or zoom only
       re-places them: before, every resize re-rolled all ~900 dots and left the old canvas stretched, so the bulb glitched. */
    var made = null, geo = null, gone = false;
    var now2 = $('.now', hero), bulbN = 0, wrote = 0;   /* "the most good." is written as the bulb fills up, so both finish together (17 Dec) */
    /* light mode is a "warm lamp" (17 Dec): light can't glow on white, so it gets a strong golden glow and more, darker dots.
       Both themes share the same dots, so switching only changes their colour and the glow. */
    function isLit() { return doc.documentElement.getAttribute('data-theme') !== 'dark'; }
    function make() {
      made = samples(W < 700 ? 1000 : 1900).map(function (pt) {
        return { pt: pt, r: ((pt.heart ? 1.5 : 1.3) + Math.random() * 1.3) * 1.15, seed: Math.random() * 6.28, delay: 250 + Math.random() * 1500 + (pt.y / 24) * 500 };
      });
      var n = W < 700 ? 26 : 80, free = [];
      for (var j = 0; j < n; j++) free.push({ fx: Math.random(), fy: Math.random(), r: 0.8 + Math.random() * 1.6, a: 0.18 + Math.random() * 0.4, seed: Math.random() * 6.28 });
      made.free = free;
      made.phone = W < 700;
    }

    /* The pen line under the hero, as the dots' floor (17 Dec). The drawn curve itself is read once (in its own units), then laid out
       in hero pixels, so dots bounce off the line exactly where it is, at the angle it has there. */
    var edge = $('.pen-edge', hero), curve = null, floor = null, floorTop = 0, HALF = 2.5;   /* half the line's 5px width */
    function layFloor(hr) {
      var ln = edge && $('.ln', edge);
      if (!ln) return;
      if (!curve) {
        /* the line is a chain of even Q curves (M x y Q cx cy x y ...), so its points are worked out directly: asking the browser to measure it took a phone over 0.1 s */
        var v = ln.getAttribute('d').match(/-?[\d.]+/g).map(Number);
        curve = [[v[0], v[1]]];
        for (var s = 2; s + 3 < v.length; s += 4) for (var k = 1; k <= 15; k++) {
          var t = k / 15, o = 1 - t;
          curve.push([o * o * v[s - 2] + 2 * o * t * v[s] + t * t * v[s + 2], o * o * v[s - 1] + 2 * o * t * v[s + 1] + t * t * v[s + 3]]);
        }
      }
      var er = edge.getBoundingClientRect(), vb = edge.viewBox.baseVal;
      floorTop = 1e9;
      floor = curve.map(function (c) {
        var y = er.top - hr.top + c[1] * er.height / vb.height;
        floorTop = Math.min(floorTop, y);
        return [er.left - hr.left + c[0] * er.width / vb.width, y];
      });
    }
    /* distance from (x, y) up to the middle of the line (negative = below it), and the line's upward direction there */
    var at = { d: 0, nx: 0, ny: -1 };
    function above(x, y) {
      var n = floor.length - 1, per = (floor[n][0] - floor[0][0]) / n, mid = Math.round((x - floor[0][0]) / per), span = Math.ceil(14 / per) + 1, best = 1e18;
      mid = clamp(mid, 0, n - 1);
      for (var i = Math.max(0, mid - span), to = Math.min(n - 1, mid + span); i <= to; i++) {
        var a = floor[i], vx = floor[i + 1][0] - a[0], vy = floor[i + 1][1] - a[1], l2 = vx * vx + vy * vy;
        if (!l2) continue;
        var t = clamp(((x - a[0]) * vx + (y - a[1]) * vy) / l2, 0, 1), ex = x - a[0] - vx * t, ey = y - a[1] - vy * t, d2 = ex * ex + ey * ey;
        if (d2 < best) { best = d2; var l = Math.sqrt(l2); at.nx = vy / l; at.ny = -vx / l; at.d = ex * at.nx + ey * at.ny; }
      }
      return at.d;
    }
    function lift(p, need) { for (var i = 0; i < 4 && above(p.x, p.y) < need; i++) { p.x += at.nx * (need - at.d); p.y += at.ny * (need - at.d); } }
    /* the dot has just moved from (x0, y0): if its edge went into the line, find where it touched, bounce it there, and let it finish its move */
    function bounce(p, x0, y0, h) {
      var need = p.r + HALF;
      if (above(p.x, p.y) >= need) return;
      if (above(x0, y0) < need) { above(p.x, p.y); }   /* it was already touching (page just opened or resized) */
      else {
        var lo = 0, hi = 1, x1 = p.x, y1 = p.y;
        for (var i = 0; i < 14; i++) { var m = (lo + hi) / 2; if (above(x0 + (x1 - x0) * m, y0 + (y1 - y0) * m) < need) hi = m; else lo = m; }
        p.x = x0 + (x1 - x0) * lo; p.y = y0 + (y1 - y0) * lo; above(p.x, p.y);
      }
      var into = p.vx * at.nx + p.vy * at.ny;
      if (into < 0) { p.vx -= 1.7 * into * at.nx; p.vy -= 1.7 * into * at.ny; if (hi) { p.x += p.vx * (1 - lo) * h; p.y += p.vy * (1 - lo) * h; } }
      lift(p, need);
    }

    var builtFor = '';
    function build() {
      var hr = hero.getBoundingClientRect(), ar = art.getBoundingClientRect();
      var oldW = W, oldH = H, oldGeo = geo;
      if (!hr.width || !hr.height) return;
      /* nothing moved (the page's font arrived, or a phone's address bar slid away while scrolling): keep everything as it is */
      var key = [hr.width, hr.height, ar.left - hr.left, ar.top - hr.top, ar.width, ar.height, sharpness(hr.width, hr.height)].map(function (v) { return Math.round(v * 10); }).join();
      if (key === builtFor) return;
      builtFor = key;
      W = hr.width; H = hr.height;
      /* 10 Dec: was capped at 2 (and trusted devicePixelRatio), so zooming in made the dots blocky; see sharpness() */
      dpr = sharpness(W, H);
      layFloor(hr);
      var cw = Math.round(W * dpr), ch = Math.round(H * dpr);
      if (gl) { glc.width = cw; glc.height = ch; }
      else { loose.width = cw; loose.height = ch; lx.setTransform(dpr, 0, 0, dpr, 0, 0); look(0, 0, W, H); }
      var bw = ar.width, bh = ar.height, bx = ar.left - hr.left, by = ar.top - hr.top;
      /* 8 Dec: bulb 1.25x bigger (may spill past the art box into the hero, which the canvas covers) */
      var scale = Math.min(bw / 17, bh / 26.5) * 0.9 * (W < 700 ? 1.15 : 1.32);   /* phones: no room for more */
      var ox = bx + (bw - 15.28 * scale) / 2, oy = by + (bh - 24 * scale) / 2 - (W < 700 ? 6 : 13);   /* 10 Dec: halfway between the old 26px-high spot and dead centre */
      geo = { ox: ox, oy: oy, scale: scale };
      /* phone <-> desktop changes the number of dots, so only then are they made again */
      if (!made || made.phone !== (W < 700)) { made = null; make(); bulbN = 0; parts = []; oldGeo = null; }
      var old = parts;
      parts = [];
      made.forEach(function (m) {
        parts.push({
          tx: ox + m.pt.x * scale, ty: oy + m.pt.y * scale,
          heart: m.pt.heart, col: shadeCol(blend('#1fa3bd', '#ffda1f', m.pt.warm), m.pt.shade), colL: blend('#075a6a', '#c76a00', m.pt.warm), r: m.r, seed: m.seed, delay: m.delay
        });
      });
      made.free.forEach(function (f) { parts.push({ free: true, fx: f.fx, fy: f.fy, r: f.r, a: f.a, seed: f.seed }); });
      parts.forEach(function (p, i) {
        var o = old[i];
        if (o && !still) {
          /* keep every dot where it is relative to the bulb (or to the hero, for the loose ones), so the picture just rescales */
          if (p.free) { p.x = o.x * W / oldW; p.y = o.y * H / oldH; }
          else if (oldGeo) { p.x = ox + (o.x - oldGeo.ox) / oldGeo.scale * scale; p.y = oy + (o.y - oldGeo.oy) / oldGeo.scale * scale; }
          else { p.x = o.x; p.y = o.y; }
          p.vx = o.vx * W / oldW; p.vy = o.vy * H / oldH;
          if (o.scat) p.scat = o.scat;
        }
        else if (p.free) { p.x = p.fx * W; p.y = p.fy * (floor ? floorTop - 6 : H); p.vx = (Math.random() - 0.5) * 0.4; p.vy = (Math.random() - 0.5) * 0.4; }
        else { p.x = Math.random() * W; p.y = Math.random() * (floor ? floorTop - 6 : H); p.vx = (Math.random() - 0.5) * 0.4; p.vy = (Math.random() - 0.5) * 0.4; }
        if (calm && !p.free) { p.x = p.tx; p.y = p.ty; }
      });
      /* background glow in the shape of the heart (the yellow dots): the heart drawn once, blurred, behind the dots.
         Drawn off to the left with its shadow shifted back into place, so only the soft shadow shows (works in every browser). */
      /* the glow is soft, so it is drawn at no more than 1x (it is stretched up when drawn): at high zoom a full-size glow image made every frame very slow */
      var gd = Math.min(dpr, 1);
      glow.spr = doc.createElement('canvas'); glow.lit = null; glow.spr.width = Math.round(W * gd); glow.spr.height = Math.round(H * gd);
      var gc = glow.spr.getContext('2d'), L = glow.spr.width + 200;
      gc.setTransform(gd * scale, 0, 0, gd * scale, ox * gd - L, oy * gd);
      var heart = new Path2D('M7.6 7.9 C6.4 6.1 3.5 6.5 3.55 9.3 C3.6 11.5 5.4 13.6 6.7 14.9 C8.4 13.8 11.7 11.3 11.75 9.2 C11.8 6.4 8.9 6.1 7.6 7.9 Z');
      gc.fillStyle = gc.strokeStyle = '#000'; gc.shadowOffsetX = L; gc.lineJoin = 'round';
      /* a wide soft halo over the whole heart, then light along the heart's own line so it radiates from the dots */
      /* canvas shadows only reach so far, so the far spill is a big soft radial light centred on the heart */
      var spill = glow.spr.getContext('2d');
      spill.save();
      spill.setTransform(gd * scale, 0, 0, gd * scale, ox * gd, oy * gd);
      spill.shadowColor = 'transparent';
      var far = spill.createRadialGradient(7.65, 10.2, 0, 7.65, 10.2, 22);
      far.addColorStop(0, 'rgba(255,218,31,.75)'); far.addColorStop(.25, 'rgba(255,218,31,.46)');
      far.addColorStop(.55, 'rgba(255,218,31,.17)'); far.addColorStop(.8, 'rgba(255,218,31,.05)'); far.addColorStop(1, 'rgba(255,218,31,0)');
      spill.fillStyle = far; spill.fillRect(-15, -13, 46, 47);
      spill.restore();
      gc.shadowBlur = 8 * scale * gd; gc.shadowColor = 'rgba(255,218,31,.5)'; gc.fill(heart);
      [[1.7, 4.5, 'rgba(255,218,31,.9)'], [1.3, 1.8, 'rgba(255,218,31,.7)']].forEach(function (pass) {
        gc.lineWidth = pass[0]; gc.shadowBlur = pass[1] * scale * gd; gc.shadowColor = pass[2]; gc.stroke(heart);
      });
      /* light mode's glow: pale in the middle, golden, then gone */
      lamp = gc.createRadialGradient(ox + 7.64 * scale, oy + 10 * scale, 0, ox + 7.64 * scale, oy + 10 * scale, 13.5 * scale);
      lamp.addColorStop(0, 'rgba(255,236,120,1)'); lamp.addColorStop(.22, 'rgba(255,214,30,.95)'); lamp.addColorStop(.5, 'rgba(255,196,0,.5)');
      lamp.addColorStop(.78, 'rgba(255,186,0,.13)'); lamp.addColorStop(1, 'rgba(255,186,0,0)');
      paintGlow();
      if (calm) { glow.a = 1; draw(); }
    }

    /* the glow sits on its own canvas behind the dots and is painted once per theme; each frame only changes how strongly it shows,
       which costs a phone almost nothing (it used to be repainted with the dots, every frame) */
    var glowEl = doc.createElement('canvas'); glowEl.setAttribute('aria-hidden', 'true'); glowEl.style.opacity = 0; hero.insertBefore(glowEl, canvas);
    /* The loose dots have their own canvas, and the bulb's canvas shrinks around its dots as they gather (and grows back when a click flings them).
       The browser handles a canvas as one whole picture every frame, so a hero-sized one cost phones far more than the dots in it (20 Dec). */
    var loose = doc.createElement('canvas'), lx = loose.getContext('2d'), view = { x: 0, y: 0, w: 0, h: 0 }, speed = 1, stir = 1, drew = 0, drewLoose = 0;   /* speed, stir: the fastest bulb dot and loose dot, squared; drew: when each was last drawn */
    loose.setAttribute('aria-hidden', 'true'); hero.insertBefore(loose, canvas);
    function look(x, y, w, h) {
      view = { x: x, y: y, w: w, h: h };
      canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
      var st = canvas.style; st.left = x + 'px'; st.top = y + 'px'; st.width = canvas.width / dpr + 'px'; st.height = canvas.height / dpr + 'px';
      ctx.setTransform(dpr, 0, 0, dpr, -x * dpr, -y * dpr);
    }
    /* Where the browser offers it, the graphics chip draws the dots (WebGL): they all go over in one piece, so the processor hardly works, however many
       there are. It draws the same circles with the same soft 1px edge. No graphics chip, or WebGL switched off (LibreWolf): gl stays null and the two
       canvases above do it. */
    var gl = null, glc = null, glN = 0, glPos = null, glBuf = null, glLook = null, glSize = null, glFor = null;
    (function () {
      if (calm) return;
      glc = doc.createElement('canvas'); glc.setAttribute('aria-hidden', 'true');
      var g = null;
      try { g = glc.getContext('webgl', { alpha: true, antialias: false, depth: false, stencil: false, failIfMajorPerformanceCaveat: true }); } catch (e) {}
      if (!g) return;
      function sh(type, src) { var x = g.createShader(type); g.shaderSource(x, src); g.compileShader(x); return x; }
      var pr = g.createProgram();
      g.attachShader(pr, sh(g.VERTEX_SHADER, 'attribute vec2 p;attribute float r;attribute vec4 c;uniform vec3 s;varying vec4 v;varying float q;void main(){q=r*s.z;v=c;gl_Position=vec4(p.x/s.x*2.-1.,1.-p.y/s.y*2.,0.,1.);gl_PointSize=ceil(q*2.+2.);}'));
      g.attachShader(pr, sh(g.FRAGMENT_SHADER, 'precision mediump float;varying vec4 v;varying float q;void main(){float d=length(gl_PointCoord-.5)*ceil(q*2.+2.);float a=clamp(q-d+.5,0.,1.)*v.a;gl_FragColor=vec4(v.rgb*a,a);}'));
      g.bindAttribLocation(pr, 0, 'p'); g.bindAttribLocation(pr, 1, 'r'); g.bindAttribLocation(pr, 2, 'c');
      g.linkProgram(pr);
      if (!g.getProgramParameter(pr, g.LINK_STATUS)) return;
      g.useProgram(pr); glSize = g.getUniformLocation(pr, 's');
      g.enable(g.BLEND); g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
      [0, 1, 2].forEach(function (i) { g.enableVertexAttribArray(i); });
      glBuf = g.createBuffer(); glLook = g.createBuffer();
      hero.insertBefore(glc, canvas); canvas.style.visibility = loose.style.visibility = 'hidden';
      gl = g;
      /* the chip can take it back (a phone short of memory does): carry on with the ordinary canvases */
      glc.addEventListener('webglcontextlost', function () { gl = null; glc.remove(); canvas.style.visibility = loose.style.visibility = ''; builtFor = ''; build(); draw(); });
    })();
    function rgb(c) { var m = c.charAt(0) === '#' ? c.slice(1).match(/../g).map(function (h) { return parseInt(h, 16); }) : c.match(/[\d.]+/g).map(Number); return m; }
    function drawGl(lit) {
      var i, p, c;
      if (glFor !== parts || glN !== parts.length || glLook.lit !== lit) {
        /* sizes and colours only change with the theme or a new layout */
        glFor = parts; glN = parts.length; glLook.lit = lit; glPos = new Float32Array(glN * 2);
        var look = new Float32Array(glN * 5);
        for (i = 0; i < glN; i++) {
          p = parts[i]; c = rgb(p.free ? (lit ? '#a8a598' : '#a9dfe6') : lit ? p.colL : p.col);
          look.set([p.r, c[0] / 255, c[1] / 255, c[2] / 255, p.free ? p.a : .95], i * 5);
        }
        gl.bindBuffer(gl.ARRAY_BUFFER, glLook); gl.bufferData(gl.ARRAY_BUFFER, look, gl.STATIC_DRAW);
        gl.vertexAttribPointer(1, 1, gl.FLOAT, false, 20, 0); gl.vertexAttribPointer(2, 4, gl.FLOAT, false, 20, 4);
      }
      for (i = 0; i < glN; i++) { p = parts[i]; glPos[i * 2] = p.x; glPos[i * 2 + 1] = p.y; }
      gl.bindBuffer(gl.ARRAY_BUFFER, glBuf); gl.bufferData(gl.ARRAY_BUFFER, glPos, gl.DYNAMIC_DRAW); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
      gl.viewport(0, 0, glc.width, glc.height); gl.uniform3f(glSize, W, H, dpr);
      gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.drawArrays(gl.POINTS, 0, glN);
    }
    function frameDots() {
      var l = 1e9, t = 1e9, r = -1e9, b = -1e9;
      for (var i = 0; i < parts.length; i++) {
        var p = parts[i];
        if (p.free) continue;
        if (p.x < l) l = p.x; if (p.x > r) r = p.x; if (p.y < t) t = p.y; if (p.y > b) b = p.y;
      }
      l = Math.max(0, l - 4); t = Math.max(0, t - 4); r = Math.min(W, r + 4); b = Math.min(H, b + 4);
      if (l < view.x || t < view.y || r > view.x + view.w || b > view.y + view.h) look(0, 0, W, H);
      l = Math.floor(Math.max(0, l - 24)); t = Math.floor(Math.max(0, t - 24)); r = Math.ceil(Math.min(W, r + 24)); b = Math.ceil(Math.min(H, b + 24));
      if (r > l && b > t && (r - l) * (b - t) < .7 * view.w * view.h) look(l, t, r - l, b - t);
    }
    function paintGlow() {
      var g = glowEl.getContext('2d'), gd = glow.spr.width / W;
      glow.lit = isLit();
      glowEl.width = glow.spr.width; glowEl.height = glow.spr.height;
      if (!glow.lit) { g.drawImage(glow.spr, 0, 0); return; }
      g.setTransform(gd, 0, 0, gd, 0, 0); g.fillStyle = lamp; g.fillRect(0, 0, W, H);
    }
    /* draws the dots where they are. now: the frame's time; without it (resize, theme switch) everything is drawn at once.
       At rest a bulb dot moves less than 3 px a second and a loose one about 10, so drawing them about 20 and 60 times a second (loose dots on phones: 20) looks
       exactly the same as every frame and leaves the device nearly idle. Any push, click or flight home is faster than that, and it is back to every frame. */
    function draw(now) {
      var lit = isLit(), i, p, c, was = '';
      if (!glow.spr) return;
      var fresh = glow.lit !== lit || !now || !running;
      if (glow.lit !== lit) paintGlow();
      var ga = (glow.a > 0.01 ? glow.a * (lit ? 1 : 0.54) : 0).toFixed(2);
      if (ga !== glow.shown) { glow.shown = ga; glowEl.style.opacity = ga; }
      var bulb = fresh || speed >= .0025 || now - drew > 45, dust = fresh || stir > .16 || now - drewLoose > (W < 700 ? 45 : 13);
      if (gl) {
        if (bulb || dust) { drew = drewLoose = now || 0; drawGl(lit); }
        return;
      }
      if (bulb) frameDots();
      /* while the bulb's canvas still covers the whole hero, the loose dots go on it too: a second canvas that size would cost as much again */
      var one = view.w === W && view.h === H, on = one ? ctx : lx;
      if (one !== glow.one) { glow.one = one; loose.style.display = one ? 'none' : ''; dust = true; }
      if (one) bulb = dust = bulb || dust;
      if (bulb) {
        drew = now || 0;
        ctx.clearRect(view.x, view.y, view.w, view.h);
        ctx.globalAlpha = 0.95;
        for (i = 0; i < parts.length; i++) {
          p = parts[i];
          if (p.free) continue;
          c = lit ? p.colL : p.col;
          if (c !== was) ctx.fillStyle = was = c;
          ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.2832); ctx.fill();
        }
      }
      if (!dust) return;
      drewLoose = now || 0;
      if (!one) lx.clearRect(0, 0, W, H);
      on.fillStyle = lit ? '#a8a598' : '#a9dfe6';
      for (i = 0; i < parts.length; i++) {
        p = parts[i];
        if (!p.free) continue;
        on.globalAlpha = p.a; on.beginPath(); on.arc(p.x, p.y, p.r, 0, 6.2832); on.fill();
      }
    }

    /* Every drawn frame moves the dots by exactly the time since the last one (h, in 60ths of a second), so they go at the same speed on a 60, 120 or 144 Hz screen
       and what is drawn is always where they are right now (22 Dec: they moved in fixed steps of 1/60 s and fast screens drew the places in between, up to a step
       late). A slow frame is split into up to 3 moves, so nothing jumps and the bulb never forms in slow motion. Phones with a very fast screen skip every other frame. */
    var last = 0, STEP = 1000 / 60, TRIP = 560;   /* TRIP: ms after a dot sets off that it counts towards writing the words; smaller = sooner */
    var TEMPO = 2.2;   /* dots the pointer pushes live this much faster (out of the way and back), so they answer it at once; the bulb still forms at its own pace */
    function tick(now) {
      if (!running) return;
      raf = requestAnimationFrame(tick);
      var dt = last ? now - last : STEP;
      if (dt < 0) last = now;   /* some browsers' clocks can step back a little */
      if (dt <= 0 || (W < 700 && dt < 10)) return;
      if (!t0) t0 = now;
      last = now; dt = Math.min(dt, 3 * STEP);
      var n = clamp(Math.round(dt / STEP), 1, 3), res;
      for (var i = n - 1; i >= 0; i--) { res = step(now - i * dt / n, dt / n / STEP); settle(res, dt / n / STEP); }
      draw(now);
    }
    var drag = [1, 1], grip = [1, 1];   /* glide and spring damping over h, for the ordinary and the fast tempo */
    function step(now, h) {
      var el = now - t0, settled = 0, bound = 0, fastest = 0, drift = 0, due = 0;
      drag[0] = Math.pow(.985, h); drag[1] = Math.pow(.985, h * TEMPO); grip[0] = Math.pow(.88, h); grip[1] = Math.pow(.88, h * TEMPO);
      for (var i = 0; i < parts.length; i++) {
        var p = parts[i];
        if (!p.free && el > p.delay + TRIP) due++;
        var dx = p.x - mouse.x, dy = p.y - mouse.y, d2 = dx * dx + dy * dy;
        var flung = p.scat && now < p.scat, x0 = p.x, y0 = p.y, near = d2 < 4000 && d2 > 0.01;
        if (near) p.hot = now + 600;
        var fast = !flung && p.hot > now ? 1 : 0, u = fast ? h * TEMPO : h;
        if (near) { var d = Math.sqrt(d2), f = (1 - d2 / 4000) * 1.6 * u / d; p.vx += dx * f; p.vy += dy * f; }
        if (p.free || el < p.delay || flung) {
          p.vx = (p.vx + Math.cos(now / 2300 + p.seed) * 0.004 * u) * drag[fast]; p.vy = (p.vy + Math.sin(now / 2700 + p.seed) * 0.004 * u) * drag[fast];
          p.x += p.vx * u; p.y += p.vy * u;
          if (flung) {
            /* scattered bulb dots bounce off the top and sides (and the pen line, see bounce) instead of wrapping to the other side */
            if (p.x < p.r) { p.x = p.r; p.vx = Math.abs(p.vx) * 0.7; } else if (p.x > W - p.r) { p.x = W - p.r; p.vx = -Math.abs(p.vx) * 0.7; }
            if (p.y < p.r) { p.y = p.r; p.vy = Math.abs(p.vy) * 0.7; } else if (!floor && p.y > H - p.r) { p.y = H - p.r; p.vy = -Math.abs(p.vy) * 0.7; }
          } else {
            if (p.x < -10) p.x = W + 10; else if (p.x > W + 10) p.x = -10;
            if (floor) { if (p.y < p.r) { p.y = p.r; p.vy = Math.abs(p.vy) * 0.7; } }   /* can't come back in from below: the line is in the way */
            else if (p.y < -10) p.y = H + 10; else if (p.y > H + 10) p.y = -10;
          }
        } else {
          bound++;
          var tx = p.tx + Math.sin(now / 1500 + p.seed) * 1.1, ty = p.ty + Math.cos(now / 1700 + p.seed) * 1.1;
          /* after a click scatter, the pull back starts weak and builds up over ~1.8 s, so the dots drift home slowly */
          var k = p.scat ? 0.014 * Math.min(1, 0.3 + 0.7 * (now - p.scat) / 1800) : 0.014;
          p.vx = (p.vx + (tx - p.x) * k * u) * grip[fast]; p.vy = (p.vy + (ty - p.y) * k * u) * grip[fast];
          p.x += p.vx * u; p.y += p.vy * u;
          if (Math.abs(p.tx - p.x) + Math.abs(p.ty - p.y) < 6) settled++;
        }
        if (floor && p.y + p.r + HALF >= floorTop) bounce(p, x0, y0, u);
        var v2 = p.vx * p.vx + p.vy * p.vy;
        if (p.free) { if (v2 > drift) drift = v2; } else if (v2 > fastest) fastest = v2;
      }
      speed = fastest; stir = drift;
      return { settled: settled, bound: bound, due: due };
    }
    function settle(res, h) {
      var bound = res.bound;
      if (bound && !gone) { gone = true; hero.classList.add('go'); }   /* starts the headline's crossing-out (17 Dec) */
      if (now2 && wrote < 1) {
        /* share of the bulb's dots that are due in place by now (the last few stragglers don't count). It goes by the clock, not by where the dots
           are, so clicking the bulb and flinging them about doesn't hold the words up (20 Dec) */
        if (!bulbN) parts.forEach(function (q) { if (!q.free) bulbN++; });
        wrote = Math.max(wrote, wrote + (clamp(res.due / (bulbN * .96), 0, 1) - wrote) * (1 - Math.pow(.7, h)));
        if (wrote > .985) wrote = 1;
        now2.style.clipPath = wrote < 1 ? 'inset(-20% ' + (100 - 103 * wrote).toFixed(1) + '% -30% -3%)' : '';
        if (wrote === 1) hero.classList.add('written');
      }
      var want = bound ? clamp(res.settled / (parts.length * 0.8), 0, 1) : 0;
      glow.a += (want - glow.a) * (1 - Math.pow(.97, h));
    }
    function start() { if (calm || running || !visible || doc.hidden) return; running = true; last = 0; raf = requestAnimationFrame(tick); }
    function stop() { running = false; cancelAnimationFrame(raf); }

    if (calm) hero.classList.add('go', 'written');
    window.addEventListener('themechange', function () {
      draw();   /* at once, even while running, so the theme's cross-fade shows the same dots in their new colour */
    });
    build();
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(build);
    /* rebuild once per frame while resizing or zooming (not 150 ms later), and redraw straight away so the canvas is never shown stretched */
    var rq = false;
    function resized() { if (rq) return; rq = true; requestAnimationFrame(function () { rq = false; build(); draw(); }); }
    window.addEventListener('resize', resized);
    if (window.ResizeObserver) new ResizeObserver(resized).observe(hero);
    hero.addEventListener('pointermove', function (e) { var r = hero.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top; });
    hero.addEventListener('pointerleave', function () { mouse.x = mouse.y = -9999; });
    hero.addEventListener('click', function (e) {
      if (e.target.closest('a, button')) return;
      var r = hero.getBoundingClientRect(), cx = e.clientX - r.left, cy = e.clientY - r.top;
      /* click: dots near the click scatter outwards (closer ones fly further), drift for a moment, then fly back into the lightbulb */
      var now = performance.now(), R = 150;   /* 14 Dec: reach 150px (the 300px version, halved) */
      parts.forEach(function (p) {
        var dx = p.x - cx, dy = p.y - cy, d = Math.sqrt(dx * dx + dy * dy) || 1;
        if (d >= R) return;
        /* speed falls off fast with distance from the click: 52 right under it (15 Dec: doubled from 26), about 19 at 30px, 4 at 75px, almost 0 at the 150px edge (with a little jitter) */
        var a = Math.atan2(dy, dx) + (Math.random() - 0.5) * 0.7, v = 52 * Math.exp(-d / 30) * (0.9 + Math.random() * 0.2);
        p.vx += Math.cos(a) * v; p.vy += Math.sin(a) * v;
        if (!p.free) p.scat = now + 900 + Math.random() * 600;
      });
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (es) { visible = es[0].isIntersecting; if (visible) start(); else stop(); }).observe(hero);
    }
    doc.addEventListener('visibilitychange', function () { if (doc.hidden) stop(); else start(); });
    start();
  })();

  /* Three lenses: big, solvable, overlooked */
  (function () {
    var fig = $('#lens-figure');
    if (!fig) return;
    var btns = $$('.toggle[data-lens]');
    /* Watercolour (17 Dec): yellow paint soaks outwards from the middle of exactly the part that matches the ticks (inside every
       ticked circle, outside every unticked one), while the paint from before fades away */
    var region = $('#lens-region', fig), count = 0, last = null;
    var shapes = window.Path2D ? $$('.lens-hit', fig).map(function (p) { return new Path2D(p.getAttribute('d')); }) : [];
    var probe = doc.createElement('canvas').getContext('2d');
    function middle(key) {
      var n = 0, sx = 0, sy = 0, at = [], far = 0;
      if (shapes.length === 3) for (var y = 30; y < 350; y += 8) for (var x = 20; x < 380; x += 8) {
        if (shapes.every(function (p, i) { return probe.isPointInPath(p, x, y) === (key[i] === '1'); })) { n++; sx += x; sy += y; at.push([x, y]); }
      }
      if (!n) return [200, 190, 220];
      at.forEach(function (p) { far = Math.max(far, Math.hypot(p[0] - sx / n, p[1] - sy / n)); });
      return [sx / n, sy / n, (far + 34) / .82];   /* how far the paint must reach, even where its edge dips in */
    }
    /* the wet edge: an uneven ring, different every time */
    function blot(R) {
      var d = '', N = 44, a = Math.random() * 6.28, b = Math.random() * 6.28, c = Math.random() * 6.28, q = [];
      for (var i = 0; i < N; i++) { var t = i / N * 6.2832, r = R * (1 + .1 * Math.sin(t * 3 + a) + .06 * Math.sin(t * 7 + b) + .035 * Math.sin(t * 13 + c)); q.push([Math.cos(t) * r, Math.sin(t) * r]); }
      for (i = 0; i <= N; i++) { var u = q[i % N], v = q[(i + 1) % N], m = ((u[0] + v[0]) / 2).toFixed(1) + ' ' + ((u[1] + v[1]) / 2).toFixed(1); d += i ? 'Q' + u[0].toFixed(1) + ' ' + u[1].toFixed(1) + ' ' + m : 'M' + m; }
      return d + 'Z';
    }
    function paint(key) {
      if (key === last) return;
      var first = last === null; last = key;
      $$('.paint', region).forEach(function (o) {
        if (calm || !o.animate) { o.remove(); return; }
        if (o.classList.contains('old')) return;
        o.classList.add('old');
        o.animate([{ opacity: getComputedStyle(o).opacity }, { opacity: 0 }], { duration: 420, easing: 'ease-out', fill: 'forwards' }).onfinish = function () { o.remove(); };
      });
      if (key === '000') return;
      var id = 'soak-' + (count++), c = middle(key);
      var h = '<g mask="url(#' + id + ')"><use href="#lens-paint"/></g>';
      ['a', 'b', 'c'].forEach(function (x, i) { if (key[i] === '0') h = '<g mask="url(#not-' + x + ')">' + h + '</g>'; });
      ['a', 'b', 'c'].forEach(function (x, i) { if (key[i] === '1') h = '<g clip-path="url(#clip-' + x + ')">' + h + '</g>'; });
      region.insertAdjacentHTML('beforeend', '<g class="paint' + (key === '111' ? ' full' : '') + '"><mask id="' + id + '" maskUnits="userSpaceOnUse" x="-60" y="-60" width="520" height="500"><g filter="url(#lens-soft)"><g transform="translate(' + c[0].toFixed(1) + ' ' + c[1].toFixed(1) + ')"><path class="soak" fill="#fff" d="' + blot(c[2]) + '"/></g></g></mask>' + h + '</g>');
      var s = $('.soak', region.lastElementChild);
      if (!first && !calm && s.animate) s.animate([{ transform: 'scale(0)' }, { transform: 'scale(1)' }], { duration: 1000, easing: 'cubic-bezier(.3, .4, .4, 1)', fill: 'backwards' });
    }
    function update() {
      var key = btns.map(function (b) { return b.getAttribute('aria-pressed') === 'true' ? '1' : '0'; }).join('');
      btns.forEach(function (b) {
        var id = b.getAttribute('data-lens'), off = b.getAttribute('aria-pressed') !== 'true';
        $('#' + id).classList.toggle('off', off);
        /* the yellow centre is drawn from copies of the circles; move them too so the yellow follows the circle as it slides */
        $$('.m-' + id.slice(5), fig).forEach(function (m) { m.classList.toggle('off', off); });
      });
      paint(key);
      fig.classList.toggle('all', key === '111');
      fig.setAttribute('data-n', key.split('1').length - 1);   /* how many are ticked */
      $$('.lens-ex').forEach(function (ex) { ex.hidden = ex.getAttribute('data-key') !== key; });
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () { b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true'); update(); });
    });
    update();
  })();

  /* Term timeline: progress line and the week strip that follows you down the page */
  (function () {
    var tl = $('.timeline');
    if (!tl) return;
    var fill = $('.timeline-fill', tl), weeks = $$('.wk', tl), cells = {}, ticking = false;
    $$('.strip li[data-wk]').forEach(function (c) { cells[c.getAttribute('data-wk')] = c; });
    var bar = $('.strip-bar');
    function update() {
      ticking = false;
      var r = tl.getBoundingClientRect(), line = (bar ? bar.getBoundingClientRect().bottom : 80) + 60;
      var best = weeks[0], seenIt = r.top < window.innerHeight && r.bottom > 0;
      weeks.forEach(function (w) { if (w.getBoundingClientRect().top <= line) best = w; });
      if (fill) fill.style.height = clamp((line - r.top) / r.height, 0, 1) * (r.height - 16) + 'px';   /* after all the measuring, so the page is laid out once per frame */
      weeks.forEach(function (w) {
        var on = w === best && seenIt;
        w.classList.toggle('is-now', on && !w.classList.contains('wk-rest'));  /* no-event weeks (W6): no highlighter, node doesn't grow */
        var c = cells[w.id];
        if (c) c.classList.toggle('is-now', on);
      });
    }
    /* Clicking a week (or arriving with #w2) lands it just below the stuck week strip, past the line update() uses */
    function pad() {
      if (!bar) return;
      var stuck = (parseFloat(getComputedStyle(bar).top) || 0) + bar.offsetHeight;
      doc.documentElement.style.scrollPaddingTop = Math.round(stuck + 16) + 'px';
    }
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    window.addEventListener('resize', function () { pad(); update(); });
    pad(); update();
    if (location.hash && /^#(ow|w\d+)$/.test(location.hash)) { var t0 = doc.getElementById(location.hash.slice(1)); if (t0) t0.scrollIntoView(); }
  })();
  /* One shared tooltip for anything with data-tip (week dots, black bars, join button) */
  (function () {
    var tip = doc.createElement('div'), cur = null;
    tip.id = 'tip'; tip.setAttribute('role', 'tooltip');
    doc.body.appendChild(tip);
    function show(el) {
      cur = el;
      var t = el.getAttribute('data-tip'), h = el.getAttribute('data-tip-title');
      tip.textContent = '';
      if (h) { var b = doc.createElement('b'); b.textContent = h; tip.appendChild(b); }
      tip.appendChild(doc.createTextNode(t));
      tip.classList.toggle('teal', el.getAttribute('data-tip-tone') === 'teal');
      tip.classList.toggle('white', el.getAttribute('data-tip-tone') === 'white');
      tip.classList.toggle('snow', !!(el.matches && el.matches('.join-late') && el.closest('.site-head:not(.light)')));  /* Join us over the dark navbar: plain white box */
      tip.style.left = '0px'; tip.style.top = '0px';
      var r = el.getBoundingClientRect(), tw = tip.offsetWidth, th = tip.offsetHeight;
      var x = clamp(r.left + r.width / 2 - tw / 2, 8, root.clientWidth - tw - 8);
      var y = r.top - th - 10;
      if (y < 6) y = r.bottom + 10;
      tip.style.left = (x + window.scrollX) + 'px'; tip.style.top = (y + window.scrollY) + 'px';
      tip.classList.add('show');
    }
    function hide() { cur = null; tip.classList.remove('show'); }
    $$('[data-tip]').forEach(function (el) {
      el.addEventListener('mouseenter', function () { show(el); });
      el.addEventListener('mouseleave', hide);
      el.addEventListener('focus', function () { show(el); });
      el.addEventListener('blur', hide);
      el.addEventListener('click', function (e) { if (el.tagName !== 'A') { e.stopPropagation(); if (cur === el && tip.classList.contains('show') && e.detail === 0) hide(); else show(el); } });
    });
    doc.addEventListener('click', hide);
    window.addEventListener('scroll', hide, { passive: true });
  })();

  /* Effective + Altruism: tap the brain for questions, tap the heart to widen the circle */
  $$('.word-art').forEach(function (btn) {
    var words = (btn.getAttribute('data-words') || '').split('|'), last = -1, timer;
    var heart = btn.hasAttribute('data-heart');
    /* Fade a bubble out, then remove it (the timeout covers reduced motion, where no animation runs) */
    function fade(el) {
      if (el.classList.contains('out')) return;
      el.classList.add('out');
      var gone = function () { if (el.parentNode) el.remove(); };
      el.addEventListener('animationend', function (ev) { if (ev.target === el) gone(); }); setTimeout(gone, 450);
    }
    btn.addEventListener('click', function (e) {
      $$('.bubble', btn).forEach(fade);
      /* no words (the home page drawings since 18 Nov): just the heartbeat / brain flash, no bubble */
      if (!words[0]) { btn.classList.remove('beat', 'fire'); void btn.offsetWidth; btn.classList.add(heart ? 'beat' : 'fire'); return; }
      var n; do { n = Math.floor(Math.random() * words.length); } while (n === last && words.length > 1);
      last = n;
      var b = doc.createElement('span'); b.className = 'bubble'; b.textContent = words[n];
      btn.appendChild(b);
      btn.classList.remove('beat', 'fire'); void btn.offsetWidth; btn.classList.add(heart ? 'beat' : 'fire');
      clearTimeout(timer); timer = setTimeout(function () { fade(b); btn.classList.remove('fire'); }, 2600);
    });
  });

  /* "kindness": a click throws a few hand-drawn hearts, no two the same */
  $$('.kind').forEach(function (k) {
    var word = k.textContent;
    k.textContent = '';
    k.setAttribute('aria-label', word);
    word.split('').forEach(function (ch, i) {
      var s = doc.createElement('span'); s.className = 'kl'; s.textContent = ch; s.style.setProperty('--i', i); s.setAttribute('aria-hidden', 'true'); k.appendChild(s);
    });
    k.setAttribute('tabindex', '0'); k.setAttribute('role', 'button');
    var N = 6;   /* hearts per click (17 Dec: was 9) */
    /* what the hand is aiming for: a plain symmetrical heart (480 x 480). This is its right half, from the dip over the top and
       down to the tip, as three curves; the left half is the mirror image (17 Dec: was traced from Nicole's heart) */
    var HALF = [[0, 152], [12, 96, 56, 58, 108, 58], [172, 58, 212, 106, 212, 172], [212, 278, 104, 358, 0, 440]], AIM = [];
    for (var c = 1; c < 4; c++) for (var q = c > 1 ? 1 : 0; q <= 5; q++) {
      var o = HALF[c - 1].slice(-2), b3 = HALF[c], u = q / 5, v1 = 1 - u;
      AIM.push([0, 1].map(function (k) { return v1 * v1 * v1 * o[k] + 3 * v1 * v1 * u * b3[k] + 3 * v1 * u * u * b3[2 + k] + u * u * u * b3[4 + k]; }));
    }
    function rnd(a, b) { return a + Math.random() * (b - a); }
    /* one attempt at that heart. Everyone aims for the same even shape and just misses: one lobe comes out a little bigger, the
       tip lands slightly off centre, the hand wobbles, and the line does not quite meet (or overshoots) where it began */
    function drawHeart() {
      var tipX = rnd(-20, 20), tipY = rnd(-24, 14), tall = rnd(.93, 1.06), turn = rnd(-.07, .07), TIP = AIM.length - 1, pts = [];
      function half(side) {
        var wide = rnd(.9, 1.07), up = rnd(.86, 1.1), belly = rnd(-13, 13), endX = rnd(-9, 9), endY = rnd(-14, 12), w = rnd(0, 6.28), w2 = rnd(0, 6.28);
        return AIM.map(function (a, n) {
          var f = n / TIP, x = side * a[0] * wide, y = a[1] - 250, near = Math.max(0, 1 - n / 3), down = Math.pow(f, 3);
          y = (y < 0 ? y * up : y) * tall;
          x += side * belly * Math.sin(Math.PI * f) + tipX * down + endX * near + 3.6 * Math.sin(n * .8 + w) * (1 - down);
          y += tipY * down + endY * near + 3.6 * Math.sin(n * .95 + w2) * (1 - down);
          return [x * Math.cos(turn) - y * Math.sin(turn) + 240, x * Math.sin(turn) + y * Math.cos(turn) + 250];
        });
      }
      pts = half(-1).concat(half(1).reverse().slice(1));   /* down the left side, then back up the right */
      /* a smooth line through the points, in two strokes so that the tip stays sharp */
      function line(p) {
        var d = '';
        for (var j = 0; j < p.length - 1; j++) {
          var a = p[j - 1] || p[j], b = p[j], c = p[j + 1], e = p[j + 2] || c;
          d += 'C' + [b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, c[0], c[1]].map(function (q) { return q.toFixed(1); }).join(' ');
        }
        return d;
      }
      var NS = 'http://www.w3.org/2000/svg', s = doc.createElementNS(NS, 'svg'), p = doc.createElementNS(NS, 'path');
      p.setAttribute('d', 'M' + pts[0][0].toFixed(1) + ' ' + pts[0][1].toFixed(1) + line(pts.slice(0, TIP + 1)) + line(pts.slice(TIP)));
      p.setAttribute('fill', '#ffda1f'); p.setAttribute('stroke', '#111'); p.setAttribute('stroke-width', rnd(9, 14).toFixed(1));
      p.setAttribute('stroke-linecap', 'round'); p.setAttribute('stroke-linejoin', 'round');
      s.setAttribute('viewBox', '0 0 480 480'); s.setAttribute('class', 'kind-heart'); s.setAttribute('aria-hidden', 'true'); s.appendChild(p);
      return s;
    }
    function mix(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
    /* each heart is thrown (vx, vy in px/s) and then pulled down by gravity, fading as it falls */
    function fall(h, vx, vy, tilt, spin, T) {
      var G = 1400, frames = [];
      for (var f = 0; f <= 20; f++) {
        var t = T * f / 20;
        frames.push({ offset: f / 20, opacity: f < 13 ? 1 : (20 - f) / 7,
          transform: 'translate(' + (vx * t).toFixed(1) + 'px,' + (vy * t + G * t * t / 2).toFixed(1) + 'px) rotate(' + (tilt + spin * t).toFixed(0) + 'deg) scale(' + Math.min(1, .3 + f / 4) + ')' });
      }
      h.animate(frames, { duration: T * 1000, easing: 'linear', fill: 'forwards' }).onfinish = function () { h.remove(); };
    }
    function spread(e) {
      if (calm || !k.animate) return;
      k.classList.remove('hug'); void k.offsetWidth; k.classList.add('hug');
      /* from the click point; from the keyboard, from the middle of the word */
      var r = k.getBoundingClientRect(), mouse = e && e.type === 'click' && e.detail > 0;
      var ox = mouse ? e.clientX - r.left : r.width / 2, oy = mouse ? e.clientY - r.top : r.height / 2;
      /* random but even: the circle is cut into N slices with one heart somewhere in each, and sizes and speeds are
         one from each step of small to large, shuffled, so no click is all big, all small or all on one side */
      var turn = Math.random() * Math.PI * 2, steps = [], i;
      for (i = 0; i < N; i++) steps.push((i + Math.random()) / N);
      var size = mix(steps.slice()), speed = mix(steps.slice());
      for (i = 0; i < N; i++) {
        var a = turn + (i + .15 + Math.random() * .7) / N * Math.PI * 2, px = Math.round(13 + 21 * Math.pow(size[i], 1.3)), v = 150 + 230 * speed[i], h = drawHeart();
        h.style.cssText = 'width:' + px + 'px;height:' + px + 'px;left:' + (ox - px / 2).toFixed(1) + 'px;top:' + (oy - px / 2).toFixed(1) + 'px';
        k.appendChild(h);
        fall(h, Math.cos(a) * v, Math.sin(a) * v * .8 - 330, Math.random() * 70 - 35, Math.random() * 300 - 150, .85 + Math.random() * .3);
      }
    }
    k.addEventListener('mousedown', function (e) { if (e.detail > 1) e.preventDefault(); });   /* no double or triple click selecting the line */
    k.addEventListener('click', spread);
    k.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); spread(); } });
  });

  /* YouTube: nothing loads from YouTube until someone presses play */
  $$('.yt[data-yt]').forEach(function (b) {
    b.addEventListener('click', function () {
      var f = doc.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + b.getAttribute('data-yt') + '?autoplay=1&rel=0';
      f.title = b.getAttribute('aria-label') || 'Video';
      f.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      f.allowFullscreen = true;
      var wrap = doc.createElement('div'); wrap.className = 'yt'; wrap.appendChild(f);
      b.replaceWith(wrap);
    });
  });

  /* Dropdowns open and close smoothly */
  $$('details').forEach(function (d) {
    var sum = $('summary', d), body = sum && sum.nextElementSibling;
    if (!sum || !body || calm || !body.animate) return;
    var busy = false;
    sum.addEventListener('click', function (e) {
      e.preventDefault();
      if (busy) return;
      busy = true;
      /* Animate the whole box between its closed and open heights, so padding and margins shrink too
         and nothing is left hanging at the end. The text fades quickly so it is gone before the box shuts. */
      var opening = !d.open, from = d.offsetHeight, to;
      d.open = !d.open; to = d.offsetHeight;
      if (!opening) { d.open = true; d.classList.add('closing'); }   /* the + turns back straight away */
      d.style.overflow = 'hidden'; d.style.boxSizing = 'border-box';
      var fade = body.animate(opening ? [{ opacity: 0 }, { opacity: 1 }] : [{ opacity: 1 }, { opacity: 0 }], { duration: opening ? 320 : 140, easing: 'ease', fill: 'forwards' });
      var a = d.animate([{ height: from + 'px' }, { height: to + 'px' }], { duration: opening ? 320 : 220, easing: opening ? 'cubic-bezier(.2,.8,.2,1)' : 'cubic-bezier(.4,0,.6,1)' });
      a.onfinish = a.oncancel = function () { if (!opening) d.open = false; d.classList.remove('closing'); fade.cancel(); d.style.overflow = ''; d.style.boxSizing = ''; busy = false; };
    });
  });

  /* Syllabus: open the session named in the address, e.g. fellowship.html#s3 */
  function openFromHash() {
    var el = location.hash && doc.getElementById(location.hash.slice(1));
    var d = el && (el.tagName === 'DETAILS' ? el : el.closest('details'));
    if (d) { d.open = true; el.scrollIntoView(); }
  }
  window.addEventListener('hashchange', openFromHash);
  openFromHash();

  /* ---------- v4: more to play with ---------- */
  var fine = window.matchMedia && window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  /* runs when a picture is on the page. Not img.decode(): Firefox rejects it if the browser switches to another srcset size meanwhile */
  function loaded(im) {
    return new Promise(function (ok, no) {
      if (im.complete && im.naturalWidth) { ok(im); return; }
      im.addEventListener('load', function () { ok(im); }, { once: true }); im.addEventListener('error', no, { once: true });
    });
  }

  /* What is EA: the empty board and its title appear together, then everything on the board writes itself (17 Dec).
     assets/wie/board-strokes.json lists every letter (a box) and drawn line (its length, offset and points) in the order they were drawn, in the
     board's own 2450 x 1100 units (made by tools/board.html). Two dozen pens share the list, each starting further along
     it. Every stroke uncovers that bit of the finished picture on a canvas. When the last one is done nothing else moves: the canvas
     simply stays, until the window is resized or the theme changes (then the picture itself takes over). */
  $$('.wie-board').forEach(function (b) {
    var SECS = 1.2, PENS = 24;
    var dark = doc.documentElement.getAttribute('data-theme') === 'dark', im = $(dark ? '.wie-black' : '.wie-white', b), ended = false, c;
    function show() { b.classList.add('on'); }
    function end() {
      if (ended) return;
      ended = true; show(); b.classList.remove('writing');
      if (c) c.remove();
    }
    function load(src) { return new Promise(function (ok, no) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = no; i.src = src; }); }
    if (!im || !window.Promise) { show(); return; }
    if (calm || !window.fetch || !window.DOMMatrix || !window.Path2D) { loaded(im).then(show, show); return; }
    b.classList.add('writing');
    window.addEventListener('themechange', end);
    load('assets/wie/' + (dark ? 'black' : 'white') + 'board-blank.webp?v=5').then(show, show);
    var late = setTimeout(end, 6000);   /* slow connection: give up on the writing and show whatever has loaded */
    /* How the board sits: the canvas is only as big as the part of the board that shows (phones show the middle third), at 3x at most on phones (22 Dec: 2x looked blurry) */
    var cw, ch, fit, dpr, offX, offY;
    function place() {
      cw = b.clientWidth; ch = b.clientHeight; fit = Math.max(cw / 2450, ch / 1100);
      dpr = Math.min(window.devicePixelRatio || 1, cw < 800 ? 3 : 6, (cw < 800 ? 4900 : 2880) / (2450 * fit));
      offX = (cw / fit - 2450) / 2; offY = (ch / fit - 1100) / 2;
    }
    /* Only the part that shows is unpacked, and away from the main thread, so the page doesn't stall just as the writing starts.
       Gives back the picture, its scale, and where its corner is on the board. */
    function cut(i) {
      place();
      var part = i.naturalWidth < i.naturalHeight * 2, q = part ? i.naturalHeight / 1100 : i.naturalWidth / 2450, left = part ? (2450 - i.naturalWidth / q) / 2 : 0, whole = { pic: i, q: q, x: left, y: 0 };   /* phones get only the middle of the board (board-phone.webp) */
      if (!window.createImageBitmap) return whole;
      var x0 = Math.max(0, Math.floor((-offX - left) * q) - 40), y0 = Math.max(0, Math.floor(-offY * q) - 40);
      var w = Math.min(i.naturalWidth, Math.ceil((cw / fit - offX - left) * q) + 40) - x0, h = Math.min(i.naturalHeight, Math.ceil((ch / fit - offY) * q) + 40) - y0;
      return fetch(i.src).then(function (f) { return f.blob(); }).then(function (f) { return createImageBitmap(f, x0, y0, w, h); })
        .then(function (m) { return { pic: m, q: q, x: x0 / q + left, y: y0 / q }; }, function () { return whole; });
    }
    Promise.all([
      loaded(im).then(function () { return load(im.currentSrc || im.src); }).then(cut),   /* the same file without srcset, so its size is in real pixels */
      fetch('assets/wie/board-strokes.json?v=7').then(function (r) { return r.json(); })
    ]).then(function (got) {
      clearTimeout(late);
      if (ended) return;
      show();
      place();
      var got0 = got[0], seenL = -offX - 30, seenR = 2450 + offX + 30;
      c = doc.createElement('canvas'); c.width = Math.round(cw * dpr); c.height = Math.round(ch * dpr); c.setAttribute('aria-hidden', 'true');
      b.insertBefore(c, $('h1', b));
      var x = c.getContext('2d'), pat = x.createPattern(got0.pic, 'no-repeat');
      x.scale(fit * dpr, fit * dpr); x.translate(offX, offY);
      pat.setTransform(new DOMMatrix().translate(got0.x, got0.y).scale(1 / got0.q));
      x.strokeStyle = x.fillStyle = pat; x.lineWidth = 15; x.lineCap = x.lineJoin = 'round';
      var list = [], total = 0, done = 0;
      got[1].forEach(function (it) {
        if (it.b) { it.b.forEach(function (q) { if (q[0] + q[2] > seenL && q[0] < seenR) list.push({ q: q, w: Math.max(8, q[2]) + 6 }); }); return; }
        /* a line: its length, where it sits, and the points along it, 7 apart (measured beforehand: doing it here made phones stutter) */
        var n = it.p[0], ox = it.p[1] || 0, pts = it.p[3], lo = 1e9, hi = -1e9;
        for (var i = 0; i < pts.length; i += 2) { lo = Math.min(lo, pts[i] + ox); hi = Math.max(hi, pts[i] + ox); }
        if (hi > seenL && lo < seenR) list.push({ p: pts, k: pts.length / 2 - 1, i: 0, ox: ox, oy: it.p[2] || 0, w: Math.max(20, n * .55) });
      });
      list.forEach(function (u) { total += u.w; });
      var each = total / PENS, run = SECS - .12;
      list.forEach(function (u) { var pen = Math.floor(done / each); u.at = (pen * 7 % PENS) * .12 / PENS + (done - pen * each) / each * run; u.d = u.w / each * run; u.g = 0; done += u.w; });
      var t0 = 0;
      requestAnimationFrame(function frame(now) {
        if (ended) return;
        t0 = t0 || now;
        /* everything the two dozen pens did since the last frame goes over as two shapes, one of boxes and one of lines, not hundreds of small ones */
        var boxes = new Path2D(), lines = new Path2D(), some = 0, t = (now - t0) / 1000 - .1, left = 0;   /* a short beat with the empty board */
        list.forEach(function (u) {
          if (u.g >= 1) return;
          left++;
          if (t < u.at) return;
          var g = clamp((t - u.at) / u.d, 0, 1), q = u.q;
          if (q) { var from = q[0] - 6 + (q[2] + 10) * u.g; boxes.rect(from, q[1] - 3, q[0] - 5 + (q[2] + 10) * g - from, q[3] + 6); some = 1; }
          else {
            var upto = Math.floor(g * u.k);
            if (upto > u.i) {
              lines.moveTo(u.p[u.i * 2] + u.ox, u.p[u.i * 2 + 1] + u.oy);
              for (var i = u.i + 1; i <= upto; i++) lines.lineTo(u.p[i * 2] + u.ox, u.p[i * 2 + 1] + u.oy);
              u.i = upto; some = 1;
            }
          }
          u.g = g;
        });
        if (some) { x.fill(boxes); x.stroke(lines); }
        if (left) { requestAnimationFrame(frame); return; }
        x.fillRect(0, 0, 2450, 1100);   /* any speck the pens missed */
        window.addEventListener('resize', end);
      });
    }).catch(end);
  });

  /* About us: the photo and its title fade in as one, once the photo is ready */
  $$('.ti-us').forEach(function (u) {
    function show() { u.classList.add('on'); }
    var im = $('img', u);
    if (im && window.Promise) loaded(im).then(function () { return im.decode ? im.decode() : 0; }).then(show, show); else show();   /* unpacked first, so the fade doesn't stutter */
  });

  /* Events noticeboard and Intro Program books: they come in once their pictures are unpacked (1.5 s at most), so phones don't
     unpack them mid-animation. A cursor lifts the one it is over; a tap lifts one, and a second tap puts it back (19 Dec).
     Done here and not with :hover, because phones leave :hover stuck on whatever was tapped last. */
  $$('.ti-board, .ti-books').forEach(function (t) {
    var items = $$('.board-posters li, .fan li', t), ptr = 'mouse';
    function go() { t.classList.add('on'); }
    if (window.Promise) Promise.all(items.map(function (li) {
      var im = $('img', li);
      return li.offsetWidth && im.decode ? loaded(im).then(function () { return im.decode(); }).catch(function () {}) : 0;
    })).then(go, go);
    else go();
    setTimeout(go, 1500);
    function up(li) { items.forEach(function (o) { o.classList.toggle('up', o === li); }); }
    items.forEach(function (li) {
      li.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch') up(li); });
      li.addEventListener('pointerleave', function (e) { if (e.pointerType !== 'touch') up(null); });
    });
    doc.addEventListener('pointerdown', function (e) { ptr = e.pointerType; }, { passive: true });
    doc.addEventListener('click', function (e) {
      if (ptr !== 'touch') return;
      var li = e.target.closest && e.target.closest('.board-posters li, .fan li');
      up(li && !li.classList.contains('up') ? li : null);
    });
  });

  /* Inner-page heroes: drifting dots that link up with the cursor */
  $$('.page-hero canvas.dots').forEach(function (c) {
    if (!c.getContext) return;
    var hero = c.parentNode, ctx = c.getContext('2d'), W = 0, H = 0, pts = [], m = { x: -999, y: -999 }, raf = 0, on = false;
    function size() {
      var r = hero.getBoundingClientRect(), dpr = sharpness(r.width, r.height);
      W = r.width; H = r.height; c.width = Math.round(W * dpr); c.height = Math.round(H * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var n = clamp(Math.round(W * H / 13000), 22, 90); pts = [];
      for (var i = 0; i < n; i++) pts.push({ x: Math.random() * W, y: Math.random() * H, vx: (Math.random() - .5) * .3, vy: (Math.random() - .5) * .3, r: .9 + Math.random() * 1.9, a: .25 + Math.random() * .45, sun: Math.random() < .22 });
      draw();
    }
    function draw() {
      var lit = doc.documentElement.getAttribute('data-theme') !== 'dark';
      ctx.clearRect(0, 0, W, H);
      for (var i = 0; i < pts.length; i++) {
        var p = pts[i], dx = p.x - m.x, dy = p.y - m.y, d = Math.sqrt(dx * dx + dy * dy), near = d < 200;
        if (near) { ctx.globalAlpha = (1 - d / 200) * .55; ctx.strokeStyle = lit ? '#f0b51f' : '#ffda1f'; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(m.x, m.y); ctx.lineTo(p.x, p.y); ctx.stroke(); }
        /* the closer to the cursor, the yellower (and brighter): fades in from 200px to 170px, full yellow inside 170px */
        var t = near ? Math.min(1, (200 - d) / 30) : 0;
        ctx.globalAlpha = p.a + (1 - p.a) * t;
        ctx.fillStyle = lit ? (p.sun || t > .5 ? '#f0b51f' : '#a8a598') : p.sun ? '#ffda1f' : 'rgb(' + Math.round(169 + 86 * t) + ',' + Math.round(223 - 5 * t) + ',' + Math.round(230 - 199 * t) + ')';
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r + t, 0, 6.2832); ctx.fill();
      }
      ctx.globalAlpha = 1;
    }
    function tick() {
      if (!on) return;
      for (var i = 0; i < pts.length; i++) {
        var p = pts[i]; p.x += p.vx; p.y += p.vy;
        if (p.x < -8) p.x = W + 8; else if (p.x > W + 8) p.x = -8;
        if (p.y < -8) p.y = H + 8; else if (p.y > H + 8) p.y = -8;
      }
      draw(); raf = requestAnimationFrame(tick);
    }
    size();
    var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(size, 150); });
    /* follow the cursor even a little below the hero, so the lines fade in as it comes up rather than switching on at the edge */
    window.addEventListener('pointermove', function (e) { var r = hero.getBoundingClientRect(); m.x = e.clientX - r.left; m.y = e.clientY - r.top; if (m.y > H + 220 || m.y < -220) m.x = m.y = -999; if (calm) draw(); }, { passive: true });
    doc.addEventListener('pointerleave', function () { m.x = m.y = -999; if (calm) draw(); });
    if (calm) return;
    function go(v) { if (v && !on) { on = true; raf = requestAnimationFrame(tick); } else if (!v) { on = false; cancelAnimationFrame(raf); } }
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { go(es[0].isIntersecting && !doc.hidden); }).observe(hero); else go(true);
    doc.addEventListener('visibilitychange', function () { go(!doc.hidden); });
  });

  /* A faint light follows the cursor in the top section of each page (not the bands below) */
  if (fine) $$('.hero.grid-paper, .page-hero.grid-paper').forEach(function (b) {
    /* tracked across the window, so the light slides in from the edge when the cursor comes up from below */
    var ev = null;
    window.addEventListener('pointermove', function (e) {
      if (!ev) requestAnimationFrame(function () {
        var r = b.getBoundingClientRect(), x = ev.clientX, y = ev.clientY; ev = null;
        if (r.bottom < -300) return;
        b.style.setProperty('--mx', (x - r.left) + 'px'); b.style.setProperty('--my', (y - r.top) + 'px');
      });
      ev = e;
    }, { passive: true });
    doc.addEventListener('pointerleave', function () { b.style.setProperty('--mx', '-999px'); });
  });

  /* Illustrations bounce when poked */
  doc.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.art');
    if (!a || e.target.closest('a, button, [role="button"], summary')) return;
    a.classList.remove('boing'); void a.offsetWidth; a.classList.add('boing');
  });

  /* About us: a name (or face) on the group photo opens that person's pop-up */
  var pop = $('#person-pop');
  if (pop && pop.showModal) {
    var opener = null;
    var closePop = function () {
      if (!pop.open || pop.classList.contains('closing')) return;
      pop.classList.add('closing');
      setTimeout(function () { pop.classList.remove('closing'); pop.close(); }, calm ? 0 : 160);
    };
    $$('.who').forEach(function (b) {
      b.addEventListener('click', function () {
        opener = b;
        $('.pp-photo', pop).src = b.getAttribute('data-photo');
        $('#pp-name', pop).textContent = b.getAttribute('data-full');
        $('.pp-role', pop).textContent = b.getAttribute('data-role');
        $('.pp-study', pop).textContent = b.getAttribute('data-study');
        $('.pp-more', pop).innerHTML = doc.getElementById(b.getAttribute('data-more')).innerHTML;
        pop.showModal();
      });
    });
    $$('.who-face').forEach(function (f) { f.addEventListener('click', function () { $('.who[data-more="' + f.getAttribute('data-more') + '"]').click(); }); });
    pop.addEventListener('cancel', function (e) { e.preventDefault(); closePop(); });
    pop.addEventListener('click', function (e) { if (!e.target.closest('a')) closePop(); });   /* any tap closes it, inside or outside (links still work) */
    pop.addEventListener('close', function () { if (opener) opener.focus({ preventScroll: true }); });
  }

  /* Lens circles are switches too */
  $$('.toggle[data-lens]').forEach(function (b) { var c = doc.getElementById(b.getAttribute('data-lens')); if (c) c.addEventListener('click', function () { b.click(); }); });

  /* Event carousel on the home page: arrows scroll by about one screenful of cards, and fade at either end (19 Nov) */
  $$('.ev-car').forEach(function (car) {
    var track = $('.ev-car-track', car), prev = $('.ev-car-btn.prev', car), next = $('.ev-car-btn.next', car);
    /* only the current week and the next one: weeks start on a Monday (data-start); before term it shows the first two, after term the last two */
    (function () {
      var cards = $$('.ev-box[data-start]', track), starts = [];
      cards.forEach(function (c) { if (starts.indexOf(c.dataset.start) < 0) starts.push(c.dataset.start); });
      starts.sort();
      if (!starts.length) return;
      var d = new Date(), today = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
      var i = -1;
      starts.forEach(function (s, n) { if (s <= today) i = n; });
      i = Math.max(0, Math.min(i, starts.length - 2));
      var keep = starts.slice(i, i + 2);
      cards.forEach(function (c) { c.hidden = keep.indexOf(c.dataset.start) < 0; });
      var shown = cards.filter(function (c) { return !c.hidden; });
      shown[0].classList.add('edge-l'); shown[shown.length - 1].classList.add('edge-r');
    })();
    if (!track || !prev || !next) return;
    function step() { var c = $('.ev-box', track); return c ? (c.getBoundingClientRect().width + 18) * (window.innerWidth > 900 ? 2 : 1) : 300; }
    function update() {
      var max = track.scrollWidth - track.clientWidth;
      prev.disabled = track.scrollLeft < 4;
      next.disabled = track.scrollLeft > max - 4;
    }
    /* own easing animation: the browser's smooth scrolling is switched off in some browsers, and snap fights it */
    var anim = 0;
    function animateTo(to) {
      stopPhys(); track.style.setProperty('--ov', '0px');
      var max = track.scrollWidth - track.clientWidth, from = track.scrollLeft;
      to = clamp(to, 0, max);
      cancelAnimationFrame(anim);
      if (calm) { track.scrollLeft = to; track.style.scrollSnapType = ''; return; }
      var t0 = null, dur = 450;
      track.style.scrollSnapType = 'none';
      function tick(t) {
        if (t0 === null) t0 = t;
        var k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
        track.scrollLeft = from + (to - from) * e;
        if (k < 1) anim = requestAnimationFrame(tick); else track.style.scrollSnapType = '';
      }
      anim = requestAnimationFrame(tick);
    }
    function go(dx) { animateTo(track.scrollLeft + dx); }
    /* click and drag with a mouse (touch already scrolls natively). Physics: past either end the cards stretch with
       resistance and spring back; on release the row keeps gliding and slows down. x is the unbounded position. */
    var drag = null, moved = false, x = 0, vel = 0, phys = 0, samples = [], wheelTimer = 0;
    function maxLeft() { return Math.max(0, track.scrollWidth - track.clientWidth); }
    function setPos(v) {
      var m = maxLeft(), edge = clamp(v, 0, m);
      x = v;
      track.scrollLeft = edge;
      track.style.setProperty('--ov', (-(v - edge)).toFixed(1) + 'px');
    }
    function rubber(raw) { var m = maxLeft(); return raw < 0 ? raw * 0.45 : raw > m ? m + (raw - m) * 0.45 : raw; }
    function stopPhys() { cancelAnimationFrame(phys); phys = 0; }
    function release(v0) {
      stopPhys();
      var m = maxLeft(), last = null;
      vel = v0;
      if (calm) { setPos(clamp(x, 0, m)); return; }
      function tick(t) {
        if (last === null) last = t;
        var dt = Math.min(32, t - last) || 16; last = t;
        m = maxLeft();
        var edge = clamp(x, 0, m), d = x - edge;
        if (d !== 0) {                                   /* past an end: spring back, critically damped */
          vel += (-0.0004 * d - 0.04 * vel) * dt;
          x += vel * dt;
          if (Math.abs(d) < 0.4 && Math.abs(vel) < 0.01) { setPos(edge); phys = 0; return; }
        } else {                                         /* inside: friction, a long soft glide */
          x += vel * dt;
          vel *= Math.exp(-dt / 320);
          if (Math.abs(vel) < 0.015) { setPos(clamp(x, 0, m)); phys = 0; return; }
        }
        setPos(x);
        phys = requestAnimationFrame(tick);
      }
      phys = requestAnimationFrame(tick);
    }
    track.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      cancelAnimationFrame(anim); stopPhys();
      x = track.scrollLeft;
      drag = { x: e.clientX, left: x };
      samples = [{ t: performance.now(), x: e.clientX }];
      moved = false;
    });
    window.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var dx = e.clientX - drag.x;
      if (!moved && Math.abs(dx) < 5) return;
      if (!moved) { moved = true; track.classList.add('dragging'); }
      var now = performance.now();
      samples.push({ t: now, x: e.clientX });
      while (samples.length > 2 && now - samples[0].t > 90) samples.shift();
      setPos(calm ? clamp(drag.left - dx, 0, maxLeft()) : rubber(drag.left - dx));
    });
    function endDrag() {
      if (!drag) return;
      drag = null;
      if (!moved) return;
      track.classList.remove('dragging');
      var f = samples[0], l = samples[samples.length - 1], v = 0;
      if (l && f && l.t - f.t > 8 && performance.now() - l.t < 80) v = -(l.x - f.x) / (l.t - f.t);
      release(clamp(v, -4, 4));
    }
    window.addEventListener('pointerup', endDrag);
    window.addEventListener('pointercancel', endDrag);
    /* sideways trackpad / shift-wheel: stretch past the ends too, then spring back once the wheel stops */
    track.addEventListener('wheel', function (e) {
      if (calm || Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
      e.preventDefault();
      cancelAnimationFrame(anim); stopPhys();
      var m = maxLeft(), d = e.deltaX;
      if (x < 0 || x > m) d *= 0.45; else x = track.scrollLeft;
      setPos(x + d);
      clearTimeout(wheelTimer);
      wheelTimer = setTimeout(function () { release(0); }, 90);
    }, { passive: false });
    /* a drag must not count as a click on the card under the mouse */
    track.addEventListener('click', function (e) { if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; } }, true);
    track.addEventListener('dragstart', function (e) { e.preventDefault(); });
    prev.addEventListener('click', function () { go(-step()); });
    next.addEventListener('click', function () { go(step()); });
    track.addEventListener('scroll', update, { passive: true });
    window.addEventListener('resize', update);
    track.scrollLeft = 0;  /* always open on the first card (O-Week), never on a restored scroll position */
    update();
  });
})();

/* About us "Want to join us?": keep the line break after the first sentence only while that sentence fits on one line */
(function () {
  var p = document.querySelector('.subcomm-panel p'), first = p && p.querySelector('.first-sentence');
  if (!first) return;
  function check() {
    p.classList.remove('one-para');
    if (first.getClientRects().length > 1) p.classList.add('one-para');
  }
  check();
  window.addEventListener('resize', check);
  window.addEventListener('load', check);  /* web fonts change line widths; fonts.ready can resolve before they even start loading */
  if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', check);
})();

