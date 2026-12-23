/* Trouver mon terrain : recherche et aperçu */
(function(){
  var FN = 'https://nmoigruxnhsidrhqtzid.supabase.co/functions/v1/stripe-webhook';
  var $ = function(i){ return document.getElementById(i); }, esc = function(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
  var fmt = function(n){ return Math.round(n).toLocaleString('fr-FR').replace(/\u202f/g, ' '); };
  var fPlan, fSat, fCad, contour = null, last = null, com = null, inp = $('tt-com'), sug = $('tt-sug'), tmr, map, layer;
  var q = new URLSearchParams(location.search);
  inp.addEventListener('input', function(){
    com = null; clearTimeout(tmr); var v = inp.value.trim(); if (v.length < 2){ sug.hidden = true; return; }
    tmr = setTimeout(function(){
      fetch('https://geo.api.gouv.fr/communes?nom=' + encodeURIComponent(v) + '&fields=code,nom,codeDepartement&boost=population&limit=8').then(function(r){ return r.json(); }).then(function(l){
        sug.innerHTML = l.map(function(c){ return '<li data-c="' + c.code + '" data-n="' + esc(c.nom) + '">' + esc(c.nom) + ' <small>(' + esc(c.codeDepartement) + ')</small></li>'; }).join(''); sug.hidden = !l.length;
      }).catch(function(){});
    }, 180);
  });
  sug.addEventListener('click', function(e){ var li = e.target.closest('li'); if (!li) return; com = { code: li.dataset.c, nom: li.dataset.n }; inp.value = li.dataset.n; sug.hidden = true; });
  document.addEventListener('click', function(e){ if (!e.target.closest('.tt-c')) sug.hidden = true; });
  $('tt-f').addEventListener('submit', function(e){
    e.preventDefault(); $('tt-err').textContent = '';
    if (!com){ $('tt-err').textContent = 'Choisissez une commune dans la liste.'; return; }
    var s1 = +$('tt-min').value, s2 = +$('tt-max').value;
    if (!s1 || !s2 || s2 <= s1){ $('tt-err').textContent = 'Indiquez la surface minimum et maximum que vous recherchez (le maximum doit être plus grand que le minimum).'; return; }
    var b = this.querySelector('button[type=submit]'); b.disabled = true; b.textContent = 'Recherche…';
    last = { insee: com.code, nom: com.nom, rayon: $('tt-r').value, smin: $('tt-min').value, smax: $('tt-max').value, type: $('tt-t').value };
    fetch(FN + '?terrains=apercu', { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: (window.TU_CONFIG || {}).supabaseKey || '' }, body: JSON.stringify(last) })
      .then(function(r){ return r.json(); }).then(show).catch(function(){ $('tt-err').textContent = 'La recherche n\'a pas abouti. Réessayez dans un instant.'; })
      .then(function(){ b.disabled = false; b.textContent = 'Rechercher'; if (auto){ auto = false; unlock(offreAuto); } });
  });
  function show(j){
    full = null; selection = false; $('tt-lock-t').textContent = 'Débloquez les 10 meilleurs terrains de votre recherche'; $('tt-head').after($('tt-lock')); $('tt-veil').hidden = false; $('tt-acces').textContent = ''; $('tt-flt').hidden = true; $('tt-lock').hidden = false; $('tt-h3').textContent = 'Aperçu de la liste'; $('tt-dls').hidden = true; $('tt-inclus').hidden = true;
    var res = $('tt-res'), vide = $('tt-vide'); res.hidden = true; vide.hidden = true;
    if (!j || !j.ok){ $('tt-err').textContent = 'La recherche n\'a pas abouti. Réessayez dans un instant.'; return; }
    if (!j.couvert || !j.total){ vide.hidden = false; vide.innerHTML = (function(){ var n = '<b>' + esc(com.nom) + '</b>', r = Number(last && last.rayon) > 0; if (j.statut === 'aucun' && !r) return n + ' : aucun terrain disponible en zone constructible n\'est recensé dans la commune. Élargissez le rayon pour voir les terrains des communes voisines.'; if (j.statut === 'sans_zonage' && !r) return n + ' : la commune n\'a pas de plan d\'urbanisme publié en ligne (règlement national d\'urbanisme ou carte communale), les terrains ne peuvent donc pas y être listés. Élargissez le rayon pour voir les communes voisines, ou <a href="/#recherche">vérifiez un terrain précis</a> avec son rapport.'; if (j.couvert) return 'Aucun terrain ne correspond à ces critères. Élargissez le rayon ou la surface.'; return n + ' : les terrains de cette commune ne sont pas disponibles. Élargissez le rayon pour voir les communes voisines.'; })(); return; }
    res.hidden = false;
    $('tt-tot').textContent = fmt(j.total); $('tt-lock-s').textContent = 'Sélectionnés pour vous parmi les ' + fmt(j.total) + ' terrains trouvés : ceux qui correspondent le mieux à votre surface, en commençant par les terrains sans contrainte majeure.'; $('tt-lbl').textContent = j.total > 1 ? 'terrains constructibles trouvés' : 'terrain constructible trouvé';
    var nl = j.communes.reduce(function(a, c){ return a + c.libres; }, 0), nd = j.total - nl;
    $('tt-sub').textContent = fmt(nl) + ' terrain' + (nl > 1 ? 's' : '') + ' nu' + (nl > 1 ? 's' : '') + ' et ' + fmt(nd) + ' terrain' + (nd > 1 ? 's' : '') + ' bâti' + (nd > 1 ? 's' : '') + ' divisible' + (nd > 1 ? 's' : '') + ' · ' + j.communes.length + ' commune' + (j.communes.length > 1 ? 's' : '');
    $('tt-com-l').innerHTML = j.communes.sort(function(a, b){ return (b.libres + b.divisibles) - (a.libres + a.divisibles); }).map(function(c){ return '<li><span>' + esc(c.nom) + (c.km ? ' <small>· ' + c.km + ' km</small>' : '') + '</span><b>' + fmt(c.libres + c.divisibles) + '</b></li>'; }).join('');
    $('tt-ex').innerHTML = j.exemples.map(function(x){ return '<tr><td><span class="tt-blur"></span><span class="tt-com">' + esc(x.commune) + '</span></td><td>' + fmt(x.surface) + ' m²</td><td>' + esc(x.zone) + '</td><td>' + (x.statut === 'libre' ? 'Terrain nu' : 'Divisible · ' + fmt(x.libre) + ' m² libres') + '</td><td><span class="tt-blur"></span></td><td><span class="tt-blur"></span></td></tr>'; }).join('') + '<tr><td colspan="6" style="color:var(--muet)">… et ' + fmt(Math.max(0, j.total - j.exemples.length)) + ' autres terrains</td></tr>';
    if (!map){
      map = L.map('tt-map', { scrollWheelZoom: true, wheelPxPerZoomLevel: 90, zoomSnap: 0.25, zoomDelta: 0.5 });
      var W = 'https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&STYLE=normal&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&LAYER=';
      fPlan = L.tileLayer(W + 'GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2&FORMAT=image/png', { maxZoom: 19, attribution: '© IGN' });
      fSat = L.layerGroup([L.tileLayer(W + 'ORTHOIMAGERY.ORTHOPHOTOS&FORMAT=image/jpeg', { maxZoom: 19, attribution: '© IGN' }), L.tileLayer(W + 'GEOGRAPHICALNAMES.NAMES&FORMAT=image/png', { maxZoom: 19, maxNativeZoom: 18 })]);
      fCad = L.tileLayer.wms('https://data.geopf.fr/wms-r/wms', { layers: 'CADASTRALPARCELS.PARCELLAIRE_EXPRESS', format: 'image/png', transparent: true, version: '1.3.0', minZoom: 15, maxZoom: 19, opacity: .9 });
      fPlan.addTo(map);
      var Ctl = L.Control.extend({ options: { position: 'topright' }, onAdd: function(){
        var d = L.DomUtil.create('div', 'tt-fond');
        d.innerHTML = '<div class="tt-seg"><button type="button" data-f="plan" class="on">Plan</button><button type="button" data-f="sat">Satellite</button></div><button type="button" class="tt-cad" data-f="cad"><span></span>Cadastre</button>';
        L.DomEvent.disableClickPropagation(d); L.DomEvent.disableScrollPropagation(d);
        d.addEventListener('click', function(e){ var b = e.target.closest('button'); if (!b) return; var f = b.dataset.f;
          if (f === 'cad'){ if (map.hasLayer(fCad)) map.removeLayer(fCad); else fCad.addTo(map); }
          else fond(f === 'sat'); majFond(); });
        return d; } });
      new Ctl().addTo(map);
    }
    fond(false); if (map.hasLayer(fCad)) map.removeLayer(fCad); majFond(); if (contour){ contour.remove(); contour = null; }
    map.setMaxZoom(13);
    if (layer) layer.remove(); layer = L.layerGroup().addTo(map);
    j.points.forEach(function(p){ L.circle(p, { radius: 450, stroke: false, fillColor: '#A3462C', fillOpacity: .28 }).addTo(layer); });
    var bb = L.latLngBounds(j.points); if (bb.isValid()) map.fitBounds(bb.pad(.15), { maxZoom: 12 }); else map.setView(j.centre, 12);
    setTimeout(function(){ map.invalidateSize(); }, 50);
    res.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  var selection = false, full = null, auto = false, paye = null, offreAuto = null, cleUrl = null, rapAuto = null, pack = false;
  function token(){ var A = window.TUAuth; return (A && A.client) ? A.client.auth.getSession().then(function(r){ return r.data.session ? r.data.session.access_token : null; }) : Promise.resolve(null); }
  token.em = function(){ var A = window.TUAuth; return A ? A.user().then(function(u){ return u ? u.email : ''; }) : Promise.resolve(''); };
  function note(t){ var n = document.querySelector('.tt-note'); n.textContent = t; n.style.color = '#F6EEE9'; n.style.fontSize = '15px'; n.style.fontWeight = '600'; }
  function urlRetour(extra){ return '/trouver-mon-terrain.html?c=' + last.insee + '&n=' + encodeURIComponent(last.nom) + '&r=' + last.rayon + '&min=' + (last.smin || '') + '&max=' + (last.smax || '') + '&t=' + last.type + (extra || ''); }
  function appel(op, corps, tk){
    return fetch(FN + '?terrains=' + op, { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: (window.TU_CONFIG || {}).supabaseKey || '', Authorization: 'Bearer ' + tk }, body: JSON.stringify(corps) })
      .then(function(r){ return r.json().then(function(j){ return { s: r.status, j: j }; }, function(){ return { s: r.status, j: {} }; }); });
  }
  function occupe(on, bt){ [].forEach.call(document.querySelectorAll('.tt-offre button'), function(x){ x.disabled = on; }); if (bt) bt.dataset.t = bt.dataset.t || bt.textContent, bt.textContent = on ? 'Un instant…' : bt.dataset.t; }
  function cleLue(){ try { return localStorage.getItem('tu_tcle_' + last.insee) || localStorage.getItem('tu_tcle') || null; } catch (e) { return null; } }
  function cleGarde(k){ try { localStorage.setItem('tu_tcle_' + last.insee, k); localStorage.setItem('tu_tcle', k); } catch (e) {} }
  function unlock(offre, bt){
    if (!last) return;
    occupe(true, bt);
    token().then(function(tk){
      var corps = Object.assign({}, last); if (paye) corps.paye = paye; var k = cleUrl || cleLue(); if (k) corps.cle = k;
      return appel('liste', corps, tk || '').then(function(x){
        if (x.s === 402){
          if (paye){ paye = null; return note('Votre paiement est en cours de validation. Patientez quelques secondes puis cliquez de nouveau.'); }
          if (!offre){ $('tt-lock').scrollIntoView({ behavior: 'smooth', block: 'center' }); return; }
          var src = null; try { src = JSON.parse(localStorage.getItem('tu_src') || 'null'); } catch (e) {}
          return appel('paiement', Object.assign({ offre: offre, src: src }, last), tk || '').then(function(y){
            if (y.j && y.j.url){ location.href = y.j.url; return new Promise(function(){}); }
            note('Le paiement n\'a pas pu démarrer. Réessayez dans un instant.');
          });
        }
        if (!x.j || !x.j.ok) return note('La liste n\'a pas pu être chargée. Réessayez dans un instant.');
        if (x.j.cle) cleGarde(x.j.cle);
        if (paye || cleUrl){ paye = null; try { history.replaceState(null, '', urlRetour()); } catch (e) {} }
        pack = !!x.j.pack; selection = !!x.j.selection;
        showFull(x.j.liste || [], x.j.acces_jusqu);
        if (rapAuto){ var ri = full.findIndex(function(r){ return r.idu === rapAuto; }); rapAuto = null; if (ri >= 0) lancerRapport(ri); }
      });
    }).catch(function(){ note('La liste n\'a pas pu être chargée. Réessayez dans un instant.'); })
      .then(function(){ occupe(false, bt); });
  }
  function lancerRapport(i){
    var r = full[i], A = window.TUAuth; if (!r || !A) return;
    A.user().then(function(u){
      if (!u){ location.href = '/connexion.html?redirect=' + encodeURIComponent(urlRetour('&liste=1&rapport=' + r.idu)); return; }
      return A.account().then(function(c){
        if (!c || !(c.illimite || c.total > 0)){ alert('Aucun rapport disponible sur ce compte. Connectez-vous avec l\'adresse e-mail utilisée pour le paiement.'); return; }
        if (!confirm('Lancer votre rapport d\'urbanisme sur le terrain ' + r.commune + ' · section ' + r.section + ' · n° ' + r.numero + ' ?')) return;
        return A.generate({ insee: r.idu.slice(0, 5), commune: r.commune, section: r.section, numero: r.numero });
      });
    });
  }
  function fond(sat){ var a = sat ? fSat : fPlan, b = sat ? fPlan : fSat; if (map.hasLayer(b)) map.removeLayer(b); if (!map.hasLayer(a)) a.addTo(map); if (map.hasLayer(fCad)) fCad.bringToFront(); }
  function majFond(){ var d = document.querySelector('.tt-fond'); if (!d) return; var sat = map.hasLayer(fSat);
    d.querySelector('[data-f=plan]').classList.toggle('on', !sat); d.querySelector('[data-f=sat]').classList.toggle('on', sat); d.querySelector('.tt-cad').classList.toggle('on', map.hasLayer(fCad)); }
  function ref(r){ return r.section + ' ' + r.numero; }
  function rapport(r){ return '/?commune=' + r.idu.slice(0, 5) + '&section=' + encodeURIComponent(r.section) + '&numero=' + encodeURIComponent(r.numero) + '#recherche'; }
  function feuInfo(r){
    if (!r.feu) return null; var m = [];
    if (r.rivage) m.push('bande des 100 m du rivage'); if (r.erc) m.push('espace remarquable du PADDUC');
    if (r.esa) m.push('terre agricole stratégique du PADDUC'); if (r.ppr) m.push('plan de prévention des risques'); if (r.pente != null && r.pente >= 25) m.push('pente ≈ ' + r.pente + ' %');
    return { c: r.feu, t: r.feu === 'vert' ? 'Aucune contrainte majeure repérée' : (r.feu === 'rouge' ? 'Contrainte forte : ' : 'À vérifier : ') + m.join(', ') };
  }
  function feuHtml(r){ var f = feuInfo(r); return f ? '<div class="tt-feu tt-feu-' + f.c + '"><i></i>' + esc(f.t) + '</div>' : ''; }
  function valeur(r){
    if (!r.prix_m2) return null; var m2 = r.statut === 'libre' ? r.surface : r.surface_libre;
    return { m2: r.prix_m2, total: m2 && m2 <= 5000 ? Math.round(r.prix_m2 * m2 / 1000) * 1000 : null };
  }
  function valeurHtml(r){
    var v = valeur(r); if (!v) return '<span class="tt-part">Pas assez de ventes</span>';
    return (v.total ? '<b>≈ ' + fmt(v.total) + ' €</b><br>' : '') + '<span class="tt-part">' + fmt(v.m2) + ' €/m² ' + (r.prix_src === 'commune' ? 'dans la commune' : 'dans le secteur') + '</span>';
  }
  function proprio(r){
    if (r.pm_nom) return '<b>' + esc(r.pm_nom) + '</b>' + (r.pm_siren ? '<div class="tt-acts"><button type="button" class="tt-b tt-b2 tt-bleu tt-soc" data-siren="' + esc(r.pm_siren) + '">Contacter la société</button></div><div class="tt-socinfo" hidden></div>' : '');
    return '<span class="tt-part">Particulier</span><div class="tt-acts"><button type="button" class="tt-b tt-b2 tt-fc">Identifier le propriétaire<small>sur France Cadastre</small></button></div>';
  }
  function showFull(l, fin){
    full = l; sel = null;
    $('tt-veil').hidden = true; $('tt-lock').hidden = !selection; if (selection){ $('tt-lock-t').textContent = 'Débloquez 10 nouveaux terrains'; $('tt-lock-s').textContent = 'Chaque achat vous donne 10 nouveaux terrains, jamais les mêmes. Changez de commune, de rayon ou de surface si vous le souhaitez.'; document.querySelector('.tt-src').after($('tt-lock')); } $('tt-dls').hidden = false; $('tt-inclus').hidden = !pack; $('tt-flt').hidden = false;
    var cs = {}; l.forEach(function(r){ cs[r.commune] = 1; });
    $('f-com').innerHTML = '<option value="">Toutes les communes</option>' + Object.keys(cs).sort().map(function(c){ return '<option>' + esc(c) + '</option>'; }).join('');
    if (layer) layer.remove(); layer = L.layerGroup().addTo(map); map.setMaxZoom(19);
    mk = []; l.forEach(function(r, i){ mk.push(L.circleMarker([r.lat, r.lon], { radius: 6, weight: 1.5, color: '#fff', fillColor: r.statut === 'libre' ? '#A3462C' : '#C98B2B', fillOpacity: .95 })
      .bindPopup('<b>' + esc(r.commune) + ' · ' + esc(ref(r)) + '</b><br>' + fmt(r.surface) + ' m² · ' + esc(r.zone) + (feuInfo(r) ? '<br><span class="tt-feu tt-feu-' + r.feu + '"><i></i>' + esc(feuInfo(r).t) + '</span>' : '') + (valeur(r) && valeur(r).total ? '<br>Valeur estimée ≈ ' + fmt(valeur(r).total) + ' €' : '') + '<br>' + (r.pm_nom ? esc(r.pm_nom) : 'Particulier') + '<br><a href="' + rapport(r) + '" target="_blank" rel="noopener">Rapport d\'urbanisme · 14,90 €</a>').on('click', function(){ choisir(i, true); }).addTo(layer)); });
    var bb = L.latLngBounds(l.map(function(r){ return [r.lat, r.lon]; })); if (bb.isValid()) map.fitBounds(bb.pad(.1));
    $('tt-acces').innerHTML = selection ? 'Accès à vie · <a href="/mes-terrains.html">Ouvrir mon espace de suivi</a>' : ''; render();
    $('tt-h3').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  var vue = [];
  function render(){
    if (!full) return;
    var tri = $('f-tri').value, fc = $('f-com').value, ft = $('f-typ').value, fp = $('f-pro').value;
    var ff = $('f-feu').value, smin = +$('f-min').value || 0, smax = +$('f-max').value || 0;
    vue = full.map(function(r, i){ return i; }).filter(function(i){ var r = full[i];
      return (!fc || r.commune === fc) && (!ff || (ff === 'v' ? r.feu === 'vert' : r.feu !== 'rouge')) && (!ft || r.statut === ft) && (!fp || (fp === 'soc' ? !!r.pm_nom : !r.pm_nom)) && (!smin || r.surface >= smin) && (!smax || r.surface <= smax); });
    vue.sort(function(x, y){ var a = full[x], b = full[y];
      if (tri === 'sd') return b.surface - a.surface; if (tri === 'pa' || tri === 'pd'){ var va = (valeur(a) || {}).total || 0, vb = (valeur(b) || {}).total || 0; if (!va !== !vb) return va ? -1 : 1; return tri === 'pa' ? va - vb : vb - va; } if (tri === 'ld') return (b.surface_libre || b.surface) - (a.surface_libre || a.surface);
      if (tri === 'co') return a.commune.localeCompare(b.commune) || a.surface - b.surface; return a.surface - b.surface; });
    $('tt-h3').textContent = (selection ? 'Vos terrains · ' : 'Liste complète · ') + fmt(vue.length) + ' terrain' + (vue.length > 1 ? 's' : '');
    $('tt-ex').innerHTML = vue.map(function(i){ var r = full[i];
      return '<tr class="tt-row" data-i="' + i + '"><td data-l="Terrain"><b class="tt-ref">' + esc(ref(r)) + '</b><span class="tt-com">' + esc(r.commune) + '</span><div class="tt-acts"><button type="button" class="tt-b tt-vert tt-loc">Voir sur la carte</button>' + (pack ? '<button type="button" class="tt-b tt-or tt-rap">Choisir ce terrain pour mon rapport</button>' : '<a class="tt-b" href="' + rapport(r) + '" target="_blank" rel="noopener">Rapport d\'urbanisme · 14,90 €</a>') + '</div></td><td data-l="Surface">' + fmt(r.surface) + ' m²</td><td data-l="Zone">' + esc(r.zone) + '</td><td data-l="Type">' + (r.statut === 'libre' ? 'Terrain nu' : 'Divisible · ' + fmt(r.surface_libre) + ' m² libres') + feuHtml(r) + '</td><td data-l="Valeur estimée">' + valeurHtml(r) + '</td><td data-l="Propriétaire">' + proprio(r) + '</td></tr>';
    }).join('') || '<tr><td colspan="6">Aucun terrain avec ces critères.</td></tr>';
    var on = {}; vue.forEach(function(i){ on[i] = 1; });
    mk.forEach(function(m, i){ if (on[i]) { if (!layer.hasLayer(m)) layer.addLayer(m); } else layer.removeLayer(m); });
  }
  ['f-tri', 'f-com', 'f-typ', 'f-pro', 'f-feu'].forEach(function(id){ $(id).addEventListener('change', render); });
  ['f-min', 'f-max'].forEach(function(id){ $(id).addEventListener('input', function(){ clearTimeout(this._t); this._t = setTimeout(render, 300); }); });
  var mk = [], sel = null;
  function choisir(i, carte){
    var m = mk[i], r = full && full[i]; if (!m || !r) return;
    if (sel) sel.setStyle({ radius: 6, color: '#fff', weight: 1.5 });
    sel = m; m.setStyle({ radius: 11, color: '#2A1D17', weight: 3 }); m.bringToFront();
    var prev = document.querySelector('tr.tt-on'); if (prev) prev.classList.remove('tt-on');
    var tr = document.querySelector('tr.tt-row[data-i="' + i + '"]');
    if (tr){ tr.classList.add('tt-on'); tr.classList.remove('tt-flash'); void tr.offsetWidth; tr.classList.add('tt-flash'); }
    fond(true); if (!map.hasLayer(fCad)) fCad.addTo(map); majFond();
    if (carte){
      if (map.getZoom() < 17) map.flyTo(m.getLatLng(), 18, { duration: .6 });
      if (tr) setTimeout(function(){ tr.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, 250);
    } else {
      $('tt-map').scrollIntoView({ behavior: 'smooth', block: 'center' });
      map.flyTo(m.getLatLng(), 18, { duration: .8 }); setTimeout(function(){ m.openPopup(); }, 850);
    }
    var sc = r.section.length < 2 ? '0' + r.section : r.section, nu = ('000' + r.numero).slice(-4);
    if (contour){ contour.remove(); contour = null; }
    fetch('https://apicarto.ign.fr/api/cadastre/parcelle?code_insee=' + r.idu.slice(0, 5) + '&section=' + sc + '&numero=' + nu).then(function(x){ return x.json(); }).then(function(g){
      if (!g || !g.features || !g.features.length || sel !== m) return;
      contour = L.geoJSON(g, { interactive: false, style: { color: '#FFD84D', weight: 4, fillColor: '#FFD84D', fillOpacity: .12 } }).addTo(map);
    }).catch(function(){});
  }
  $('tt-ex').addEventListener('click', function(e){
    var tr = e.target.closest('tr.tt-row');
    if (tr && mk.length && !e.target.closest('a') && !e.target.closest('.tt-rap') && !e.target.closest('.tt-fc') && !e.target.closest('.tt-soc') && !e.target.closest('.tt-socinfo')){ choisir(+tr.dataset.i, false); return; }
    var rp = e.target.closest('.tt-rap'); if (rp){ var tr0 = rp.closest('tr.tt-row'); if (tr0) lancerRapport(+tr0.dataset.i); return; }
    var so = e.target.closest('.tt-soc');
    if (so){ var box = so.parentNode.nextElementSibling; if (!box.hidden){ box.hidden = true; return; } box.hidden = false; box.innerHTML = 'Recherche…';
      fetch('https://recherche-entreprises.api.gouv.fr/search?q=' + so.dataset.siren + '&page=1&per_page=1').then(function(x){ return x.json(); }).then(function(j){
        var e2 = j && j.results && j.results[0]; if (!e2){ box.innerHTML = 'Société introuvable.'; return; }
        var sg = e2.siege || {}, ds = (e2.dirigeants || []).slice(0, 3).map(function(d){ return esc(d.denomination || ((d.prenoms || '').split(' ')[0] + ' ' + (d.nom || '')).trim()) + (d.qualite ? ' <span class="tt-part">(' + esc(d.qualite) + ')</span>' : ''); });
        box.innerHTML = '<b>Siège</b><br>' + esc(sg.adresse || sg.geo_adresse || '') + (ds.length ? '<br><b>Dirigeant' + (ds.length > 1 ? 's' : '') + '</b><br>' + ds.join('<br>') : '') + (e2.etat_administratif === 'F' ? '<br><span class="tt-part">Société fermée</span>' : '') + '<br><a href="https://annuaire-entreprises.data.gouv.fr/entreprise/' + esc(so.dataset.siren) + '" target="_blank" rel="noopener">Fiche complète · SIREN ' + esc(so.dataset.siren) + '</a>';
      }).catch(function(){ box.innerHTML = '<a href="https://annuaire-entreprises.data.gouv.fr/entreprise/' + esc(so.dataset.siren) + '" target="_blank" rel="noopener">Voir la fiche de la société</a>'; });
      return; }
    var a = e.target.closest('.tt-fc'); if (!a) return;
    var tr = a.closest('tr.tt-row'), r = full && tr ? full[+tr.dataset.i] : null; if (!r) return;
    var slug = r.commune.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
    window.open('https://france-cadastre.fr/cadastre/' + slug + '&id=' + encodeURIComponent(r.idu), '_blank', 'noopener');
  });
  function lignesExport(){
    return vue.map(function(i){ var r = full[i]; return r; });
  }
  $('tt-dl').addEventListener('click', function(){
    if (!full) return;
    var c = function(v){ v = String(v == null ? '' : v); return '"' + v.replace(/"/g, '""') + '"'; };
    var rows = [['Commune', 'Section', 'Numéro', 'Surface m²', 'Surface libre m²', 'Type', 'Zone', 'Contraintes', 'Valeur estimée €', 'Prix €/m² du secteur', 'Propriétaire (société)', 'SIREN', 'Latitude', 'Longitude', 'Rapport d\'urbanisme (14,90 €)']].concat(vue.map(function(i){ var r = full[i];
      return [r.commune, r.section, r.numero, r.surface, r.surface_libre, r.statut === 'libre' ? 'Terrain nu' : 'Divisible', r.zone, feuInfo(r) ? feuInfo(r).t : '', (valeur(r) || {}).total || '', r.prix_m2 || '', r.pm_nom || 'Particulier', r.pm_siren || '', r.lat, r.lon, 'https://terrenurbanisme.com' + rapport(r)];
    }));
    var blob = new Blob(['\ufeff' + rows.map(function(x){ return x.map(c).join(';'); }).join('\r\n')], { type: 'text/csv;charset=utf-8' });
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'terrains-' + (last ? last.nom : 'liste').toLowerCase().replace(/[^a-z0-9]+/g, '-') + '.csv'; document.body.appendChild(a); a.click(); a.remove();
  });
  function charger(src){ return new Promise(function(ok, ko){ var sc = document.createElement('script'); sc.src = src; sc.onload = ok; sc.onerror = ko; document.head.appendChild(sc); }); }
  $('tt-pdf').addEventListener('click', function(){
    if (!full) return; var bt = this; bt.disabled = true; var t0 = bt.textContent; bt.textContent = 'Préparation…';
    (window.jspdf ? Promise.resolve() : charger('/assets/vendor/jspdf.umd.min.js').then(function(){ return charger('/assets/vendor/jspdf.autotable.min.js'); })).then(function(){
      var P = function(x){ return String(x == null ? '' : x).replace(/≈\s*/g, 'env. ').replace(/²/g, '2').replace(/[\u202f\u00a0]/g, ' ').replace(/[’]/g, "'").replace(/[^\x00-\xff€·…]/g, ''); };
      var doc = new window.jspdf.jsPDF({ orientation: 'landscape', unit: 'mm', format: 'a4' });
      var zone = (last ? last.nom : '') + (last && +last.rayon ? ' + ' + last.rayon + ' km' : '');
      doc.setFont('helvetica', 'bold'); doc.setFontSize(16); doc.setTextColor(42, 29, 23); doc.text(P('Terrains constructibles · ' + zone), 14, 16);
      doc.setFont('helvetica', 'normal'); doc.setFontSize(9.5); doc.setTextColor(107, 90, 80);
      doc.text(P(fmt(vue.length) + ' terrains · liste établie le ' + new Date().toLocaleDateString('fr-FR') + ' à partir du cadastre et du PLU en vigueur · TerrenUrbanisme · terrenurbanisme.com'), 14, 22);
      doc.autoTable({ startY: 27, styles: { font: 'helvetica', fontSize: 8.2, cellPadding: 1.8, textColor: [42, 29, 23], lineColor: [235, 225, 218], lineWidth: .1 }, headStyles: { fillColor: [163, 70, 44], textColor: 255, fontStyle: 'bold' }, alternateRowStyles: { fillColor: [251, 246, 243] },
        head: [['Commune', 'Section', 'N°', 'Surface', 'Type', 'Zone', 'Contraintes', 'Valeur estimée', 'Propriétaire']],
        body: vue.map(function(i){ var r = full[i], v = valeur(r), f = feuInfo(r);
          return [r.commune, r.section, r.numero, fmt(r.surface) + ' m²', r.statut === 'libre' ? 'Terrain nu' : 'Divisible (' + fmt(r.surface_libre) + ' m² libres)', r.zone, f ? f.t : '', v && v.total ? fmt(v.total) + ' €' : '', r.pm_nom ? r.pm_nom + (r.pm_siren ? ' (SIREN ' + r.pm_siren + ')' : '') : 'Particulier'].map(P); }),
        columnStyles: { 6: { cellWidth: 62 }, 8: { cellWidth: 48 } },
        didDrawPage: function(){ doc.setFontSize(8); doc.setTextColor(150); doc.text('Indication établie à partir de données publiques : ne vaut pas certificat d\'urbanisme. Page ' + doc.internal.getNumberOfPages(), 14, 203); } });
      doc.save('terrains-' + (last ? last.nom : 'liste').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-') + '.pdf');
    }).catch(function(){ alert('Le PDF n\'a pas pu être créé. Réessayez dans un instant.'); }).then(function(){ bt.disabled = false; bt.textContent = t0; });
  });
  $('tt-veil-b').addEventListener('click', function(){ $('tt-lock').scrollIntoView({ behavior: 'smooth', block: 'start' }); });
  [].forEach.call(document.querySelectorAll('.tt-offre button'), function(bt){ bt.addEventListener('click', function(){ unlock(bt.dataset.offre, bt); }); });
  if (q.get('c') && q.get('n')){
    com = { code: q.get('c'), nom: q.get('n') }; inp.value = q.get('n');
    if (q.get('r')) $('tt-r').value = q.get('r'); $('tt-min').value = q.get('min') || ''; $('tt-max').value = q.get('max') || ''; if (q.get('t')) $('tt-t').value = q.get('t');
    auto = q.get('liste') === '1'; paye = /^cs_[A-Za-z0-9_]+$/.test(q.get('paye') || '') ? q.get('paye') : null; offreAuto = /^(liste|pack)$/.test(q.get('offre') || '') ? q.get('offre') : null; cleUrl = /^[a-f0-9]{40}$/.test(q.get('cle') || '') ? q.get('cle') : null; rapAuto = /^[0-9A-Z]{14}$/.test(q.get('rapport') || '') ? q.get('rapport') : null;
    if (!q.get('min') || !q.get('max')) { setTimeout(function(){ $('tt-min').focus(); }, 300); } else setTimeout(function(){ $('tt-f').requestSubmit ? $('tt-f').requestSubmit() : $('tt-f').dispatchEvent(new Event('submit', { cancelable: true })); }, 300);
  } else if (q.get('commune')){ inp.value = q.get('commune'); }
})();
