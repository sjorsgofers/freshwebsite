/* Dansschool Fresh — ontwerpvoorstel v2 (lokale demo). Geen koppeling met de live site. */
(function () {
  var d = document, html = d.documentElement;
  html.classList.add('js');
  function $(s, r) { return (r || d).querySelector(s); }
  function $$(s, r) { return [].slice.call((r || d).querySelectorAll(s)); }

  /* ---------- Demomelding ---------- */
  var toast, toastTimer;
  function meld(kop, tekst) {
    if (!toast) { toast = d.createElement('div'); toast.className = 'toast'; toast.setAttribute('role', 'status'); d.body.appendChild(toast); }
    toast.innerHTML = '<b>' + kop + '</b>' + tekst;
    toast.classList.add('is-open');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('is-open'); }, 4200);
  }
  window.freshMeld = meld;
  d.addEventListener('click', function (e) {
    var a = e.target.closest('[data-demo]');
    if (a) { e.preventDefault(); meld('Demo', a.getAttribute('data-demo') || 'Dit onderdeel zit niet in het voorstel.'); }
  });
  d.addEventListener('submit', function (e) {
    if (e.target.closest('#fresh-rooster')) return;
    if (e.target.matches('form[data-demoform]')) { e.preventDefault(); meld('Demo', 'Dit is een ontwerpvoorstel: er is niets verstuurd.'); }
  });

  /* ---------- Kopbalk: verbergen bij omlaag scrollen, tonen bij omhoog ---------- */
  var kop = $('.kopbalk'), vorige = 0, bezig = false;
  if (kop) window.addEventListener('scroll', function () {
    if (bezig) return; bezig = true;
    requestAnimationFrame(function () {
      var y = window.scrollY;
      kop.classList.toggle('is-weg', y > 320 && y > vorige && !d.querySelector('.hoofdmenu li.is-open'));
      vorige = y; bezig = false;
    });
  }, { passive: true });

  /* ---------- Uitklapmenu (desktop) ---------- */
  $$('.hoofdmenu li.heeft-uitklap').forEach(function (li) {
    var knop = $('button', li), sluitTimer;
    function open(aan) { li.classList.toggle('is-open', aan); knop.setAttribute('aria-expanded', aan ? 'true' : 'false'); }
    knop.addEventListener('click', function () { open(!li.classList.contains('is-open')); });
    li.addEventListener('mouseenter', function () { clearTimeout(sluitTimer); open(true); });
    li.addEventListener('mouseleave', function () { sluitTimer = setTimeout(function () { open(false); }, 180); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') open(false); });
    d.addEventListener('click', function (e) { if (!li.contains(e.target)) open(false); });
  });

  /* ---------- Mobiel menu + zoeken ---------- */
  var mm = $('.mobielmenu'), zoek = $('.zoek');
  function laag(el, aan) {
    if (!el) return;
    el.classList.toggle('is-open', aan);
    html.style.overflow = aan ? 'hidden' : '';
    if (aan && el === zoek) setTimeout(function () { $('input', zoek).focus(); }, 60);
  }
  d.addEventListener('click', function (e) {
    if (e.target.closest('[data-open="menu"]')) { laag(mm, true); }
    else if (e.target.closest('[data-sluit="menu"]')) { laag(mm, false); }
    else if (e.target.closest('[data-open="zoek"]')) { laag(mm, false); laag(zoek, true); }
    else if (e.target.closest('[data-sluit="zoek"]')) { laag(zoek, false); }
  });
  d.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { laag(mm, false); laag(zoek, false); }
    if (e.key === '/' && !/input|textarea|select/i.test(e.target.tagName)) { e.preventDefault(); laag(zoek, true); }
  });

  /* Zoeken in pagina's en veelgestelde vragen */
  if (zoek && window.FRESH_ZOEK) {
    var veld = $('input', zoek), res = $('.zoekres', zoek), snel = $('.zoek-snel', zoek);
    function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
    veld.addEventListener('input', function () {
      var q = norm(veld.value.trim());
      if (q.length < 2) { res.innerHTML = ''; snel.hidden = false; return; }
      snel.hidden = true;
      var woorden = q.split(/\s+/);
      var treffers = window.FRESH_ZOEK.map(function (r) {
        var t = norm(r.t), k = norm(r.k || ''), o = norm(r.o || ''), score = 0;
        for (var i = 0; i < woorden.length; i++) {
          var w = woorden[i].length > 6 ? woorden[i].slice(0, 5) : woorden[i], s = 0;
          if (t.indexOf(w) > -1) s += 6; if (k.indexOf(w) > -1) s += 4; if (o.indexOf(w) > -1) s += 1;
          if (!s) return null; score += s;
        }
        return { r: r, s: score + (r.s === 'Pagina' ? 2 : 0) };
      }).filter(Boolean).sort(function (a, b) { return b.s - a.s; }).slice(0, 9);
      res.innerHTML = treffers.length ? treffers.map(function (x) {
        return '<a href="' + x.r.u + '"><em>' + x.r.s + '</em><b>' + x.r.t + '</b><span>' + (x.r.o || '') + '</span></a>';
      }).join('') : '<p class="zoekleeg">Niets gevonden voor “' + veld.value.replace(/</g, '&lt;') + '”. Stel je vraag gerust via de contactpagina.</p>';
    });
  }

  /* ---------- Inschuiven bij scrollen ---------- */
  var toon = $$('.toon');
  if ('IntersectionObserver' in window && toon.length) {
    var io = new IntersectionObserver(function (items) {
      items.forEach(function (it) { if (it.isIntersecting) { it.target.classList.add('is-zichtbaar'); io.unobserve(it.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    toon.forEach(function (el) { io.observe(el); });
  } else toon.forEach(function (el) { el.classList.add('is-zichtbaar'); });

  /* ---------- Docenten: hover, aanraken tijdens scrollen, popup ---------- */
  var kaarten = $$('.docent');
  if (kaarten.length) {
    var aanraak = false, smal = window.matchMedia('(max-width:767px)');
    function zet(k) { kaarten.forEach(function (x) { x.classList.toggle('fd-aan', x === k); }); }
    kaarten.forEach(function (k) {
      k.addEventListener('mouseenter', function () { if (!aanraak) zet(k); });
      k.addEventListener('mouseleave', function () { if (!aanraak) k.classList.remove('fd-aan'); });
      k.addEventListener('focusin', function () { zet(k); });
    });
    function midden() {
      var beste = null, afstand = 1e9;
      kaarten.forEach(function (k) {
        var r = k.getBoundingClientRect();
        if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
        var strook = k.parentNode.classList.contains('teamstrook');
        var a = strook ? Math.abs(r.left + r.width / 2 - innerWidth / 2) + Math.abs(r.top + r.height / 2 - innerHeight / 2) * 2
                       : Math.abs(r.top + r.height * 0.42 - innerHeight / 2);
        if (a < afstand) { afstand = a; beste = k; }
      });
      if (beste && afstand < innerHeight * 0.6) zet(beste);
    }
    var tik = false;
    function plan() { if (tik) return; tik = true; requestAnimationFrame(function () { tik = false; if (aanraak && smal.matches) midden(); }); }
    window.addEventListener('touchstart', function () { aanraak = true; plan(); }, { passive: true });
    window.addEventListener('scroll', plan, { passive: true });
    $$('.teamstrook').forEach(function (s) { s.addEventListener('scroll', plan, { passive: true }); });
    window.addEventListener('touchmove', function (e) {
      if (smal.matches) return;
      var t = e.touches[0], el = d.elementFromPoint(t.clientX, t.clientY), k = el && el.closest('.docent');
      if (k) zet(k);
    }, { passive: true });

    /* popup */
    var metBio = kaarten.filter(function (k) { return k.classList.contains('heeft-bio'); });
    var pop, huidig = -1, vorigFocus;
    function maakPop() {
      pop = d.createElement('div'); pop.className = 'fdp'; pop.hidden = true;
      pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-modal', 'true');
      pop.innerHTML = '<div class="fdp-doos"><button class="fdp-sluit" aria-label="Sluiten"></button><div class="fdp-beeld"></div>' +
        '<div class="fdp-tekst"><p class="fdp-functie"></p><h2 class="fdp-naam"></h2><div class="fdp-bio tekst"></div><a class="knop"></a>' +
        '<div class="fdp-nav"><button class="fdp-pijl" data-stap="-1">← Vorige</button><span class="fdp-tel"></span><button class="fdp-pijl" data-stap="1">Volgende →</button></div></div></div>';
      d.body.appendChild(pop);
      pop.addEventListener('click', function (e) {
        if (e.target === pop || e.target.closest('.fdp-sluit')) sluit();
        var p = e.target.closest('.fdp-pijl'); if (p) vul((huidig + +p.getAttribute('data-stap') + metBio.length) % metBio.length);
      });
      d.addEventListener('keydown', function (e) {
        if (pop.hidden) return;
        if (e.key === 'Escape') sluit();
        if (e.key === 'ArrowRight') vul((huidig + 1) % metBio.length);
        if (e.key === 'ArrowLeft') vul((huidig - 1 + metBio.length) % metBio.length);
      });
    }
    function vul(i) {
      huidig = i; var k = metBio[i];
      var foto = $('.fd-foto', k), sch = $('.fd-schaduw', k), voornaam = k.getAttribute('data-voornaam');
      $('.fdp-beeld', pop).innerHTML = '<img class="fdp-schaduw" alt="" src="' + sch.getAttribute('src') + '"><img alt="' + foto.alt + '" src="' + foto.getAttribute('src') + '">';
      $('.fdp-functie', pop).textContent = $('.fd-functie', k).textContent;
      $('.fdp-naam', pop).textContent = $('.fd-naam', k).textContent;
      $('.fdp-bio', pop).innerHTML = $('.fd-bio', k).innerHTML;
      var knop = $('.knop', pop);
      knop.textContent = 'Plan een proefles bij ' + voornaam;
      knop.href = (k.getAttribute('data-basis') || '') + 'proefles.html?docent=' + encodeURIComponent(voornaam.toLowerCase());
      $('.fdp-tel', pop).textContent = (i + 1) + ' / ' + metBio.length;
      pop.classList.remove('fdp-open'); void pop.offsetWidth; pop.classList.add('fdp-open');
    }
    function open(k) {
      if (!pop) maakPop();
      vorigFocus = d.activeElement; pop.hidden = false; html.style.overflow = 'hidden';
      vul(metBio.indexOf(k)); $('.fdp-sluit', pop).focus();
    }
    function sluit() { pop.classList.remove('fdp-open'); pop.hidden = true; html.style.overflow = ''; if (vorigFocus) vorigFocus.focus(); }
    metBio.forEach(function (k) {
      $$('.fd-podium,.fd-label', k).forEach(function (el) { el.addEventListener('click', function () { open(k); }); });
      $('.fd-podium', k).addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(k); } });
    });
  }

  /* ---------- Keuzehulp op de lessenpagina ---------- */
  var keuze = $('[data-keuze]');
  if (keuze) {
    var chips = $$('.chip', keuze), tegels = $$('.stijl[data-van]'), uit = $('.keuze-uitkomst', keuze);
    function kies(chip) {
      chips.forEach(function (c) { c.classList.toggle('is-aan', c === chip); c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); });
      var van = +chip.getAttribute('data-van'), tot = +chip.getAttribute('data-tot'), alle = chip.hasAttribute('data-alle'), namen = [];
      tegels.forEach(function (t) {
        var past = alle || (+t.getAttribute('data-van') <= tot && +t.getAttribute('data-tot') >= van);
        t.classList.toggle('is-uit', !past);
        if (past) namen.push(t.getAttribute('data-naam'));
        var a = t.getAttribute('data-href');
        t.setAttribute('href', a);
      });
      uit.innerHTML = alle ? 'Je ziet alle <b>' + namen.length + ' stijlen</b>.' :
        'Voor <b>' + chip.getAttribute('data-label') + '</b> hebben we <b>' + namen.length + (namen.length === 1 ? ' stijl' : ' stijlen') + '</b>: ' + namen.join(', ') + '.';
    }
    chips.forEach(function (c) { c.addEventListener('click', function () { kies(c); }); });
    var start = new URLSearchParams(location.search).get('leeftijd');
    var begin = start && chips.filter(function (c) { return c.getAttribute('data-sleutel') === start; })[0];
    if (begin) kies(begin);
  }

  /* ---------- Tariefkiezer ---------- */
  var tk = $('[data-tariefkiezer]');
  if (tk) {
    var uurChips = $$('.chip', tk), plannen = $$('.tarief[data-min]'), jong = $('#tk-jong'), tkUit = $('.keuze-uitkomst', tk), uren = null;
    function reken() {
      if (uren === null) return;
      var gekozen = null;
      plannen.forEach(function (p) {
        var kids = p.hasAttribute('data-kids');
        var past = uren >= +p.getAttribute('data-min') && uren <= +p.getAttribute('data-max') && (uren > 1 || kids === jong.checked);
        p.classList.toggle('is-gekozen', past);
        if (past) gekozen = p;
      });
      if (gekozen) tkUit.innerHTML = 'Bij <b>' + String(uren).replace('.', ',') + ' uur per week</b> hoort <b>' + $('h3', gekozen).textContent + '</b>: ' + gekozen.getAttribute('data-prijs') + ' per maand.';
      else tkUit.innerHTML = 'Dans je meer dan 6 uur per week? Dan betaal je <b>Gold**</b> (€61,-) plus <b>€5,- per maand</b> voor elk extra uur.';
    }
    uurChips.forEach(function (c) {
      c.addEventListener('click', function () {
        uurChips.forEach(function (x) { x.classList.toggle('is-aan', x === c); });
        uren = +c.getAttribute('data-uren'); reken();
      });
    });
    jong.addEventListener('change', reken);
  }

  /* ---------- Video in de opening: pas laden als de pagina klaar is, alleen waar het zin heeft ---------- */
  var hv = $('.hero-media video');
  if (hv) {
    var verb = navigator.connection || {};
    var smal = !window.matchMedia('(min-width:768px)').matches;
    var mag = !verb.saveData && !/(^|-)2g$/.test(verb.effectiveType || '');
    var rustig = window.matchMedia('(prefers-reduced-motion:reduce)').matches;
    if (mag) {
      var pauze = $('.hero-pauze'), zelfGestopt = false, geladen = false;
      var zet = function () { pauze.textContent = hv.paused ? 'Speel video' : 'Pauzeer video'; pauze.setAttribute('aria-pressed', hv.paused ? 'true' : 'false'); };
      var speel = function () { var q = hv.play(); if (q && q.catch) q.catch(function () {}); };
      var laad = function () {
        if (geladen) return; geladen = true;
        ['webm', 'mp4'].forEach(function (s) {
          var b = d.createElement('source'); b.src = hv.getAttribute('data-' + s).replace('hero.', smal ? 'hero-m.' : 'hero.'); b.type = s === 'webm' ? 'video/webm; codecs="av01.0.05M.08"' : 'video/mp4'; hv.appendChild(b);
        });
        hv.addEventListener('playing', function () { hv.classList.add('speelt'); pauze.hidden = false; }, { once: true });
        hv.addEventListener('play', zet); hv.addEventListener('pause', zet);
        hv.load();
        if ('IntersectionObserver' in window) new IntersectionObserver(function (it) {
          if (it[0].isIntersecting) { if (!zelfGestopt) speel(); } else hv.pause();
        }, { threshold: 0.15 }).observe(hv);
      };
      pauze.addEventListener('click', function () {
        if (!geladen) { laad(); speel(); return; }
        zelfGestopt = !hv.paused; if (hv.paused) speel(); else hv.pause();
      });
      if (rustig) { zelfGestopt = true; pauze.textContent = 'Speel video'; pauze.hidden = false; pauze.addEventListener('click', function () { zelfGestopt = false; }, { once: true }); }
      else {
        var start = function () { setTimeout(function () { laad(); speel(); }, 300); };
        if (d.readyState === 'complete') start(); else window.addEventListener('load', start);
      }
    }
  }

  /* ---------- Shows: beeldoverzicht dat openklapt ---------- */
  $$('.acc').forEach(function (acc) {
    var panelen = $$('.acc-paneel', acc), aanraking = false;
    function open(p) {
      panelen.forEach(function (x) { var aan = x === p; x.classList.toggle('is-open', aan); x.setAttribute('aria-expanded', aan ? 'true' : 'false'); });
    }
    acc.addEventListener('pointerdown', function (ev) { aanraking = ev.pointerType !== 'mouse'; }, true);
    panelen.forEach(function (p) {
      p.addEventListener('pointerenter', function (ev) { if (ev.pointerType === 'mouse') open(p); });
      p.addEventListener('focus', function () { if (!aanraking) open(p); });
      /* Aanraakscherm: de eerste tik klapt open, de tweede opent de show. */
      p.addEventListener('click', function (ev) {
        if (aanraking && !p.classList.contains('is-open')) { ev.preventDefault(); ev.stopPropagation(); open(p); }
      });
    });
    acc.addEventListener('pointerleave', function (ev) { if (ev.pointerType === 'mouse' && !acc.contains(d.activeElement)) open(null); });
    acc.addEventListener('focusout', function (ev) { if (!aanraking && !acc.contains(ev.relatedTarget) && !acc.matches(':hover')) open(null); });
    if (window.matchMedia('(max-width:767px)').matches) open(panelen[0]);

    /* Elke staande shownaam krijgt een eigen lettergrootte, zodat hij de hoogte van het paneel vult. */
    function pasNamen() {
      var smal = window.matchMedia('(max-width:767px)').matches;
      var maxLetter = acc.clientWidth * 0.35 / Math.max(1, panelen.length - 1) * 0.8;
      panelen.forEach(function (p) {
        var naam = $('.acc-staand', p), jaar = $('.acc-cijfer', p);
        if (!naam) return;
        if (smal) { naam.style.fontSize = ''; return; }
        naam.style.fontSize = '20px';
        var vak = (naam.firstElementChild || naam).getBoundingClientRect(), lengte = vak.height || 1;
        var ruimte = (jaar ? jaar.getBoundingClientRect().top : acc.getBoundingClientRect().bottom) - 22 - vak.top;
        naam.style.fontSize = Math.max(14, Math.min(maxLetter, 20 * ruimte / lengte)).toFixed(1) + 'px';
      });
    }
    pasNamen();
    window.addEventListener('resize', pasNamen);
    window.addEventListener('load', pasNamen);
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(pasNamen);
  });

  /* ---------- Showpagina: foto's groot bekijken ---------- */
  var fotos = $$('.galerij-foto');
  if (fotos.length) {
    var kijker = d.createElement('div'), nu = 0, terug = null;
    kijker.className = 'kijker'; kijker.hidden = true; kijker.setAttribute('role', 'dialog'); kijker.setAttribute('aria-label', 'Foto vergroot');
    kijker.innerHTML = '<img alt=""><button class="kijker-sluit" aria-label="Sluiten">×</button><button class="kijker-vorige" aria-label="Vorige foto">←</button><button class="kijker-volgende" aria-label="Volgende foto">→</button><span class="kijker-teller"></span>';
    d.body.appendChild(kijker);
    var toonFoto = function (i) {
      nu = (i + fotos.length) % fotos.length;
      $('img', kijker).src = fotos[nu].getAttribute('data-groot');
      $('.kijker-teller', kijker).textContent = (nu + 1) + ' / ' + fotos.length;
    };
    var sluitKijker = function () { kijker.hidden = true; html.style.overflow = ''; if (terug) terug.focus(); };
    fotos.forEach(function (f, i) {
      f.addEventListener('click', function () { terug = f; toonFoto(i); kijker.hidden = false; html.style.overflow = 'hidden'; $('.kijker-sluit', kijker).focus(); });
    });
    kijker.addEventListener('click', function (ev) {
      if (ev.target.closest('.kijker-vorige')) toonFoto(nu - 1);
      else if (ev.target.closest('.kijker-volgende')) toonFoto(nu + 1);
      else if (ev.target.tagName !== 'IMG') sluitKijker();
    });
    d.addEventListener('keydown', function (ev) {
      if (kijker.hidden) return;
      if (ev.key === 'Escape') sluitKijker();
      else if (ev.key === 'ArrowLeft') toonFoto(nu - 1);
      else if (ev.key === 'ArrowRight') toonFoto(nu + 1);
    });
  }

  /* ---------- YouTube: pas laden na een klik ---------- */
  $$('.yt[data-yt], .yt[data-drive]').forEach(function (k) {
    k.addEventListener('click', function () {
      if (k.classList.contains('speelt')) return;
      var f = d.createElement('iframe');
      f.src = k.getAttribute('data-drive') ? 'https://drive.google.com/file/d/' + k.getAttribute('data-drive') + '/preview'
        : 'https://www.youtube-nocookie.com/embed/' + k.getAttribute('data-yt') + '?autoplay=1&rel=0&playsinline=1';
      f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true; f.title = k.getAttribute('aria-label') || 'Video';
      k.classList.add('speelt'); k.appendChild(f);
    });
  });

  /* ---------- Catalogus met losse dansen: een speler boven het raster ---------- */
  var dansspeler = $('.dansspeler');
  if (dansspeler) {
    var dansbeeld = $('.dansspeler-beeld', dansspeler);
    $$('.dans[data-yt]').forEach(function (k) {
      k.addEventListener('click', function () {
        var id = k.getAttribute('data-yt'), dl = k.getAttribute('data-download');
        $$('.dans.is-actief').forEach(function (a) { a.classList.remove('is-actief'); });
        k.classList.add('is-actief');
        $('[data-danstitel]', dansspeler).textContent = k.getAttribute('data-titel');
        $('[data-dansyt]', dansspeler).href = 'https://youtu.be/' + id;
        var l = $('[data-dansdl]', dansspeler);
        if (dl) { l.href = dl; l.hidden = false; } else { l.hidden = true; }
        var f = d.createElement('iframe');
        f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0&playsinline=1';
        f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true; f.title = k.getAttribute('data-titel');
        dansbeeld.innerHTML = ''; dansbeeld.appendChild(f);
        dansspeler.hidden = false;
        dansspeler.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
      });
    });
  }

  /* ---------- Veelgestelde vragen: direct naar de vraag uit de zoekresultaten ---------- */
  if (location.hash && location.hash.indexOf('#vraag-') === 0) {
    var v = d.getElementById(location.hash.slice(1));
    if (v && v.tagName === 'DETAILS') { v.open = true; setTimeout(function () { v.scrollIntoView({ block: 'center' }); }, 80); }
  }
})();
