// Tekent de Winkhem-kaarten (opstelling, aankondiging, uitslag, flyer) op een canvas, in dezelfde stijl als de posts
(function(W){
var NAVY='#060d29',BLAUW='#3b82f6',GEEL='#ffce54',FORMATEN={post:[1080,1350,'Post 4:5'],story:[1080,1920,'Story 9:16'],a4:[1240,1754,'A4 om te printen']};
var K={FORMATEN:FORMATEN,logo:null};
K.klaar=function(){
  var f=['500 30px Poppins','700 30px Poppins'].map(function(x){return document.fonts?document.fonts.load(x):Promise.resolve()});
  var l=new Promise(function(ok){var i=new Image();i.onload=function(){K.logo=i;ok()};i.onerror=ok;i.src='/assets/winkhem_logo_wit.png'});
  return Promise.all(f.concat([l]));
};
K.canvas=function(c,fmt){var f=FORMATEN[fmt]||FORMATEN.post;c.width=f[0];c.height=f[1];return c.getContext('2d')};
function band(ctx,W,H,h,k,kleur){var y=H-h;ctx.fillStyle=kleur;ctx.beginPath();ctx.moveTo(0,y+h*.36*k);ctx.lineTo(W,y);ctx.lineTo(W,H);ctx.lineTo(0,H);ctx.closePath();ctx.fill()}
// donkere kaart met blauw-geel-donkere banden onderaan; bandH = deel van de hoogte (0.4 = groot)
K.donker=function(ctx,W,H,bandH){
  bandH=bandH||.4;
  var g=ctx.createRadialGradient(W*.72,0,0,W*.72,0,H*.95);g.addColorStop(0,'#2149c4');g.addColorStop(.52,'#0a1650');g.addColorStop(1,'#050b2b');
  ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
  ctx.strokeStyle='#ffffff1a';ctx.lineWidth=W*.012;ctx.beginPath();ctx.arc(W*.95,H*.02,W*.31,0,7);ctx.stroke();
  ctx.strokeStyle='#ffffff12';ctx.beginPath();ctx.arc(-W*.02,H*.62,W*.24,0,7);ctx.stroke();
  band(ctx,W,H,H*bandH,1,BLAUW);band(ctx,W,H,H*bandH*.9,1,GEEL);band(ctx,W,H,H*bandH*.8,1,NAVY);
};
K.logoOp=function(ctx,x,y,h){if(!K.logo)return;var w=K.logo.width*h/K.logo.height;ctx.drawImage(K.logo,x-w/2,y,w,h)};
// tekst: o={size,weight,kleur,uitlijn,spatie,max,regelh}; geeft de y onder de laatste regel terug
K.tekst=function(ctx,t,x,y,o){
  o=o||{};var size=o.size||40;ctx.textBaseline='alphabetic';ctx.textAlign=o.uitlijn||'center';ctx.fillStyle=o.kleur||'#fff';
  function zet(s){ctx.font=(o.weight||700)+' '+s+'px Poppins, system-ui, sans-serif';if('letterSpacing' in ctx)ctx.letterSpacing=(o.spatie||0)*s+'px'}
  zet(size);if(o.max){while(ctx.measureText(t).width>o.max&&size>14){size-=2;zet(size)}}
  var regels=String(t).split('\n');regels.forEach(function(r,i){ctx.fillText(r,x,y+i*(o.regelh||size*1.1))});
  if('letterSpacing' in ctx)ctx.letterSpacing='0px';
  return y+regels.length*(o.regelh||size*1.1);
};
K.pil=function(ctx,x,y,w,h,kleur){var r=h/2;ctx.fillStyle=kleur;ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();ctx.fill()};
// speelveld met spelers. tokens=[{x,y (0-100 van het bord),nr,naam,lib,s (opslag)}], teken=[streken]
K.veld=function(ctx,x,y,s,tokens,teken,opt){
  opt=opt||{};var NF=opt.naam||.044,RF=opt.r||.075;
  var cx=function(p){return x+(p-9)/82*s},cy=function(p){return y+(p-12)/82*s};
  ctx.fillStyle='#ffffff14';ctx.fillRect(x,y,s,s);ctx.strokeStyle='#ffffffdd';ctx.lineWidth=Math.max(2,s*.008);ctx.strokeRect(x,y,s,s);
  ctx.strokeStyle='#ffffff77';ctx.beginPath();ctx.moveTo(x,y+s/3);ctx.lineTo(x+s,y+s/3);ctx.stroke();
  var nh=Math.max(4,s*.014);ctx.fillStyle='#ffffffcc';ctx.fillRect(x-s*.04,y-nh*1.6,s*1.08,nh);
  (teken||[]).forEach(function(st){drawStreek(ctx,st,function(p){return [cx(p[0]*100),cy(p[1]*100)]},s)});
  var r=s*RF;
  tokens.forEach(function(t){
    var px=cx(t.x),py=cy(t.y);
    ctx.fillStyle=t.lib?GEEL:'#fff';ctx.beginPath();ctx.arc(px,py,r,0,7);ctx.fill();
    K.tekst(ctx,t.nr==null?'':String(t.nr),px,py+r*.36,{size:r*.95,kleur:'#14214f',weight:700});
    K.tekst(ctx,t.naam||'',px,py+r+s*.05,{size:s*NF,weight:500,max:s*.3});
    if(t.s){K.pil(ctx,px+r*.35,py-r*1.05,r*.9,r*.55,GEEL);K.tekst(ctx,'S',px+r*.8,py-r*.62,{size:r*.42,kleur:'#14214f'})}
  });
};
function drawStreek(ctx,st,map,s){
  ctx.strokeStyle=st.c;ctx.fillStyle=st.c;ctx.lineWidth=Math.max(3,s*.012);ctx.lineCap='round';ctx.lineJoin='round';
  var p=st.p.map(map);if(p.length<2)return;
  ctx.beginPath();ctx.moveTo(p[0][0],p[0][1]);for(var i=1;i<p.length;i++)ctx.lineTo(p[i][0],p[i][1]);ctx.stroke();
  if(st.k==='pijl'){var a=p[p.length-2],b=p[p.length-1],h=Math.atan2(b[1]-a[1],b[0]-a[0]),L=s*.05;
    ctx.beginPath();ctx.moveTo(b[0],b[1]);ctx.lineTo(b[0]-L*Math.cos(h-.45),b[1]-L*Math.sin(h-.45));ctx.lineTo(b[0]-L*Math.cos(h+.45),b[1]-L*Math.sin(h+.45));ctx.closePath();ctx.fill()}
}
K.drawStreek=drawStreek;
// knoppen onder een voorbeeld: download en delen
K.knoppen=function(el,canvasFn,naam){
  el.innerHTML='<div class="rij"><button type="button" class="btn g" data-a="dl">⬇ Download afbeelding</button><button type="button" class="btn s" data-a="delen">Delen</button></div><p class="hint">Op je telefoon: houd de afbeelding ingedrukt en kies "Opslaan", of gebruik Delen.</p>';
  function blob(f){canvasFn().toBlob(f,'image/png')}
  el.querySelector('[data-a=dl]').onclick=function(){blob(function(b){var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=naam()+'.png';document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},4000)})};
  el.querySelector('[data-a=delen]').onclick=function(){blob(function(b){var f=new File([b],naam()+'.png',{type:'image/png'});
    if(navigator.canShare&&navigator.canShare({files:[f]}))navigator.share({files:[f],title:'Winkhem'}).catch(function(){});else alert('Delen wordt hier niet ondersteund. Gebruik "Download afbeelding".')})};
};
W.K=K;
})(window);
