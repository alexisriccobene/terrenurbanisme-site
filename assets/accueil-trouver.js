/* Accueil : bascule « Vérifier mon terrain » / « Trouver un terrain constructible » */
(function(){
  var $ = function(i){ return document.getElementById(i); };
  var sw = document.querySelector('.hm-sw'); if (!sw) return;
  var esc = function(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
  function mode(m, push){
    var find = m === 'find';
    document.body.classList.toggle('hm-mode-find', find);
    [].forEach.call(document.querySelectorAll('.hm-find'), function(el){ el.hidden = !find; });
    [].forEach.call(sw.querySelectorAll('button'), function(b){ b.setAttribute('aria-selected', String(b.dataset.m === m)); });
    if (push){ try { history.replaceState(null, '', find ? '#trouver' : location.pathname + location.search); } catch (e) {} }
    if (!find && window.dispatchEvent) setTimeout(function(){ window.dispatchEvent(new Event('resize')); }, 50);
  }
  sw.addEventListener('click', function(e){ var b = e.target.closest('button[data-m]'); if (b) mode(b.dataset.m, true); });
  if (location.hash === '#trouver' || location.hash === '#recherche-terrain') mode('find', false);
  window.addEventListener('hashchange', function(){ if (location.hash === '#trouver' || location.hash === '#recherche-terrain') mode('find', false); else if (location.hash === '#recherche') mode('verif', false); });

  var inp = $('hm-com'), sug = $('hm-sug'), com = null, tmr;
  inp.addEventListener('input', function(){
    com = null; clearTimeout(tmr); var v = inp.value.trim();
    if (v.length < 2){ sug.hidden = true; return; }
    tmr = setTimeout(function(){
      fetch('https://geo.api.gouv.fr/communes?nom=' + encodeURIComponent(v) + '&fields=code,nom,codeDepartement&boost=population&limit=8').then(function(r){ return r.json(); }).then(function(l){
        if (!l || !l.length){ sug.hidden = true; return; }
        sug.innerHTML = l.map(function(c){ return '<li role="option" data-c="' + esc(c.code) + '" data-n="' + esc(c.nom) + '">' + esc(c.nom) + ' <small>(' + esc(c.codeDepartement) + ')</small></li>'; }).join('');
        sug.hidden = false;
      }).catch(function(){});
    }, 200);
  });
  sug.addEventListener('mousedown', function(e){ var li = e.target.closest('li'); if (!li) return; e.preventDefault(); com = { c: li.dataset.c, n: li.dataset.n }; inp.value = li.dataset.n; sug.hidden = true; $('hm-min').focus(); apercu(); });
  /* Carte : les terrains du secteur dès que la commune est choisie */
  var FN = 'https://nmoigruxnhsidrhqtzid.supabase.co/functions/v1/stripe-webhook?terrains=apercu', map = null, lay = null, seq = 0, tap;
  var fmt = function(n){ return Math.round(n).toLocaleString('fr-FR').replace(/\u202f/g, ' '); };
  function carte(){
    if (map || !window.L) return map;
    map = L.map('hm-map', { scrollWheelZoom: true, wheelPxPerZoomLevel: 90, zoomSnap: 0.25, attributionControl: true });
    L.tileLayer('https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&STYLE=normal&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&FORMAT=image/jpeg', { maxZoom: 19, attribution: '© IGN' }).addTo(map);
    L.tileLayer('https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&STYLE=normal&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&LAYER=GEOGRAPHICALNAMES.NAMES&FORMAT=image/png', { maxZoom: 19, maxNativeZoom: 18 }).addTo(map);
    lay = L.layerGroup().addTo(map); return map;
  }
  function apercu(){
    if (!com) return; var my = ++seq, box = $('hm-vis-c'), vis = document.querySelector('.hm-vis');
    var s1 = +$('hm-min').value || 0, s2 = +$('hm-max').value || 0;
    box.innerHTML = '<b>Recherche des terrains…</b><span>' + esc(com.n) + '</span>';
    fetch(FN, { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: (window.TU_CONFIG || {}).supabaseKey || '' }, body: JSON.stringify({ insee: com.c, nom: com.n, rayon: $('hm-r').value, smin: s1 && s2 > s1 ? s1 : '', smax: s1 && s2 > s1 ? s2 : '', type: 'tous' }) })
      .then(function(r){ return r.json(); }).then(function(j){
        if (my !== seq) return;
        if (!j || !j.ok || !j.couvert || !j.total){ box.innerHTML = '<b>' + esc(com.n) + '</b><span>' + (j && j.statut === 'aucun' && !(Number($('hm-r').value) > 0) ? 'Aucun terrain disponible en zone constructible dans la commune. Élargissez le rayon pour voir les communes voisines.' : j && j.statut === 'sans_zonage' && !(Number($('hm-r').value) > 0) ? 'Pas de plan d\'urbanisme publié en ligne pour cette commune. Élargissez le rayon pour voir les communes voisines.' : j && j.couvert ? 'Aucun terrain avec ces surfaces. Élargissez le rayon ou la surface.' : 'Terrains non disponibles pour cette commune. Élargissez le rayon.') + '</span>'; return; }
        if (!carte()) return;
        vis.classList.add('on'); map.invalidateSize(); lay.clearLayers();
        var pts = (j.points || []).map(function(p){ L.circle(p, { radius: 260, stroke: true, color: '#fff', weight: 1.5, fillColor: '#A3462C', fillOpacity: .55 }).addTo(lay); return p; });
        if (pts.length) map.fitBounds(pts, { padding: [40, 40], maxZoom: 14 }); else if (j.centre) map.setView(j.centre, 13);
        box.innerHTML = '<b class="hm-n">' + fmt(j.total) + ' terrain' + (j.total > 1 ? 's' : '') + ' constructible' + (j.total > 1 ? 's' : '') + '</b><span>' + esc(com.n) + ($('hm-r').value !== '0' ? ' + ' + $('hm-r').value + ' km' : '') + (s1 && s2 > s1 ? ' · ' + fmt(s1) + ' à ' + fmt(s2) + ' m²' : '') + ' · cliquez sur « Voir les terrains constructibles »</span>';
      }).catch(function(){ if (my === seq) box.innerHTML = '<b>' + esc(com.n) + '</b><span>La recherche n\'a pas abouti. Réessayez.</span>'; });
  }
  ['hm-r', 'hm-min', 'hm-max'].forEach(function(id){ $(id).addEventListener(id === 'hm-r' ? 'change' : 'input', function(){ clearTimeout(tap); tap = setTimeout(apercu, 500); }); });
  inp.addEventListener('blur', function(){ setTimeout(function(){ sug.hidden = true; }, 150); });
  $('recherche-terrain').addEventListener('submit', function(e){
    e.preventDefault(); var err = $('hm-err'); err.textContent = '';
    var s1 = +$('hm-min').value, s2 = +$('hm-max').value;
    if (!com){ err.textContent = 'Choisissez la commune dans la liste.'; inp.focus(); return; }
    if (!s1 || !s2 || s2 <= s1){ err.textContent = 'Indiquez la surface minimum et maximum (le maximum doit être plus grand que le minimum).'; return; }
    location.href = '/trouver-mon-terrain.html?c=' + encodeURIComponent(com.c) + '&n=' + encodeURIComponent(com.n) + '&r=' + $('hm-r').value + '&min=' + s1 + '&max=' + s2 + '&t=tous';
  });
})();
