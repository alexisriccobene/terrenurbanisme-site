/* Terrain constructible autour de moi : géolocalisation -> commune -> recherche */
(function(){
  var $ = function(i){ return document.getElementById(i); }, com = null, st = $('am-st');
  function msg(t, err){ st.textContent = t; st.style.color = err ? '#B3261E' : '#2F7D4A'; }
  $('am-loc').addEventListener('click', function(){
    var b = this;
    if (!navigator.geolocation){ msg('La localisation n\'est pas disponible sur cet appareil. Cherchez par commune.', true); return; }
    b.disabled = true; b.textContent = 'Localisation…';
    navigator.geolocation.getCurrentPosition(function(p){
      fetch('https://geo.api.gouv.fr/communes?lat=' + p.coords.latitude + '&lon=' + p.coords.longitude + '&fields=code,nom,codeDepartement').then(function(r){ return r.json(); }).then(function(l){
        b.disabled = false;
        if (!l || !l[0]){ b.textContent = 'Me localiser'; msg('Commune introuvable à cette position. Cherchez par commune.', true); return; }
        com = l[0]; b.textContent = com.nom + ' (' + com.codeDepartement + ')'; msg('Vous êtes à ' + com.nom + '. Indiquez la surface voulue.'); $('am-min').focus();
      }).catch(function(){ b.disabled = false; b.textContent = 'Me localiser'; msg('La recherche de votre commune a échoué. Réessayez.', true); });
    }, function(){ b.disabled = false; b.textContent = 'Me localiser'; msg('Localisation refusée. Autorisez-la dans votre navigateur, ou cherchez par commune.', true); }, { enableHighAccuracy: false, timeout: 10000, maximumAge: 600000 });
  });
  $('am-f').addEventListener('submit', function(e){
    e.preventDefault(); var s1 = +$('am-min').value, s2 = +$('am-max').value;
    if (!com){ msg('Cliquez d\'abord sur « Me localiser ».', true); return; }
    if (!s1 || !s2 || s2 <= s1){ msg('Indiquez la surface minimum et maximum (le maximum doit être plus grand que le minimum).', true); return; }
    location.href = '/trouver-mon-terrain.html?c=' + encodeURIComponent(com.code) + '&n=' + encodeURIComponent(com.nom) + '&r=' + $('am-r').value + '&min=' + s1 + '&max=' + s2 + '&t=tous';
  });
})();
