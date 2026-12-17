/* Trouver mon terrain : recherche et aperçu */
(function(){
  var FN = 'https://nmoigruxnhsidrhqtzid.supabase.co/functions/v1/stripe-webhook';
  var $ = function(i){ return document.getElementById(i); }, esc = function(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]; }); };
  var fmt = function(n){ return Math.round(n).toLocaleString('fr-FR').replace(/\u202f/g, ' '); };
  var com = null, inp = $('tt-com'), sug = $('tt-sug'), tmr, map, layer;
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
    var b = this.querySelector('button[type=submit]'); b.disabled = true; b.textContent = 'Recherche…';
    fetch(FN + '?terrains=apercu', { method: 'POST', headers: { 'Content-Type': 'application/json', apikey: (window.TU_CONFIG || {}).supabaseKey || '' }, body: JSON.stringify({ insee: com.code, rayon: $('tt-r').value, smin: $('tt-min').value, smax: $('tt-max').value, type: $('tt-t').value }) })
      .then(function(r){ return r.json(); }).then(show).catch(function(){ $('tt-err').textContent = 'La recherche n\'a pas abouti. Réessayez dans un instant.'; })
      .then(function(){ b.disabled = false; b.textContent = 'Rechercher'; });
  });
  function show(j){
    var res = $('tt-res'), vide = $('tt-vide'); res.hidden = true; vide.hidden = true;
    if (!j || !j.ok){ $('tt-err').textContent = 'La recherche n\'a pas abouti. Réessayez dans un instant.'; return; }
    if (!j.couvert || !j.total){ vide.hidden = false; vide.innerHTML = j.couvert ? 'Aucun terrain ne correspond à ces critères. Élargissez le rayon ou la surface.' : '<b>' + esc(com.nom) + '</b> : la recherche couvre pour l\'instant la Corse, et uniquement les communes dont le zonage est publié. Élargissez le rayon pour inclure les communes voisines.'; return; }
    res.hidden = false;
    $('tt-tot').textContent = fmt(j.total); $('tt-lbl').textContent = j.total > 1 ? 'terrains constructibles trouvés' : 'terrain constructible trouvé';
    var nl = j.communes.reduce(function(a, c){ return a + c.libres; }, 0), nd = j.total - nl;
    $('tt-sub').textContent = fmt(nl) + ' terrain' + (nl > 1 ? 's' : '') + ' nu' + (nl > 1 ? 's' : '') + ' et ' + fmt(nd) + ' terrain' + (nd > 1 ? 's' : '') + ' bâti' + (nd > 1 ? 's' : '') + ' divisible' + (nd > 1 ? 's' : '') + ' · ' + j.communes.length + ' commune' + (j.communes.length > 1 ? 's' : '');
    $('tt-com-l').innerHTML = j.communes.sort(function(a, b){ return (b.libres + b.divisibles) - (a.libres + a.divisibles); }).map(function(c){ return '<li><span>' + esc(c.nom) + (c.km ? ' <small>· ' + c.km + ' km</small>' : '') + '</span><b>' + fmt(c.libres + c.divisibles) + '</b></li>'; }).join('');
    $('tt-ex').innerHTML = j.exemples.map(function(x){ return '<tr><td><span class="tt-blur"></span></td><td>' + esc(x.commune) + '</td><td>' + fmt(x.surface) + ' m²</td><td>' + esc(x.zone) + '</td><td>' + (x.statut === 'libre' ? 'Terrain nu' : 'Divisible · ' + fmt(x.libre) + ' m² libres') + '</td><td><span class="tt-blur"></span></td></tr>'; }).join('') + '<tr><td colspan="6" style="color:var(--muet)">… et ' + fmt(Math.max(0, j.total - j.exemples.length)) + ' autres terrains</td></tr>';
    if (!map){ map = L.map('tt-map', { scrollWheelZoom: false }); L.tileLayer('https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2&STYLE=normal&TILEMATRIXSET=PM&FORMAT=image/png&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}', { maxZoom: 13, attribution: '© IGN' }).addTo(map); }
    if (layer) layer.remove(); layer = L.layerGroup().addTo(map);
    j.points.forEach(function(p){ L.circle(p, { radius: 450, stroke: false, fillColor: '#A3462C', fillOpacity: .28 }).addTo(layer); });
    var bb = L.latLngBounds(j.points); if (bb.isValid()) map.fitBounds(bb.pad(.15), { maxZoom: 12 }); else map.setView(j.centre, 12);
    setTimeout(function(){ map.invalidateSize(); }, 50);
    res.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  $('tt-buy').addEventListener('click', function(){ alertBox(); });
  function alertBox(){ var p = document.querySelector('.tt-note'); p.textContent = 'Le déblocage de la liste ouvre très bientôt. Écrivez-nous à contact@terrenurbanisme.com pour être prévenu en premier.'; }
  if (q.get('commune')){ inp.value = q.get('commune'); }
})();
