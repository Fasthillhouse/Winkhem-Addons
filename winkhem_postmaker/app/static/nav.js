// Navigatiebalk bovenaan elke pagina van de Winkhem-app
(function(){
  var P=[['/','Post maken'],['/opstelling','Opstelling'],['/aankondiging','Aankondiging'],['/uitslag','Uitslag'],['/meetrainen','Meetrainen']];
  var h=location.pathname.replace(/\/$/,'')||'/';
  var st=document.createElement('style');st.textContent='.nav{position:sticky;top:0;z-index:50;margin:0 -16px;padding:10px 16px;background:#060d29ee;backdrop-filter:blur(12px);border-bottom:1px solid var(--bd)}\n.nav .in{max-width:980px;margin:0 auto;display:flex;align-items:center;gap:12px}\n.nav img{height:34px;flex:none}.nav .t{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;flex:1}.nav .t::-webkit-scrollbar{display:none}\n.nav a{flex:none;color:var(--mu);text-decoration:none;font-weight:700;font-size:13.5px;padding:7px 14px;border-radius:99px;border:1.5px solid transparent}\n.nav a:hover{color:var(--fg)}.nav a.on{background:var(--ge);color:#14214f}\n.nav .v{flex:none;font-size:11px;color:var(--ge);border:1px solid #ffce5455;border-radius:99px;padding:2px 9px}\n@media(max-width:560px){.nav img{display:none}.nav .v{display:none}}';document.head.appendChild(st);
  var n=document.createElement('div');n.className='nav';
  n.innerHTML='<div class="in"><img src="/assets/winkhem_logo_wit.png" alt="Winkhem"><div class="t">'+P.map(function(p){return '<a href="'+p[0]+'"'+(p[0]===h?' class="on" aria-current="page"':'')+'>'+p[1]+'</a>'}).join('')+'</div><span class="v">v '+(window.WINKHEM_VERSIE||'')+'</span></div>';
  document.body.insertBefore(n,document.body.firstChild);
})();
