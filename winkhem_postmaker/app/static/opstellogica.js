// Rotatie, opstellingen bij opslag/ontvangst/aanval en de overlapregel. Zuivere logica (ook in Node te testen).
(function(R){
// plekken P1..P6 = index 0..5, x 0-100 (links naar rechts), y 0-100 (net boven, achterlijn onder)
var BASE=[[80,70],[80,32],[50,32],[20,32],[20,70],[50,70]];
var REC=[[80,66],[82,37],[50,31],[18,37],[20,66],[50,76]];            // ontvangstopstelling, W-vorm
var SETREC=[[86,56],[86,28],[66,28],[34,28],[34,56],[64,58]];          // spelverdeler staat dicht bij zijn doelplek
var ROLLEN=['spelverdeler','buitenspeler','midden','diagonaal','libero'];
var ROLNAAM={spelverdeler:'Spelverdeler',buitenspeler:'Buitenspeler',midden:'Midden',diagonaal:'Diagonaal',libero:'Libero'};
var RANG={buitenspeler:0,midden:1,diagonaal:2,spelverdeler:3,libero:4};
// wie staat na rot-1 keer draaien op welke plek (rot 1 = startopstelling)
function veldOp(start,rot,libero,rolVan,autoLib){
  var cur=[];for(var i=0;i<6;i++)cur[i]=start[(i+rot-1)%6];
  if(libero&&autoLib&&start.indexOf(libero)<0){[0,4,5].forEach(function(i){if(cur[i]&&rolVan(cur[i])==='midden')cur[i]=libero})}
  return cur;
}
// van wisselplek in het huidige beeld terug naar de startopstelling
function startIndex(i,rot){return (i+rot-1)%6}
function plekken(cur,fase,rolVan){
  var rol=function(i){return cur[i]?rolVan(cur[i]):null},p=[],i;
  if(fase==='opslag'){return BASE.map(function(x){return x.slice()})}
  if(fase==='ontvangst'){for(i=0;i<6;i++)p[i]=(rol(i)==='spelverdeler'?SETREC[i]:REC[i]).slice();return p}
  var front=[3,2,1],sF=front.filter(function(i){return rol(i)==='spelverdeler'});
  var sorteer=function(a){return a.slice().sort(function(a,b){return (RANG[rol(a)]==null?9:RANG[rol(a)])-(RANG[rol(b)]==null?9:RANG[rol(b)])||a-b})};
  if(sF.length){var s=sF[0],o=sorteer(front.filter(function(i){return i!==s})),sl=[[16,30],[46,28]];o.forEach(function(x,k){p[x]=sl[k].slice()});p[s]=[74,26]}
  else{var sl3=[[16,30],[50,28],[84,30]];sorteer(front).forEach(function(x,k){p[x]=sl3[k].slice()})}
  [0,4,5].forEach(function(i){p[i]=(rol(i)==='spelverdeler'?[70,38]:[[80,70],null,null,null,[22,70],[50,74]][i]).slice()});
  return p;
}
// overlapregel bij het serveren: voorrij van links naar rechts P4 P3 P2, achterrij P5 P6 P1, en elke achterspeler achter zijn voorspeler
function overlap(pos){
  var fout={},tekst=[];
  function lr(a,b,m){if(pos[a][0]>=pos[b][0]){fout[a]=fout[b]=1;tekst.push(m)}}
  function ach(b,f,m){if(pos[b][1]<=pos[f][1]){fout[b]=fout[f]=1;tekst.push(m)}}
  lr(3,2,'P4 moet links van P3 staan');lr(2,1,'P3 moet links van P2 staan');lr(4,5,'P5 moet links van P6 staan');lr(5,0,'P6 moet links van P1 staan');
  ach(4,3,'P5 moet achter P4 staan');ach(5,2,'P6 moet achter P3 staan');ach(0,1,'P1 moet achter P2 staan');
  return {fout:fout,tekst:tekst};
}
// standaard 5-1: P1 spelverdeler, P2 buitenspeler, P3 midden, P4 diagonaal, P5 buitenspeler, P6 midden
function autoStart(spelers){
  var gebruikt={},pak=function(rol){var s=spelers.filter(function(x){return x.rol===rol&&!gebruikt[x.id]})[0];if(s)gebruikt[s.id]=1;return s?s.id:null};
  var S=pak('spelverdeler'),Y1=pak('buitenspeler'),M1=pak('midden'),D=pak('diagonaal'),Y2=pak('buitenspeler'),M2=pak('midden');
  return [S,Y1,M1,D,Y2,M2];
}
R.BASE=BASE;R.REC=REC;R.SETREC=SETREC;R.ROLLEN=ROLLEN;R.ROLNAAM=ROLNAAM;R.veldOp=veldOp;R.startIndex=startIndex;R.plekken=plekken;R.overlap=overlap;R.autoStart=autoStart;
if(typeof module!=='undefined')module.exports=R;
})(typeof window!=='undefined'?(window.OL={}):{});
