/* =====================================================================
   La Crêperie Roulante — script partagé par toutes les pages
   Chargé en defer : le DOM est prêt quand il s'exécute.
   Chaque bloc vérifie que ses éléments existent avant de s'activer.
   ===================================================================== */
(function () {
  'use strict';

  var reduit = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, ctx) { return (ctx || document).querySelector(s); };
  var $$ = function (s, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(s)); };

  /* ---------------------------------------------------------------
     Défilement doux Lenis : desktop uniquement, hors mouvement réduit
     (le tactile a déjà son inertie native)
  --------------------------------------------------------------- */
  var lenis = null;
  if (window.Lenis && window.matchMedia('(min-width: 768px)').matches && !reduit) {
    lenis = new Lenis({
      duration: 1.2,
      easing: function (t) { return Math.min(1, 1.001 - Math.pow(2, -10 * t)); }
    });
    var raf = function (time) { lenis.raf(time); requestAnimationFrame(raf); };
    requestAnimationFrame(raf);
  }

  /* Ancres de la page : défilement doux sous la nav fixe, puis focus sur la cible */
  function hauteurNav() {
    var nav = $('#nav');
    return nav ? nav.getBoundingClientRect().height + 16 : 0;
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a || !lenis) return;
    var href = a.getAttribute('href');
    var id = null;
    if (href === '#') id = '';
    else if (href.charAt(0) === '#') id = href.slice(1);
    else if (href.indexOf('#') > 0 && a.pathname === location.pathname) id = href.split('#')[1];
    if (id === null) return;
    e.preventDefault();
    if (id === '') { lenis.scrollTo(0); history.pushState(null, '', location.pathname); return; }
    var cible = document.getElementById(id);
    if (!cible) return;
    lenis.scrollTo(cible, { offset: -hauteurNav() });
    history.pushState(null, '', '#' + id);
    if (!cible.hasAttribute('tabindex')) cible.setAttribute('tabindex', '-1');
    cible.focus({ preventScroll: true });
  });

  /* ---------------------------------------------------------------
     Navigation : ombre au défilement, menu mobile
  --------------------------------------------------------------- */
  var nav = $('#nav');
  var burger = $('#hamburger');
  var liens = $('#navLinks');
  if (nav) {
    var majNav = function () { nav.classList.toggle('scrolled', window.scrollY > 20); };
    window.addEventListener('scroll', majNav, { passive: true });
    majNav();
  }
  if (burger && liens) {
    var fermerMenu = function () {
      liens.classList.remove('open');
      burger.classList.remove('open');
      burger.setAttribute('aria-expanded', 'false');
      burger.setAttribute('aria-label', 'Ouvrir le menu');
    };
    burger.addEventListener('click', function () {
      var ouvert = liens.classList.toggle('open');
      burger.classList.toggle('open', ouvert);
      burger.setAttribute('aria-expanded', ouvert ? 'true' : 'false');
      burger.setAttribute('aria-label', ouvert ? 'Fermer le menu' : 'Ouvrir le menu');
    });
    $$('a', liens).forEach(function (a) { a.addEventListener('click', fermerMenu); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && liens.classList.contains('open')) { fermerMenu(); burger.focus(); }
    });
  }

  /* Menu mobile : fermeture au tap en dehors, focus sur le premier lien à l'ouverture */
  if (burger && liens) {
    document.addEventListener('click', function (e) {
      if (!liens.classList.contains('open')) return;
      if (liens.contains(e.target) || burger.contains(e.target)) return;
      liens.classList.remove('open'); burger.classList.remove('open');
      burger.setAttribute('aria-expanded', 'false'); burger.setAttribute('aria-label', burger.getAttribute('aria-label') === 'Close the menu' ? 'Open the menu' : 'Ouvrir le menu');
    });
    burger.addEventListener('click', function () {
      if (liens.classList.contains('open')) {
        var premier = $('a, button', liens);
        if (premier) setTimeout(function () { premier.focus({ preventScroll: true }); }, 360);
      }
    });
  }

  /* Calculateur : boutons − et +, et valeur lue par les lecteurs d'écran */
  var unites = { adults: ['adulte', 'adultes'], kids: ['enfant', 'enfants'], km: ['km', 'km'] };
  $$('.pas').forEach(function (b) {
    b.addEventListener('click', function () {
      var input = document.getElementById(b.getAttribute('data-cible'));
      if (!input) return;
      var pas = parseFloat(b.getAttribute('data-pas'));
      var v = Math.min(parseFloat(input.max), Math.max(parseFloat(input.min), parseFloat(input.value) + pas));
      input.value = v;
      input.dispatchEvent(new Event('input', { bubbles: true }));
    });
  });
  Object.keys(unites).forEach(function (id) {
    var input = document.getElementById(id);
    if (!input) return;
    var maj = function () { var v = parseInt(input.value, 10); input.setAttribute('aria-valuetext', v + ' ' + unites[id][v > 1 ? 1 : 0]); };
    input.addEventListener('input', maj); maj();
  });

  /* Barre d'appel masquée quand le formulaire de devis est à l'écran ou en cours de saisie */
  var devis = document.getElementById('devis');
  if (devis && 'IntersectionObserver' in window) {
    var visible = false, saisie = false;
    var majBarre = function () { document.body.classList.toggle('barre-cachee', visible || saisie); };
    new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; majBarre(); }, { threshold: 0.15 }).observe(devis);
    devis.addEventListener('focusin', function () { saisie = true; majBarre(); });
    devis.addEventListener('focusout', function () { saisie = false; majBarre(); });
  }

  /* Listes déroulantes du menu (Événements, Zones) */
  var groupes = $$('.nav-groupe');
  var fermerGroupes = function (sauf) {
    groupes.forEach(function (g) {
      if (g === sauf) return;
      g.classList.remove('ouvert');
      var b = $('.nav-deroule', g);
      if (b) b.setAttribute('aria-expanded', 'false');
    });
  };
  groupes.forEach(function (g) {
    var b = $('.nav-deroule', g);
    if (!b) return;
    b.addEventListener('click', function (e) {
      e.stopPropagation();
      var ouvert = !g.classList.contains('ouvert');
      fermerGroupes(g);
      g.classList.toggle('ouvert', ouvert);
      b.setAttribute('aria-expanded', ouvert ? 'true' : 'false');
    });
  });
  document.addEventListener('click', function (e) {
    if (!e.target.closest || !e.target.closest('.nav-groupe')) fermerGroupes();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var ouvert = $('.nav-groupe.ouvert');
    if (ouvert) { fermerGroupes(); var b = $('.nav-deroule', ouvert); if (b) b.focus(); }
  });

  /* ---------------------------------------------------------------
     Apparitions : hero en cascade, sections au défilement
  --------------------------------------------------------------- */
  var montrerHero = function () { $$('.hero-anim').forEach(function (el) { el.classList.add('visible'); }); };
  requestAnimationFrame(function () { requestAnimationFrame(montrerHero); });
  setTimeout(montrerHero, 300);   /* filet si les frames sont suspendues (onglet en arrière-plan) */

  var aReveler = $$('.scroll-reveal');
  if (reduit || !('IntersectionObserver' in window)) {
    aReveler.forEach(function (el) { el.classList.add('visible'); });
  } else {
    var obsReveal = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add('visible'); obsReveal.unobserve(e.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -50px 0px' });
    aReveler.forEach(function (el) { obsReveal.observe(el); });

    /* Rattrapage par position : tout ce qui est au-dessus du bas de l'écran est révélé,
       même si l'observateur n'a rien rapporté (saut d'ancre, onglet en arrière-plan).
       Cadencé à l'horloge, pas au rAF, pour ne pas dépendre des frames. */
    var dernierRattrapage = 0;
    var rattraper = function () {
      var maintenant = Date.now();
      if (maintenant - dernierRattrapage < 200) return;
      dernierRattrapage = maintenant;
      aReveler.forEach(function (el) {
        if (!el.classList.contains('visible') && el.getBoundingClientRect().top < window.innerHeight) {
          el.classList.add('visible');
          obsReveal.unobserve(el);
        }
      });
    };
    window.addEventListener('scroll', rattraper, { passive: true });
    window.addEventListener('hashchange', function () { dernierRattrapage = 0; rattraper(); });
    setTimeout(rattraper, 1500);
  }

  /* ---------------------------------------------------------------
     Compteurs du bandeau : la vraie valeur est écrite dans le HTML,
     l'animation repart de zéro seulement si elle peut se jouer
  --------------------------------------------------------------- */
  var compteurs = $$('.stat-counter[data-target]');
  if (compteurs.length && !reduit && 'IntersectionObserver' in window) {
    var ecrire = function (el, v) {
      el.textContent = el.dataset.decimal === '1' ? (v / 10).toFixed(1).replace('.', ',') : String(Math.round(v));
    };
    compteurs.forEach(function (el) { ecrire(el, 0); });
    var demarrer = function (el) {
      if (el.dataset.parti) return;
      el.dataset.parti = '1';
      obsCompteur.unobserve(el);
      var cible = parseInt(el.dataset.target, 10), duree = 2400, debut = performance.now();
      var tick = function (now) {
        var p = Math.min((now - debut) / duree, 1);
        ecrire(el, (1 - Math.pow(1 - p, 3)) * cible);
        if (p < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
      /* filet : la valeur finale est reposée même si les frames ne viennent pas */
      setTimeout(function () { ecrire(el, cible); }, duree + 300);
    };
    var obsCompteur = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) demarrer(e.target); });
    }, { threshold: 0.35 });
    compteurs.forEach(function (el) { obsCompteur.observe(el); });
    /* même rattrapage par position que pour les apparitions */
    var verifCompteurs = setInterval(function () {
      var restants = compteurs.filter(function (el) { return !el.dataset.parti; });
      if (!restants.length) { clearInterval(verifCompteurs); return; }
      restants.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.top < window.innerHeight && r.bottom > 0) demarrer(el);
      });
    }, 500);
  }

  /* ---------------------------------------------------------------
     Avis en colonnes : chaque colonne est dupliquée pour boucler,
     les copies sont masquées aux lecteurs d'écran
  --------------------------------------------------------------- */
  $$('.temoignage-col-inner').forEach(function (col) {
    var originaux = Array.prototype.slice.call(col.children);
    var visible = col.parentElement.clientHeight || 680;   /* hauteur de la fenêtre des avis */
    var copier = function (carte) {
      var copie = carte.cloneNode(true);
      copie.setAttribute('aria-hidden', 'true');
      col.appendChild(copie);
    };
    /* Une moitié de piste doit couvrir la hauteur visible de la colonne,
       sinon un vide apparaît en bas juste avant que la boucle reparte */
    var tours = 1;
    var hauteurSerie = col.scrollHeight || originaux.length * 260;
    while (hauteurSerie * tours < visible && tours < 6) { originaux.forEach(copier); tours++; }
    /* Puis la piste est doublée : -50 % ramène pile au début */
    Array.prototype.slice.call(col.children).forEach(copier);
    /* Même vitesse de défilement, quel que soit le nombre de répétitions */
    var duree = parseFloat(col.style.getPropertyValue('--duration')) || 26;
    col.style.setProperty('--duration', duree * tours + 's');
  });

  /* Boutons pause des contenus qui défilent seuls (WCAG 2.2.2) */
  $$('.defile-pause').forEach(function (btn) {
    var zone = document.getElementById(btn.getAttribute('aria-controls'));
    if (!zone) return;
    var libelle = btn.querySelector('span');
    var texte = libelle ? libelle.textContent : '';
    btn.addEventListener('click', function () {
      var pause = btn.getAttribute('aria-pressed') !== 'true';
      btn.setAttribute('aria-pressed', pause ? 'true' : 'false');
      zone.classList.toggle('est-en-pause', pause);
      if (libelle) libelle.textContent = pause ? texte.replace('Mettre en pause', 'Reprendre') : texte;
    });
  });

  /* Galerie : les images défilent par transform, le chargement différé natif
     ne les rattrape pas toujours ; on les charge à l'approche de la section */
  var galerie = $('#galerie-defile');
  if (galerie && 'IntersectionObserver' in window) {
    var obsGalerie = new IntersectionObserver(function (entries) {
      if (!entries[0].isIntersecting) return;
      $$('img[loading="lazy"]', galerie).forEach(function (img) { img.loading = 'eager'; });
      obsGalerie.disconnect();
    }, { rootMargin: '600px 0px' });
    obsGalerie.observe(galerie);
  }

  /* ---------------------------------------------------------------
     Halo qui suit le curseur sur certains boutons
  --------------------------------------------------------------- */
  $$('.btn-hover-glow').forEach(function (btn) {
    if (btn.querySelector('.glow-spot')) return;
    var spot = document.createElement('span');
    spot.className = 'glow-spot';
    spot.setAttribute('aria-hidden', 'true');
    btn.appendChild(spot);
    btn.addEventListener('mousemove', function (e) {
      var r = btn.getBoundingClientRect();
      spot.style.left = (e.clientX - r.left) + 'px';
      spot.style.top = (e.clientY - r.top) + 'px';
    });
  });

  /* ---------------------------------------------------------------
     Carrousel Qualité : défilement automatique (sauf mouvement réduit),
     arrêt au survol, au focus clavier et par le bouton pause
  --------------------------------------------------------------- */
  $$('.commit-carousel').forEach(function (car) {
    var slides = $$('.commit-slide', car);
    var points = $$('.commit-dot', car);
    var btnPause = $('.commit-pause', car);
    if (!slides.length) return;
    var courant = 0, minuterie = null, arretVoulu = reduit, survol = false;
    var DELAI = 6500;

    function aller(i) {
      slides[courant].classList.remove('active');
      slides[courant].setAttribute('aria-hidden', 'true');
      if (points[courant]) { points[courant].classList.remove('active'); points[courant].removeAttribute('aria-current'); }
      courant = (i + slides.length) % slides.length;
      slides[courant].classList.add('active');
      slides[courant].removeAttribute('aria-hidden');
      if (points[courant]) { points[courant].classList.add('active'); points[courant].setAttribute('aria-current', 'true'); }
    }
    function stop() { if (minuterie) { clearInterval(minuterie); minuterie = null; } }
    function lancer() {
      stop();
      if (arretVoulu || survol) return;
      minuterie = setInterval(function () { aller(courant + 1); }, DELAI);
    }
    function majBoutonPause() {
      if (!btnPause) return;
      btnPause.classList.toggle('en-pause', arretVoulu);
      btnPause.setAttribute('aria-label', arretVoulu ? 'Reprendre le défilement automatique' : 'Mettre en pause le défilement automatique');
    }

    slides.forEach(function (s, i) { if (i) s.setAttribute('aria-hidden', 'true'); });
    aller(0);
    majBoutonPause();

    var prec = $('.commit-prev', car), suiv = $('.commit-next', car);
    if (prec) prec.addEventListener('click', function () { aller(courant - 1); lancer(); });
    if (suiv) suiv.addEventListener('click', function () { aller(courant + 1); lancer(); });
    points.forEach(function (p, i) { p.addEventListener('click', function () { aller(i); lancer(); }); });
    if (btnPause) btnPause.addEventListener('click', function () { arretVoulu = !arretVoulu; majBoutonPause(); lancer(); });

    car.addEventListener('mouseenter', function () { survol = true; stop(); });
    car.addEventListener('mouseleave', function () { survol = false; lancer(); });
    car.addEventListener('focusin', function () { survol = true; stop(); });
    car.addEventListener('focusout', function (e) { if (!car.contains(e.relatedTarget)) { survol = false; lancer(); } });

    lancer();
  });

  /* ---------------------------------------------------------------
     FAQ en accordéon
  --------------------------------------------------------------- */
  $$('.faq-item').forEach(function (item) {
    var btn = $('.faq-q', item);
    if (!btn) return;
    btn.addEventListener('click', function () {
      var ouvert = item.classList.toggle('open');
      btn.setAttribute('aria-expanded', ouvert ? 'true' : 'false');
    });
  });

  /* ---------------------------------------------------------------
     Formulaire de devis (Web3Forms)
  --------------------------------------------------------------- */
  var form = $('#devisForm');
  if (form) {
    var champs = $$('input, select, textarea', form).filter(function (c) {
      return c.type !== 'hidden' && c.name !== 'botcheck';
    });
    var valide = function (c) {
      if (!c.required) return true;
      var v = c.value.trim();
      if (!v) return false;
      if (c.type === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v)) return false;
      if (c.type === 'tel' && v.replace(/[^0-9]/g, '').length < 8) return false;
      if (c.type === 'number') { var n = parseInt(v, 10); if (isNaN(n) || n < 10) return false;   /* pas de maximum d'invités */ }
      if (c.minLength > 0 && v.length < c.minLength) return false;
      return true;
    };
    var marquer = function (c, ok) {
      var groupe = c.closest('.form-group');
      if (groupe) groupe.classList.toggle('invalid', !ok);
      if (ok) c.removeAttribute('aria-invalid'); else c.setAttribute('aria-invalid', 'true');
    };
    champs.forEach(function (c) {
      c.addEventListener('input', function () {
        if (c.getAttribute('aria-invalid') === 'true' && valide(c)) marquer(c, true);
      });
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var premier = null;
      champs.forEach(function (c) {
        var ok = valide(c);
        marquer(c, ok);
        if (!ok && !premier) premier = c;
      });
      if (premier) { premier.focus(); return; }
      var envoi = form.querySelector('[type="submit"]');
      if (envoi) envoi.disabled = true;
      var donnees = {};
      new FormData(form).forEach(function (v, k) { donnees[k] = v; });
      fetch('https://api.web3forms.com/submit', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify(donnees)
      }).then(function (r) { return r.json(); }).then(function (d) {
        if (d.success) { window.location.href = 'merci.html'; return; }
        if (envoi) envoi.disabled = false;
        alert('Une erreur est survenue. Merci de m\'appeler au 06 14 36 03 27.');
      }).catch(function () {
        if (envoi) envoi.disabled = false;
        alert('Erreur de connexion. Merci de m\'appeler au 06 14 36 03 27.');
      });
    });
  }

  /* ---------------------------------------------------------------
     Page Menu : onglets des formules (motif ARIA « tabs »)
  --------------------------------------------------------------- */
  var onglets = $$('.tab[role="tab"]');
  if (onglets.length) {
    var activer = function (tab, focus) {
      onglets.forEach(function (t) {
        var actif = t === tab;
        t.classList.toggle('active', actif);
        t.setAttribute('aria-selected', actif ? 'true' : 'false');
        t.setAttribute('tabindex', actif ? '0' : '-1');
        var panneau = document.getElementById(t.getAttribute('aria-controls'));
        if (panneau) { panneau.classList.toggle('active', actif); panneau.hidden = !actif; }
      });
      if (focus) tab.focus();
    };
    onglets.forEach(function (tab, i) {
      tab.addEventListener('click', function () { activer(tab, false); });
      tab.addEventListener('keydown', function (e) {
        var j = null;
        if (e.key === 'ArrowRight') j = (i + 1) % onglets.length;
        if (e.key === 'ArrowLeft') j = (i - 1 + onglets.length) % onglets.length;
        if (e.key === 'Home') j = 0;
        if (e.key === 'End') j = onglets.length - 1;
        if (j !== null) { e.preventDefault(); activer(onglets[j], true); }
      });
    });
    activer(onglets.filter(function (t) { return t.classList.contains('active'); })[0] || onglets[0], false);

    /* Arrivée par un lien vers une formule (menu.html#formule-gourmand) : on ouvre son onglet */
    var demande = location.hash ? document.getElementById(location.hash.slice(1)) : null;
    var ongletDemande = demande && onglets.filter(function (t) { return t.getAttribute('aria-controls') === demande.id; })[0];
    if (ongletDemande) {
      activer(ongletDemande, false);
      var zoneOnglets = $('.menu-tabs');
      /* Après le chargement complet : avant, Lenis ne connaît pas encore la hauteur réelle de la page */
      var allerAuxOnglets = function () {
        if (lenis) lenis.resize();
        /* saut instantané : html a scroll-behavior: smooth ; Lenis se recale sur le défilement natif */
        window.scrollTo({ top: zoneOnglets.getBoundingClientRect().top + window.scrollY - hauteurNav(), behavior: 'instant' });
      };
      if (document.readyState === 'complete') setTimeout(allerAuxOnglets, 60);
      else window.addEventListener('load', function () { setTimeout(allerAuxOnglets, 60); });
    }
  }

  /* ---------------------------------------------------------------
     Page Menu : calculateur d'estimation
  --------------------------------------------------------------- */
  var calc = $('.calc-card');
  if (calc) {
    var boutons = $$('.calc-formules button', calc);
    var adultes = $('#adults'), enfants = $('#kids'), km = $('#km'), vaisselle = $('#optVaisselle');
    var barnum = $('#optBarnum'), mangeDebout = $('#optMange'), tabouret = $('#optTabouret');
    var murs = $('#optMurs'), guirlandes = $('#optGuirlandes'), housses = $('#optHousses');
    var PRIX_KM = 0.75, PRIX_VAISSELLE = 2, PRIX_BARNUM = 50, PRIX_MANGE_DEBOUT = 7, PRIX_TABOURET = 2;
    var PRIX_MURS = 10, PRIX_GUIRLANDES = 10, PRIX_HOUSSE = 2;
    var actif = boutons.filter(function (b) { return b.classList.contains('active'); })[0] || boutons[0];
    var etat = {
      prixAdulte: parseFloat(actif.dataset.price),
      prixEnfant: parseFloat(actif.dataset.child),
      libelle: 'Menu ' + actif.textContent.trim().split(' ')[0]
    };
    var quantite = function (input) {
      if (!input) return 0;
      var n = parseInt(input.value, 10);
      return isNaN(n) || n < 0 ? 0 : Math.min(n, parseInt(input.max, 10) || n);
    };
    var euros = function (n) {
      return n.toLocaleString('fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' €';
    };
    var piste = function (input) {
      var min = parseFloat(input.min), max = parseFloat(input.max), v = parseFloat(input.value);
      input.style.setProperty('--p', ((v - min) / (max - min)) * 100 + '%');
    };
    var ecrireTexte = function (id, t) { var el = document.getElementById(id); if (el) el.textContent = t; };
    var recalculer = function () {
      var nA = parseInt(adultes.value, 10), nE = parseInt(enfants.value, 10), nKm = parseInt(km.value, 10);
      var nB = barnum && barnum.checked ? 1 : 0, nM = quantite(mangeDebout), nT = quantite(tabouret);
      /* les murs vont avec le barnum, les housses avec les mange-debout */
      if (murs) { murs.disabled = !nB; if (!nB) murs.checked = false; }
      if (guirlandes) { guirlandes.disabled = !nB; if (!nB) guirlandes.checked = false; }
      if (housses) { housses.disabled = !nM; if (!nM) housses.checked = false; }
      var nMurs = murs && murs.checked ? 1 : 0, nG = guirlandes && guirlandes.checked ? 1 : 0;
      var nH = housses && housses.checked ? nM : 0;
      var total = nA * etat.prixAdulte + nE * etat.prixEnfant
        + (vaisselle.checked ? (nA + nE) * PRIX_VAISSELLE : 0)
        + nB * PRIX_BARNUM + nM * PRIX_MANGE_DEBOUT + nT * PRIX_TABOURET
        + nMurs * PRIX_MURS + nG * PRIX_GUIRLANDES + nH * PRIX_HOUSSE
        + nKm * PRIX_KM;
      ecrireTexte('total', euros(total));
      var details = [etat.libelle, nA + ' adulte' + (nA > 1 ? 's' : '')];
      if (nE > 0) details.push(nE + ' enfant' + (nE > 1 ? 's' : ''));
      if (vaisselle.checked) details.push('vaisselle');
      if (nB > 0) details.push('barnum');
      if (nMurs > 0) details.push('murs du barnum');
      if (nG > 0) details.push('guirlande');
      if (nM > 0) details.push(nM + ' mange-debout');
      if (nH > 0) details.push(nH + ' housse' + (nH > 1 ? 's' : ''));
      if (nT > 0) details.push(nT + ' tabouret' + (nT > 1 ? 's' : ''));
      if (nKm > 0) details.push(nKm + ' km A.');
      ecrireTexte('totalDetail', details.join(' · '));
      ecrireTexte('adultsVal', nA); ecrireTexte('adultsValBig', nA);
      ecrireTexte('kidsVal', nE); ecrireTexte('kidsValBig', nE);
      ecrireTexte('kmVal', nKm); ecrireTexte('kmValBig', nKm + ' km');
      [adultes, enfants, km].forEach(piste);
    };
    boutons.forEach(function (b) {
      b.addEventListener('click', function () {
        boutons.forEach(function (x) {
          x.classList.toggle('active', x === b);
          x.setAttribute('aria-pressed', x === b ? 'true' : 'false');
        });
        etat.prixAdulte = parseFloat(b.dataset.price);
        etat.prixEnfant = parseFloat(b.dataset.child);
        etat.libelle = 'Menu ' + b.textContent.trim().split(' ')[0];
        recalculer();
      });
    });
    [adultes, enfants, km, vaisselle, barnum, mangeDebout, tabouret, murs, guirlandes, housses].forEach(function (el) {
      if (!el) return;
      el.addEventListener('input', recalculer);
      el.addEventListener('change', recalculer);
    });
    recalculer();
  }

  /* ---------------------------------------------------------------
     Page Mon histoire : visionneuse du diplôme et du prix
  --------------------------------------------------------------- */
  var lb = $('#credLightbox');
  if (lb) {
    var lbImg = $('img', lb), lbFermer = $('.cred-lightbox-close', lb), declencheur = null;
    var ouvrirLb = function (carte) {
      var img = $('img', carte);
      lbImg.src = img.currentSrc || img.src;
      lbImg.alt = img.alt;
      declencheur = carte;
      lb.classList.add('open');
      lb.removeAttribute('aria-hidden');
      document.body.style.overflow = 'hidden';
      if (lenis) lenis.stop();
      lbFermer.focus();
    };
    var fermerLb = function () {
      lb.classList.remove('open');
      lb.setAttribute('aria-hidden', 'true');
      document.body.style.overflow = '';
      if (lenis) lenis.start();
      setTimeout(function () { lbImg.removeAttribute('src'); }, 50);
      if (declencheur) declencheur.focus();
    };
    $$('.cred-card').forEach(function (carte) {
      carte.addEventListener('click', function () { ouvrirLb(carte); });
      carte.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); ouvrirLb(carte); }
      });
    });
    lb.addEventListener('click', function (e) { if (e.target === lb) fermerLb(); });
    lbFermer.addEventListener('click', fermerLb);
    document.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('open')) return;
      if (e.key === 'Escape') fermerLb();
      if (e.key === 'Tab') { e.preventDefault(); lbFermer.focus(); }   /* le focus reste dans la visionneuse */
    });
  }

  /* Vidéo de la crêpe flambée : lecture muette quand elle est à l'écran,
     sauf mouvement réduit, mode économie de données ou pause demandée par le visiteur */
  var video = $('.flambee video');
  if (video && 'IntersectionObserver' in window
      && !window.matchMedia('(prefers-reduced-motion: reduce)').matches
      && !(navigator.connection && navigator.connection.saveData)) {
    var pauseAuto = false, arreteeParVisiteur = false;
    video.addEventListener('pause', function () { if (!pauseAuto) arreteeParVisiteur = true; pauseAuto = false; });
    video.addEventListener('play', function () { arreteeParVisiteur = false; });
    new IntersectionObserver(function (entrees) {
      entrees.forEach(function (e) {
        if (e.isIntersecting && !arreteeParVisiteur && video.paused) {
          var lecture = video.play();
          if (lecture && lecture.catch) lecture.catch(function () {});
        } else if (!e.isIntersecting && !video.paused) {
          pauseAuto = true;
          video.pause();
        }
      });
    }, { threshold: 0.5 }).observe(video);
  }

  /* Son de la vidéo : elle démarre muette, le visiteur choisit d'activer le son */
  var boutonSon = $('.flambee-son');
  if (video && boutonSon) {
    var libelleSon = boutonSon.querySelector('span');
    var majSon = function () {
      boutonSon.classList.toggle('son-actif', !video.muted);
      if (libelleSon) libelleSon.textContent = video.muted ? 'Activer le son' : 'Couper le son';
    };
    boutonSon.addEventListener('click', function () {
      video.muted = !video.muted;
      if (!video.muted && video.paused) {
        var lecture = video.play();
        if (lecture && lecture.catch) lecture.catch(function () {});
      }
      majSon();
    });
    video.addEventListener('volumechange', majSon);
    majSon();
  }

  /* ---------------------------------------------------------------
     Umami : événements. Rien qui identifie le visiteur, tout est décrit
     dans politique-de-confidentialite.html (à tenir à jour).
     Sans Umami (bloqueur, tests en local), le site fonctionne pareil.
  --------------------------------------------------------------- */
  var suivi = function (nom, donnees, essai) {
    if (window.umami && typeof window.umami.track === 'function') {
      try { window.umami.track(nom, donnees || {}); } catch (e) {}
    } else if ((essai || 0) < 10) {
      /* le script d'Umami arrive après celui-ci : on patiente un peu */
      setTimeout(function () { suivi(nom, donnees, (essai || 0) + 1); }, 1000);
    }
  };
  /* Un clic qui fait quitter la page (appel, autre page) coupe la requête
     d'umami.track en route : l'envoi est confié au navigateur (sendBeacon),
     qui le termine même après le départ. Même méthode que sur perrinmaconnerie.fr. */
  var suiviDepart = function (nom, donnees) {
    var parti = false;
    try {
      var balise = document.querySelector('script[data-website-id]');
      var origine = location.origin, ref = document.referrer || '';
      var domaines = ((balise && balise.getAttribute('data-domains')) || '').split(',').map(function (d) { return d.trim(); });
      if (ref === origine || ref.indexOf(origine + '/') === 0) ref = ref.slice(origine.length);
      /* mêmes garde-fous que le script d'Umami : script chargé, bon domaine, pas de désactivation manuelle */
      if (window.umami && balise && navigator.sendBeacon && domaines.indexOf(location.hostname) > -1
          && !localStorage.getItem('umami.disabled')) {
        parti = navigator.sendBeacon(
          (balise.getAttribute('data-host-url') || 'https://gateway.umami.is').replace(/\/$/, '') + '/api/send',
          JSON.stringify({ type: 'event', payload: {
            website: balise.getAttribute('data-website-id'), hostname: location.hostname,
            screen: screen.width + 'x' + screen.height, language: navigator.language,
            title: document.title, url: location.href, referrer: ref, name: nom, data: donnees || {}
          } }));
      }
    } catch (e) {}
    if (!parti) suivi(nom, donnees);
  };
  /* D'où part le clic : la barre mobile et le hero ne disent pas la même chose */
  var emplacement = function (el) {
    var zones = [['.barre-appel', 'barre-mobile'], ['#navLinks', 'menu'], ['.nav', 'en-tete'], ['.hero', 'hero'],
                 ['.menu-hero', 'en-tete-menu'], ['.calc-card', 'calculateur'], ['.how', 'etapes'],
                 ['.devis', 'bloc-devis'], ['.faq', 'faq'], ['footer', 'pied-de-page']];
    for (var i = 0; i < zones.length; i++) {
      try { if (el.closest(zones[i][0])) return zones[i][1]; } catch (e) {}
    }
    return 'autre';
  };

  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    var href = a.getAttribute('href') || '';
    if (a.hash === '#devis') {
      suiviDepart('clic-devis', { emplacement: emplacement(a), bouton: (a.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 32) });
    } else if (href.indexOf('tel:') === 0) {
      suiviDepart('appel-telephone', { emplacement: emplacement(a) });
    } else if (/facebook\.com|instagram\.com/.test(href)) {
      suiviDepart('reseau-social', { reseau: href.indexOf('instagram') > -1 ? 'instagram' : 'facebook', emplacement: emplacement(a) });
    }
  }, true);

  /* Visite engagée : une seule page vue compte comme un rebond, même lue en entier.
     Cet événement dit le contraire : moitié de la page parcourue ou 30 secondes sur place.
     Le compteur ne démarre qu'à l'affichage réel (pas pendant un préchargement). */
  var demarrerEngagement = function () {
    var engage = false;
    var auDefilement = function () {
      var h = document.documentElement.scrollHeight - window.innerHeight;
      if (h > 0 && window.scrollY / h >= 0.5) marquer('defilement-50');
    };
    var marquer = function (cause) {
      if (engage) return;
      engage = true;
      suivi('visite-engagee', { declencheur: cause });
      window.removeEventListener('scroll', auDefilement);
    };
    window.addEventListener('scroll', auDefilement, { passive: true });
    setTimeout(function () { marquer('30-secondes'); }, 30000);
  };
  if (document.prerendering) document.addEventListener('prerenderingchange', demarrerEngagement, { once: true });
  else demarrerEngagement();

  /* Calculateur utilisé : envoyé une fois, 3 secondes après le dernier réglage
     (ou au départ de la page), avec le menu, le nombre d'invités et les options */
  var calculateur = $('.calc-card');
  if (calculateur) {
    var calculEnvoye = false, calculMinuteur = null;
    var valeur = function (id) { var el = document.getElementById(id); return el ? parseInt(el.value, 10) || 0 : 0; };
    var coche = function (id) { var el = document.getElementById(id); return !!(el && el.checked); };
    var envoyerCalcul = function (depart) {
      if (calculEnvoye) return;
      calculEnvoye = true;
      clearTimeout(calculMinuteur);
      var bouton = $('.calc-formules button.active');
      var options = [];
      if (coche('optVaisselle')) options.push('vaisselle');
      if (coche('optBarnum')) options.push('barnum');
      if (coche('optMurs')) options.push('murs');
      if (coche('optGuirlandes')) options.push('guirlande');
      if (valeur('optMange') > 0) options.push(valeur('optMange') + ' mange-debout');
      if (coche('optHousses')) options.push('housses');
      if (valeur('optTabouret') > 0) options.push(valeur('optTabouret') + ' tabourets');
      (depart ? suiviDepart : suivi)('calculateur-utilise', {
        menu: bouton ? bouton.textContent.trim().split(' ')[0] : '-',
        invites: valeur('adults') + valeur('kids'),
        options: options.length ? options.join(', ') : 'aucune',
        km: valeur('km')
      });
    };
    var planifier = function () {
      if (calculEnvoye) return;
      clearTimeout(calculMinuteur);
      calculMinuteur = setTimeout(function () { envoyerCalcul(false); }, 3000);
    };
    calculateur.addEventListener('input', planifier);
    calculateur.addEventListener('change', planifier);
    calculateur.addEventListener('click', function (e) { if (e.target.closest('.calc-formules button')) planifier(); });
    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState === 'hidden' && calculMinuteur && !calculEnvoye) envoyerCalcul(true);
    });
  }

  /* Carte Google : chargée au clic, jamais avant */
  $$('.carte-google-cadre').forEach(function (cadre) {
    var bouton = $('button', cadre);
    if (!bouton) return;
    bouton.addEventListener('click', function () {
      var f = document.createElement('iframe');
      f.src = cadre.getAttribute('data-carte');
      f.title = cadre.getAttribute('data-titre');
      f.setAttribute('allowfullscreen', '');
      f.tabIndex = 0;
      cadre.replaceChildren(f);
      f.focus({ preventScroll: true });
    });
  });

  /* Année du pied de page */
  $$('.annee').forEach(function (el) { el.textContent = new Date().getFullYear(); });
  var annee = document.getElementById('year');
  if (annee) annee.textContent = new Date().getFullYear();
})();
