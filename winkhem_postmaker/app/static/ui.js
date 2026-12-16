// Eigen invoerhulpjes: geen native datum-, tijd- of keuzelijsten
(function(W){
var D=['zondag','maandag','dinsdag','woensdag','donderdag','vrijdag','zaterdag'],M=['januari','februari','maart','april','mei','juni','juli','augustus','september','oktober','november','december'];
var U={
  datumTekst:function(d){return D[d.getDay()]+' '+d.getDate()+' '+M[d.getMonth()]},
  kort:function(d){return D[d.getDay()].slice(0,2)+' '+d.getDate()+' '+M[d.getMonth()].slice(0,3)},
  iso:function(d){return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')},
  vanIso:function(s){var m=/^(\d+)-(\d+)-(\d+)$/.exec(s||'');return m?new Date(+m[1],+m[2]-1,+m[3],12):null},
  zaterdag:function(){var d=new Date();d.setHours(12,0,0,0);d.setDate(d.getDate()+((6-d.getDay()+7)%7));return d},
  esc:function(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})},
  // [-7][-1] datum [+1][+7]
  datum:function(el,get,set){
    el.className='step';
    function r(){el.innerHTML='<button type="button" data-d="-7" aria-label="Een week eerder">−7</button><button type="button" data-d="-1" aria-label="Een dag eerder">−1</button><div class="v">'+U.datumTekst(get())+'</div><button type="button" data-d="1" aria-label="Een dag later">+1</button><button type="button" data-d="7" aria-label="Een week later">+7</button>';
      el.querySelectorAll('button').forEach(function(b){b.onclick=function(){var d=new Date(get());d.setDate(d.getDate()+(+b.dataset.d));set(d);r()}})}
    r();
  },
  // 24-uurs tijd met stapjes van 15 minuten
  tijd:function(el,get,set){
    el.className='step';
    function fm(m){return String(Math.floor(m/60)%24).padStart(2,'0')+':'+String(m%60).padStart(2,'0')}
    function pm(s){var m=/^(\d{1,2}):?(\d{2})$/.exec((s||'').trim());return m?(+m[1]%24)*60+Math.min(59,+m[2]):null}
    function r(){el.innerHTML='<button type="button" data-d="-60" aria-label="Een uur eerder">−1u</button><button type="button" data-d="-15" aria-label="Kwartier eerder">−15</button><div class="v">'+get()+'</div><button type="button" data-d="15" aria-label="Kwartier later">+15</button><button type="button" data-d="60" aria-label="Een uur later">+1u</button>';
      el.querySelectorAll('button').forEach(function(b){b.onclick=function(){var m=pm(get());if(m==null)m=20*60;set(fm((m+(+b.dataset.d)+1440)%1440));r()}})}
    r();
  },
  // keuzeknoppen: opties = [[waarde,label],...]
  keuze:function(el,opties,get,set){
    el.className='chips';
    function r(){el.innerHTML=opties.map(function(o){return '<button type="button" class="chip" aria-pressed="'+(get()===o[0])+'" data-v="'+U.esc(o[0])+'">'+U.esc(o[1])+'</button>'}).join('');
      el.querySelectorAll('button').forEach(function(b){b.onclick=function(){set(b.dataset.v);r()}})}
    r();
  },
  // eenvoudig bewaren van invoervelden in de browser
  bewaar:function(sleutel,obj){try{localStorage.setItem('winkhem_'+sleutel,JSON.stringify(obj))}catch(e){}},
  haal:function(sleutel,std){try{return Object.assign({},std,JSON.parse(localStorage.getItem('winkhem_'+sleutel)||'{}'))}catch(e){return std}},
  // laatste wedstrijden uit het opstellingsbord, om velden mee in te vullen: cb({tegen,datum,tijd,thuis})
  wedstrijden:function(el,cb){
    U.laad('opstellingen',{}).then(function(d){var l=Object.keys(d||{}).map(function(k){return d[k]}).filter(function(x){return x&&x.tegen}).sort(function(a,b){return a.datum<b.datum?1:-1}).slice(0,6);
      if(!l.length){el.hidden=true;return}
      el.innerHTML='<label class="l">Invullen vanuit een wedstrijd uit het opstellingsbord</label><div class="chips">'+l.map(function(x,i){var dt=U.vanIso(x.datum);return '<button type="button" class="chip" data-i="'+i+'">'+U.esc(x.tegen)+(dt?' · '+U.kort(dt):'')+'</button>'}).join('')+'</div>';
      el.querySelectorAll('button').forEach(function(b){b.onclick=function(){cb(l[+b.dataset.i])}})});
  },
  // gegevens op de server (map data/ in /share/winkhem)
  laad:function(naam,std){return fetch('/api/data/'+naam).then(function(r){return r.json()}).then(function(j){return j==null||(typeof j==='object'&&!Array.isArray(j)&&!Object.keys(j).length)?std:j}).catch(function(){return std})},
  sla_op:function(naam,obj){return fetch('/api/data/'+naam,{method:'PUT',body:JSON.stringify(obj)}).catch(function(){})}
};
W.U=U;
})(window);
