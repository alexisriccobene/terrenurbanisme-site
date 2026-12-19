/* Mes terrains : terrains achetés et suivi (visite, contact, courrier, offre, achat) */
(function(){
  var FN = 'https://nmoigruxnhsidrhqtzid.supabase.co/functions/v1/stripe-webhook?terrains=liste';
  var $ = function(i){ return document.getElementById(i); };
  var esc = function(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
  var fmt = function(n){ return Math.round(n).toLocaleString('fr-FR').replace(/\u202f/g, ' '); };
  var ETAPES = [['visite', 'Terrain visité'], ['contact', 'Propriétaire contacté'], ['courrier', 'Courrier envoyé'], ['offre', 'Offre d\'achat faite'], ['achete', 'Terrain acheté']];
  var D = null, T = [], byIdu = {}, map, layer, fPlan, fSat, fCad, mk = {}, contour = null, credits = 0, user = null;

  function cles(){
    var out = [], q = new URLSearchParams(location.search).get('cle');
    try {
      if (q && /^[a-f0-9]{40}$/.test(q)) localStorage.setItem('tu_tcle_espace_' + q.slice(0, 8), q);
      for (var i = 0; i < localStorage.length; i++){ var k = localStorage.key(i); if (k && k.indexOf('tu_tcle') === 0){ var v = localStorage.getItem(k); if (/^[a-f0-9]{40}$/.test(v || '') && out.indexOf(v) < 0) out.push(v); } }
    } catch (e) {}
    if (q && /^[a-f0-9]{40}$/.test(q) && out.indexOf(q) < 0) out.push(q);
    return out;
  }
  function token(){ var A = window.TUAuth; return (A && A.client) ? A.client.auth.getSession().then(function(r){ return r.data.session ? r.data.session.access_token : ''; }).catch(function(){ return ''; }) : Promise.resolve(''); }
  function appel(corps){
    return token().then(function(tk){
      return fetch(FN, { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: (window.TU_CONFIG || {}).supabaseKey || '', Authorization: 'Bearer ' + (tk || '') }, body: JSON.stringify(Object.assign({ cles: cles() }, corps)) })
        .then(function(r){ return r.json().then(function(j){ return { s: r.status, j: j }; }, function(){ return { s: r.status, j: {} }; }); });
    });
  }
  function msg(h){ var m = $('mt-msg'); m.hidden = false; m.innerHTML = h; }

  function etat(idu){ return D.suivi[idu] || {}; }
  function niveau(idu){ var s = etat(idu), n = 0; ETAPES.forEach(function(e){ if (s[e[0]]) n++; }); return n; }
  function feu(r){
    if (!r.feu) return ''; var m = [];
    if (r.rivage) m.push('bande des 100 m du rivage'); if (r.erc) m.push('espace remarquable du PADDUC'); if (r.esa) m.push('terre agricole stratégique du PADDUC'); if (r.ppr) m.push('plan de prévention des risques'); if (r.pente != null && r.pente >= 25) m.push('pente ≈ ' + r.pente + ' %');
    var t = r.feu === 'vert' ? 'Aucune contrainte majeure repérée' : (m.length ? (r.feu === 'rouge' ? 'Contrainte forte : ' : 'À vérifier : ') + m.join(', ') : (r.feu === 'rouge' ? 'Contrainte forte repérée' : 'Un point à vérifier'));
    return '<div class="tt-feu tt-feu-' + esc(r.feu) + '"><i></i>' + esc(t) + '</div>';
  }
  function valeur(r){
    if (!r.prix_m2) return 'Pas assez de ventes'; var m2 = r.statut === 'libre' ? r.surface : r.surface_libre, tot = m2 && m2 <= 5000 ? Math.round(r.prix_m2 * m2 / 1000) * 1000 : null;
    return (tot ? '<b>≈ ' + fmt(tot) + ' €</b> · ' : '') + fmt(r.prix_m2) + ' €/m²';
  }
  function rapportUrl(r){ return '/?commune=' + r.idu.slice(0, 5) + '&section=' + encodeURIComponent(r.section) + '&numero=' + encodeURIComponent(r.numero) + '#recherche'; }

  function kpi(){
    var tot = T.length, c = {}; ETAPES.forEach(function(e){ c[e[0]] = 0; });
    T.forEach(function(r){ var s = etat(r.idu); ETAPES.forEach(function(e){ if (s[e[0]]) c[e[0]]++; }); });
    var k = $('mt-kpi'); k.hidden = false;
    k.innerHTML = '<div><b>' + tot + '</b><span>Terrains</span></div>' + ETAPES.map(function(e){ return '<div' + (e[0] === 'achete' && c.achete ? ' class="k-ok"' : '') + '><b>' + c[e[0]] + '</b><span>' + esc(e[1].replace('Terrain ', '').replace('Propriétaire ', '')) + '</span></div>'; }).join('');
  }

  function carte(){
    map = L.map('mt-map', { scrollWheelZoom: true, wheelPxPerZoomLevel: 90, zoomSnap: 0.25, zoomDelta: 0.5 });
    var W = 'https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&STYLE=normal&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&LAYER=';
    fPlan = L.tileLayer(W + 'GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2&FORMAT=image/png', { maxZoom: 19, attribution: '© IGN' });
    fSat = L.layerGroup([L.tileLayer(W + 'ORTHOIMAGERY.ORTHOPHOTOS&FORMAT=image/jpeg', { maxZoom: 19, attribution: '© IGN' }), L.tileLayer(W + 'GEOGRAPHICALNAMES.NAMES&FORMAT=image/png', { maxZoom: 19, maxNativeZoom: 18 })]);
    fCad = L.tileLayer.wms('https://data.geopf.fr/wms-r/wms', { layers: 'CADASTRALPARCELS.PARCELLAIRE_EXPRESS', format: 'image/png', transparent: true, version: '1.3.0', minZoom: 15, maxZoom: 19, opacity: .9 });
    fPlan.addTo(map);
    var Ctl = L.Control.extend({ options: { position: 'topright' }, onAdd: function(){
      var d = L.DomUtil.create('div', 'mt-fond'); d.innerHTML = '<button type="button" data-f="plan" class="on">Plan</button><button type="button" data-f="sat">Satellite</button>';
      L.DomEvent.disableClickPropagation(d);
      d.addEventListener('click', function(e){ var b = e.target.closest('button'); if (b) fond(b.dataset.f === 'sat'); }); return d; } });
    new Ctl().addTo(map);
    layer = L.layerGroup().addTo(map);
    var pts = [];
    T.forEach(function(r){ if (r.lat == null) return; var m = L.circleMarker([r.lat, r.lon], { radius: 7, color: '#fff', weight: 1.5, fillColor: couleur(r), fillOpacity: 1 }).addTo(layer);
      m.bindPopup('<b>' + esc(r.section + ' ' + r.numero) + '</b><br>' + esc(r.commune) + ' · ' + fmt(r.surface) + ' m²'); m.on('click', function(){ voir(r.idu, true); }); mk[r.idu] = m; pts.push([r.lat, r.lon]); });
    if (pts.length) map.fitBounds(pts, { padding: [30, 30], maxZoom: 15 }); else map.setView([46.6, 2.4], 5);
  }
  function couleur(r){ return niveau(r.idu) >= 5 ? '#2F7D4A' : (niveau(r.idu) ? '#C98B2B' : '#A3462C'); }
  function fond(sat){ var a = sat ? fSat : fPlan, b = sat ? fPlan : fSat; if (map.hasLayer(b)) map.removeLayer(b); if (!map.hasLayer(a)) a.addTo(map);
    if (sat){ if (!map.hasLayer(fCad)) fCad.addTo(map); fCad.bringToFront(); } else if (map.hasLayer(fCad)) map.removeLayer(fCad);
    var d = document.querySelector('.mt-fond'); if (d){ d.querySelector('[data-f=plan]').classList.toggle('on', !sat); d.querySelector('[data-f=sat]').classList.toggle('on', sat); } }
  function voir(idu, depuisCarte){
    var r = byIdu[idu], m = mk[idu]; if (!r || !m) return;
    var p = document.querySelector('.mt-c.on'); if (p) p.classList.remove('on');
    var c = document.querySelector('.mt-c[data-idu="' + idu + '"]'); if (c) c.classList.add('on');
    fond(true); map.flyTo(m.getLatLng(), 18, { duration: .7 });
    if (depuisCarte){ if (c) c.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
    else { $('mt-map').scrollIntoView({ behavior: 'smooth', block: 'center' }); setTimeout(function(){ m.openPopup(); }, 800); }
    var sc = r.section.length < 2 ? '0' + r.section : r.section, nu = ('000' + r.numero).slice(-4);
    if (contour){ contour.remove(); contour = null; }
    fetch('https://apicarto.ign.fr/api/cadastre/parcelle?code_insee=' + r.idu.slice(0, 5) + '&section=' + sc + '&numero=' + nu).then(function(x){ return x.json(); }).then(function(g){
      if (g && g.features && g.features.length) contour = L.geoJSON(g, { interactive: false, style: { color: '#FFD84D', weight: 4, fillColor: '#FFD84D', fillOpacity: .12 } }).addTo(map);
    }).catch(function(){});
  }

  function carteTerrain(r){
    var s = etat(r.idu), n = niveau(r.idu);
    var prop = r.pm_nom
      ? '<b>' + esc(r.pm_nom) + '</b>'
      : 'Particulier';
    var btProp = r.pm_nom && r.pm_siren
      ? '<button type="button" class="mt-b mt-bleu" data-a="soc" data-siren="' + esc(r.pm_siren) + '">Contacter la société</button>'
      : (!r.pm_nom ? '<button type="button" class="mt-b mt-ter" data-a="fc">Identifier le propriétaire <small>sur France Cadastre</small></button>' : '');
    var btRap = credits > 0
      ? '<button type="button" class="mt-b mt-or" data-a="rap">Choisir ce terrain pour mon rapport inclus</button>'
      : '<a class="mt-b" href="' + rapportUrl(r) + '" target="_blank" rel="noopener">Rapport d\'urbanisme · 14,90 €</a>';
    return '<article class="mt-c" data-idu="' + esc(r.idu) + '"><div style="min-width:0">' +
      '<div class="mt-ref"><b>' + esc(r.section + ' ' + r.numero) + '</b><span>' + esc(r.commune) + '</span></div>' +
      '<div class="mt-tags"><span>' + fmt(r.surface) + ' m²</span><span>Zone ' + esc(r.zone) + '</span><span>' + (r.statut === 'libre' ? 'Terrain nu' : 'Divisible · ' + fmt(r.surface_libre) + ' m² libres') + '</span></div>' + feu(r) +
      '<div class="mt-inf"><div><small>Valeur estimée</small>' + valeur(r) + '</div><div><small>Propriétaire</small>' + prop + '</div></div>' +
      '<div class="mt-acts"><button type="button" class="mt-b mt-vert" data-a="carte">Voir sur la carte</button>' + btRap + btProp + '</div><div class="mt-soc" hidden></div></div>' +
      '<div class="mt-sv"><h3>Mon suivi</h3><div class="mt-pr"><i style="width:' + (n * 20) + '%"></i></div><div class="mt-st">' +
      ETAPES.map(function(e){ return '<label><span>' + esc(e[1]) + '</span><input type="checkbox" data-k="' + e[0] + '"' + (s[e[0]] ? ' checked' : '') + '></label>'; }).join('') +
      '</div><textarea class="mt-note" placeholder="Mes notes : nom du propriétaire, date de visite, prix proposé…">' + esc(s.note || '') + '</textarea><div class="mt-ok"></div></div></article>';
  }
  function render(){
    var fa = $('mt-f-ach').value, fe = $('mt-f-et').value, tri = $('mt-f-tri').value, html = '';
    var achs = D.achats.filter(function(a){ return !fa || a.id === fa; });
    achs.forEach(function(a){
      var rows = a.idus.map(function(i){ return byIdu[i]; }).filter(Boolean).filter(function(r){
        if (!fe) return true; if (fe === 'a') return niveau(r.idu) === 0; return !!etat(r.idu)[fe]; });
      rows.sort(function(x, y){ if (tri === 'sa') return x.surface - y.surface; if (tri === 'sd') return y.surface - x.surface; if (tri === 'co') return x.commune.localeCompare(y.commune) || x.surface - y.surface; return niveau(y.idu) - niveau(x.idu) || x.surface - y.surface; });
      if (!rows.length) return;
      html += '<div class="mt-ach">' + esc(titreAchat(a)) + '</div>' + rows.map(carteTerrain).join('');
    });
    $('mt-list').innerHTML = html || '<div class="mt-msg">Aucun terrain à cette étape.</div>';
  }
  function titreAchat(a){
    return (a.nom || '') + (a.rayon ? ' + ' + a.rayon + ' km' : '') + (a.smin && a.smax ? ' · ' + fmt(a.smin) + ' à ' + fmt(a.smax) + ' m²' : '') + (a.paye_le ? ' · le ' + new Date(a.paye_le).toLocaleDateString('fr-FR') : '') + (a.offre === 'pack' ? ' · rapport inclus' : '');
  }

  var tmr = {};
  function enregistrer(idu, champs, box){
    D.suivi[idu] = Object.assign({}, D.suivi[idu] || {}, champs);
    var ok = box.querySelector('.mt-ok'); ok.textContent = 'Enregistrement…'; ok.style.color = '#8A796E';
    appel(Object.assign({ mode: 'suivi', idu: idu }, champs)).then(function(x){
      if (x.s === 200 && x.j.ok){ ok.textContent = 'Enregistré'; ok.style.color = '#2F7D4A'; setTimeout(function(){ if (ok.textContent === 'Enregistré') ok.textContent = ''; }, 1800); }
      else { ok.textContent = 'Non enregistré, réessayez.'; ok.style.color = '#B3261E'; }
    }).catch(function(){ ok.textContent = 'Non enregistré, réessayez.'; ok.style.color = '#B3261E'; });
    kpi(); if (mk[idu]) mk[idu].setStyle({ fillColor: couleur(byIdu[idu]) });
    var bar = box.querySelector('.mt-pr i'); if (bar) bar.style.width = (niveau(idu) * 20) + '%';
  }

  $('mt-list').addEventListener('change', function(e){
    var cb = e.target.closest('input[data-k]'); if (!cb) return;
    var c = cb.closest('.mt-c'), ch = {}; ch[cb.dataset.k] = cb.checked;
    enregistrer(c.dataset.idu, ch, c.querySelector('.mt-sv'));
  });
  $('mt-list').addEventListener('input', function(e){
    var t = e.target.closest('.mt-note'); if (!t) return;
    var c = t.closest('.mt-c'), idu = c.dataset.idu;
    clearTimeout(tmr[idu]); tmr[idu] = setTimeout(function(){ enregistrer(idu, { note: t.value }, c.querySelector('.mt-sv')); }, 900);
  });
  $('mt-list').addEventListener('click', function(e){
    var b = e.target.closest('[data-a]'); if (!b) return;
    var c = b.closest('.mt-c'), r = byIdu[c.dataset.idu]; if (!r) return;
    var a = b.dataset.a;
    if (a === 'carte') return voir(r.idu, false);
    if (a === 'fc'){
      var slug = r.commune.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
      window.open('https://france-cadastre.fr/cadastre/' + slug + '&id=' + encodeURIComponent(r.idu), '_blank', 'noopener'); return;
    }
    if (a === 'soc'){
      var box = c.querySelector('.mt-soc'); if (!box.hidden){ box.hidden = true; return; } box.hidden = false; box.textContent = 'Recherche…';
      fetch('https://recherche-entreprises.api.gouv.fr/search?q=' + encodeURIComponent(b.dataset.siren) + '&page=1&per_page=1').then(function(x){ return x.json(); }).then(function(j){
        var e2 = j && j.results && j.results[0]; if (!e2){ box.textContent = 'Société introuvable.'; return; }
        var sg = e2.siege || {}, ds = (e2.dirigeants || []).slice(0, 3).map(function(d){ return esc(d.denomination || ((d.prenoms || '').split(' ')[0] + ' ' + (d.nom || '')).trim()) + (d.qualite ? ' (' + esc(d.qualite) + ')' : ''); });
        box.innerHTML = '<b>Siège</b><br>' + esc(sg.adresse || sg.geo_adresse || '') + (ds.length ? '<br><b>Dirigeant' + (ds.length > 1 ? 's' : '') + '</b><br>' + ds.join('<br>') : '') + '<br><a href="https://annuaire-entreprises.data.gouv.fr/entreprise/' + esc(b.dataset.siren) + '" target="_blank" rel="noopener">Fiche complète</a>';
      }).catch(function(){ box.innerHTML = '<a href="https://annuaire-entreprises.data.gouv.fr/entreprise/' + esc(b.dataset.siren) + '" target="_blank" rel="noopener">Voir la fiche de la société</a>'; });
      return;
    }
    if (a === 'rap'){
      var A = window.TUAuth; if (!A) return;
      if (!user){ location.href = '/connexion.html?redirect=' + encodeURIComponent('/mes-terrains.html'); return; }
      b.disabled = true; b.textContent = 'Lancement du rapport…';
      A.generate({ insee: r.idu.slice(0, 5), commune: r.commune, section: r.section, numero: r.numero });
    }
  });
  ['mt-f-ach', 'mt-f-et', 'mt-f-tri'].forEach(function(id){ $(id).addEventListener('change', render); });

  function charger(){
    var A = window.TUAuth;
    var pu = A && A.user ? A.user().catch(function(){ return null; }) : Promise.resolve(null);
    pu.then(function(u){
      user = u || null;
      if (!user && !cles().length){
        msg('<b>Accédez à vos terrains</b><br>Ouvrez le lien reçu par e-mail après votre achat, ou connectez-vous avec l\'adresse e-mail utilisée pour le paiement. Première connexion : utilisez « Mot de passe oublié » pour choisir votre mot de passe.<br><a class="btn" href="/connexion.html?redirect=' + encodeURIComponent('/mes-terrains.html') + '">Se connecter</a> <a class="btn ghost" href="/trouver-mon-terrain.html">Trouver des terrains</a>');
        return;
      }
      var pc = user && A.account ? A.account().then(function(c){ credits = c && (c.illimite ? 1 : c.total) || 0; }).catch(function(){}) : Promise.resolve();
      return Promise.all([appel({ mode: 'mes' }), pc]).then(function(res){
        var x = res[0];
        if (x.s === 404){ msg('<b>Aucun terrain pour le moment.</b><br>Lancez une recherche et débloquez vos 10 meilleurs terrains : ils s\'afficheront ici, avec leur suivi.<br><a class="btn" href="/trouver-mon-terrain.html">Trouver des terrains</a>'); return; }
        if (x.s !== 200 || !x.j.ok){ msg('Vos terrains n\'ont pas pu être chargés. Réessayez dans un instant.'); return; }
        D = x.j; D.suivi = D.suivi || {}; T = D.terrains || []; byIdu = {}; T.forEach(function(r){ byIdu[r.idu] = r; });
        try { D.achats.forEach(function(a){ if (a.cle) localStorage.setItem('tu_tcle_espace_' + a.cle.slice(0, 8), a.cle); }); } catch (e) {}
        $('mt-f-ach').innerHTML = '<option value="">Toutes (' + D.achats.length + ')</option>' + D.achats.map(function(a){ return '<option value="' + esc(a.id) + '">' + esc(titreAchat(a)) + '</option>'; }).join('');
        $('mt-msg').hidden = true; $('mt-app').hidden = false; kpi(); carte(); render();
      });
    }).catch(function(){ msg('Vos terrains n\'ont pas pu être chargés. Réessayez dans un instant.'); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', charger); else charger();
})();
