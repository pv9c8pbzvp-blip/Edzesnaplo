/* csak az átnézéshez: a keret nevében kapott helyzetet rögtön, animáció nélkül mutatja. {i: a teszt helyzete, ty: push|pull|legs, act: mi legyen kinyitva} */
(function(){var c;try{c=JSON.parse(window.name)}catch(e){return}if(!c||c.ty==null)return;
 var st=document.createElement("style");st.textContent="#ptb{display:none!important}main.daylog{padding-bottom:calc(var(--sab,0px) + 24px)!important}";document.head.appendChild(st);
 var gy=setInterval(function(){document.getAnimations().forEach(function(a){try{if(isFinite(a.effect.getComputedTiming().endTime))a.finish()}catch(e){}})},20);
 function var_(ms){return new Promise(function(r){(window.__T0||setTimeout)(r,ms)})}
 function ig(f,mx){return new Promise(function(r){var t=performance.now();(function w(){if(f()||performance.now()-t>mx)r();else setTimeout(w,40)})()})}
 (async function(){await ig(function(){return !document.body.classList.contains("splashing")&&window.__PPLT},9000);
  if(window.__T0)window.setTimeout=window.__T0;
  __PPLT.allit(c.i);__PPLT.nyit(c.ty);await ig(function(){return __PPLT.nyitott()===c.ty},5000);await var_(700);
  var v=document.getElementById("view-"+c.ty),q=function(s){return v.querySelector(s)},ex=v.querySelectorAll("section.ex"),a=c.act||"";
  function also(){scrollTo(0,1e6)}
  if(a==="csuk"){var n=q("section.ex:not(.shut) h2");if(n)n.click();await var_(500)}
  if(a==="gy0"||a==="gyr"||a==="bill"){var k=a==="gyr"?ex.length-1:0;if(ex[k].classList.contains("shut"))ex[k].click();await var_(600);if(a==="bill"){ex[k].querySelector(".row[data-k] input").focus();await var_(700)}}
  if(a==="ment"||a==="felul"){if(a==="felul"){var w=ex[0].querySelector(".row[data-k] input");w.value=String(+w.value+1);w.dispatchEvent(new Event("input",{bubbles:true}))}q("[data-role=save]").click();await var_(900);also();await var_(300)}
  if(a==="kor"||a==="regi"||a==="torol"){q("details.kor summary").click();await var_(700);if(a==="regi"){q(".histitem summary").click();await var_(900)}also();await var_(200);
   if(a==="torol"){var s=q(".histitem summary"),b=s.getBoundingClientRect(),t=new Touch({identifier:1,target:s,clientX:b.left+40,clientY:b.top+10}),T0=window.setTimeout;window.setTimeout=function(f,m){return T0(f,m>=2000?30:m)};s.dispatchEvent(new TouchEvent("touchstart",{touches:[t],targetTouches:[t],changedTouches:[t],bubbles:true}));await var_(400);window.setTimeout=T0;also();await var_(300)}}
  if(a==="bem"||a==="lev"){var d=v.querySelectorAll("details.dynwarm")[a==="bem"?0:1];d.querySelector("summary").click();await var_(700);if(a==="lev"){also();await var_(200)}}
  if(a==="ido"||a==="datum"){v.querySelectorAll(".top .pkf")[a==="ido"?1:0].click();await var_(2500)}
  clearInterval(gy);parent.postMessage({naplo:1},"*")})()})();
