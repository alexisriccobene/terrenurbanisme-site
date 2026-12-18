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
  sug.addEventListener('mousedown', function(e){ var li = e.target.closest('li'); if (!li) return; e.preventDefault(); com = { c: li.dataset.c, n: li.dataset.n }; inp.value = li.dataset.n; sug.hidden = true; $('hm-min').focus(); });
  inp.addEventListener('blur', function(){ setTimeout(function(){ sug.hidden = true; }, 150); });
  $('recherche-terrain').addEventListener('submit', function(e){
    e.preventDefault(); var err = $('hm-err'); err.textContent = '';
    var s1 = +$('hm-min').value, s2 = +$('hm-max').value;
    if (!com){ err.textContent = 'Choisissez la commune dans la liste.'; inp.focus(); return; }
    if (!s1 || !s2 || s2 <= s1){ err.textContent = 'Indiquez la surface minimum et maximum (le maximum doit être plus grand que le minimum).'; return; }
    location.href = '/trouver-mon-terrain.html?c=' + encodeURIComponent(com.c) + '&n=' + encodeURIComponent(com.n) + '&r=' + $('hm-r').value + '&min=' + s1 + '&max=' + s2 + '&t=tous';
  });
})();
