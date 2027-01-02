/* csak az előnézethez: PPL-teszt. Alul ‹ név ›: a nyilak a 14 helyzet között lépnek (nyitott naplónál kilép és újra belép, az igazi animációkkal), a név újrajátssza. Külön memória-tárral és állított órával megy. */
(function(){var L=document.getElementById("view-launcher");if(!L)return;
 var TY=["push","pull","legs"],NM={push:"Push",pull:"Pull",legs:"Legs"},W={push:[70,28,42.5,11,13,22.5,27.5],pull:[62.5,28,30,17.5,12,17],legs:[80,22,70,45,30,60,35,5]};
 /* [név, mit kell látni, adatok]. nap: az edzés napja a ciklusban; most: [hány nappal később, óra, perc]; ki: hány gyakorlat van beírva (99: mind); hagy: a kihagyott gyakorlat; nyit/lat/ir: megnyitva / utoljára nyitva / utolsó szám; ment: el van mentve */
 var T=[
 ["Legelső edzés","Nincs múltkori, nincs tipp",{nap:0,most:[0,18,0],ures:1}],
 ["Sima nap","Halványan a múltkori számok, kezdés 18:00",{nap:103,most:[0,18,0]}],
 ["Üresen bezárva, 3 perc múlva","18:00-kor nyitottad: a kezdés 18:00 marad",{nap:103,most:[0,18,5],nyit:[18,0],lat:[18,2]}],
 ["Üresen bezárva, 18 perc múlva","A 18:00 eltűnt, az új kezdés 18:20",{nap:103,most:[0,18,20],nyit:[18,0],lat:[18,2]}],
 ["Üresen hagytad, másnap","Az új nap van ott, új kezdéssel (17:00)",{nap:103,most:[1,17,0],nyit:[18,0],lat:[18,40]}],
 ["Lemerült edzés közben","Minden beírt szám megvan, folytathatod",{nap:103,most:[0,19,0],nyit:[18,0],lat:[18,30],ir:[18,30],ki:3}],
 ["Mind az öt tipp","Az első öt gyakorlatot nyisd ki sorban",{nap:103,most:[0,18,0],tipp:1}],
 ["Deload","75%-os súly, eggyel kevesebb sorozat",{nap:85,most:[0,18,0]}],
 ["Minden kitöltve","Nyomd meg a MENTÉST: vége 19:15, 1 óra 15 perc",{nap:103,most:[0,19,15],nyit:[18,0],lat:[19,5],ir:[19,5],ki:99}],
 ["Kihagytál egy gyakorlatot","MENTÉS, aztán „Mentés így is”",{nap:103,most:[0,19,15],nyit:[18,0],lat:[19,5],ir:[19,5],ki:99,hagy:3}],
 ["Elfelejtettél menteni, másnap","Magától elmentette: 18:00–19:15, 1 óra 15 perc",{nap:103,most:[1,10,0],nyit:[18,0],lat:[19,0],ir:[19,0],ki:99}],
 ["Félbehagytad, másnap","Magától elmentette a 3 gyakorlatot",{nap:103,most:[1,10,0],nyit:[18,0],lat:[18,30],ir:[18,30],ki:3}],
 ["Mentett edzés, másnap","Még ott van és javítható",{nap:103,most:[1,10,0],nyit:[18,0],lat:[19,5],ir:[19,5],ki:99,ment:1}],
 ["Mentett edzés, 2 nap múlva","Üres lap, halványan a mentett számok",{nap:103,most:[2,18,0],nyit:[18,0],lat:[19,5],ir:[19,5],ki:99,ment:1}]];
 var i=-1,foglalt=false,utolso="push",M=null;
 var st=document.createElement("style");st.textContent='#ptb{position:fixed;left:0;right:0;bottom:0;z-index:60;box-sizing:border-box;height:calc(60px + env(safe-area-inset-bottom));padding-bottom:env(safe-area-inset-bottom);display:flex;align-items:stretch;justify-content:center;background:#000;border-top:1px solid rgba(214,220,228,.14);transition:opacity .5s ease}#ptb.foglalt{opacity:.45}#ptb button{padding:0;border:0;background:none;color:#96C8FF;font:300 26px/1 -apple-system,system-ui,sans-serif;-webkit-tap-highlight-color:transparent;touch-action:manipulation}#ptb button.ny{flex:0 0 56px}#ptb button:active{opacity:.5}#ptb .k{flex:0 1 290px;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px}#ptb b{font:400 14px/1.15 -apple-system,system-ui,sans-serif;color:#D6DCE4;white-space:nowrap}#ptb i{font:400 11.5px/1.25 -apple-system,system-ui,sans-serif;color:rgba(214,220,228,.62);text-align:center}main.daylog{padding-bottom:calc(var(--sab,0px) + 96px)!important}body.splashing #ptb{visibility:hidden}';document.head.appendChild(st);
 var B=document.createElement("div");B.id="ptb";B.innerHTML='<button type="button" class="ny" aria-label="Előző">‹</button><button type="button" class="k"><b>PPL teszt</b><i>A nyíllal indul, 14 helyzet</i></button><button type="button" class="ny" aria-label="Következő">›</button>';document.body.appendChild(B);
 function felirat(){B.querySelector("b").textContent=(i+1)+"/"+T.length+" · "+T[i][0];B.querySelector("i").textContent=T[i][1]}
 var S={getItem:function(k){return Object.prototype.hasOwnProperty.call(M,k)?M[k]:null},setItem:function(k,v){M[k]=String(v)},removeItem:function(k){delete M[k]},clear:function(){M={}},key:function(n){return Object.keys(M)[n]||null},get length(){return Object.keys(M).length}};
 function iso(d){return d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0")+"-"+String(d.getDate()).padStart(2,"0")}
 function hhmm(a){return String(a[0]).padStart(2,"0")+":"+String(a[1]).padStart(2,"0")}
 function edzes(ty,date,k,dl){var E=EXCFG[NM[ty]],o={date:date,st:"17:"+(10+k*5%40),s:{},w:{}},m=62+k*7%17,t=17*60+10+k*5%40+m;if(dl)o.dl=1;o.dur=String(m);o.en=Math.floor(t/60)+":"+String(t%60).padStart(2,"0");
  E.forEach(function(e,n){var w=String(Math.round(W[ty][n]*(dl?.75:1)*2)/2),lo=+e[2].split("–")[0];o.w[n]=w;for(var q=0;q<e[1]-(dl?1:0);q++)o.s[n+"-"+q]={w:w,r:String(lo+1+(k+n+q)%2),i:dl?"":String(1+(k+q)%3)}});return o}
 function tippek(ty,o){EXCFG[NM[ty]].forEach(function(e,n){if(n>4)return;var h=e[2].split("–"),lo=+h[0],hi=+h[1];for(var q=0;q<e[1];q++){var x=o.s[n+"-"+q];
   if(n===0){x.r=String(hi);x.i=String(Math.max(3,e[3]))}else if(n===1){x.r=String(hi);x.i="1"}else if(n===2){x.r=String(hi-1-q%2);x.i="2"}else if(n===3){x.r=String(q===e[1]-1?lo-1:lo+1);x.i="1"}else{x.r=String(lo-2);x.i="0"}}})}
 function beallit(){var a=T[i][2],R=new __IDO(),nap0=new __IDO(R.getFullYear(),R.getMonth(),R.getDate()),D=function(n){return new __IDO(nap0.getFullYear(),nap0.getMonth(),nap0.getDate()+n)};
  M={};Object.defineProperty(window,"localStorage",{configurable:true,get:function(){return S}});
  var most=D(a.most[0]);most.setHours(a.most[1],a.most[2],20);window.__ORA=+most-__IDO.now();
  window.CYCLE_START=iso(D(-a.nap));var ma=iso(D(0)),P=plan(a.nap+2);
  var at=function(x){var d=D(0);d.setHours(x[0],x[1],0);return String(+d)};
  TY.forEach(function(ty){var H=[],N=NM[ty],k=0;
   if(!a.ures)for(var d=0;d<a.nap-1;d++){var v=P[d]==="Pull+Z2"?"Pull":P[d];if(v===N)H.push(edzes(ty,iso(D(d-a.nap)),k++,isDeload(iso(D(d-a.nap)),N)))}
   if(a.tipp){for(var q=H.length-1;q>=0&&H[q].dl;q--);if(H[q])tippek(ty,H[q])}
   var dr={},E=EXCFG[N];
   if(a.nyit){dr={date:ma,st:hhmm(a.nyit),en:"",dur:"",s:{},w:{}};M[ty+"log.opened"]=at(a.nyit);if(a.lat)M[ty+"log.seen"]=at(a.lat);if(a.ir)M[ty+"log.typed"]=at(a.ir);
    if(a.ki){var o=edzes(ty,ma,7);E.forEach(function(e,n){if(n>=a.ki||n===a.hagy)return;dr.w[n]=o.w[n];for(var q=0;q<e[1];q++)dr.s[n+"-"+q]=o.s[n+"-"+q]});
     if(a.ment){dr.en=hhmm([a.ir[0],a.ir[1]+10]);dr.dur=String((a.ir[0]-a.nyit[0])*60+a.ir[1]+10-a.nyit[1]);H.push(JSON.parse(JSON.stringify(dr)))}}}
   M[ty+"log.hist"]=JSON.stringify(H);M[ty+"log.draft"]=JSON.stringify(dr);
   document.getElementById("view-"+ty).__reset(H,dr)});
  try{renderCycleDay();positionTodayDate();if(window.__markDay)__markDay()}catch(e){}felirat()}
 function nyitott(){return TY.filter(function(t){return document.getElementById("view-"+t).style.display==="block"})[0]||""}
 function var_(f,cb,max){var t0=__IDO.now();(function w(){if(f()||__IDO.now()-t0>max)cb();else setTimeout(w,60)})()}
 function kesz(){foglalt=false;B.classList.remove("foglalt")}
 function be(ty){utolso=ty;document.querySelector('#view-launcher .day[data-target="'+ty+'"]').click();var_(function(){return nyitott()===ty},function(){setTimeout(kesz,1500)},4000)}
 function lep(n){if(foglalt||document.body.classList.contains("splashing"))return;foglalt=true;B.classList.add("foglalt");
  if(document.querySelector("#kal.on")){kesz();return}
  var ny=nyitott(),uj=function(){i=n===0?Math.max(i,0):i<0?(n>0?0:T.length-1):(i+n+T.length)%T.length;beallit()};
  if(!ny){uj();if(n===0)be(utolso);else kesz();return}
  utolso=ny;var k=window.__kpAct&&__kpAct();if(k)k.blur();
  document.querySelector("#view-"+ny+" [data-back]").click();
  var_(function(){return !nyitott()&&getComputedStyle(L).display!=="none"},function(){setTimeout(function(){uj();setTimeout(function(){be(ny)},250)},1500)},6000)}
 window.__PPLT={allit:function(n){i=n;beallit()},nyit:be,nyitott:nyitott};
 var G=B.querySelectorAll("button");[-1,0,1].forEach(function(n,q){G[q].addEventListener("click",function(e){e.stopPropagation();lep(n)})})
})();
