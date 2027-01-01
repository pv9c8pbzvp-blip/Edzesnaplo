/* csak az előnézethez: állítható óra a napló-teszthez (teszt/naplo_teszt.js) */
(function(){var D=Date;window.__ORA=0;function N(){var a=arguments;if(!(this instanceof N))return new D(D.now()+__ORA).toString();
 return a.length?new (Function.prototype.bind.apply(D,[null].concat([].slice.call(a))))():new D(D.now()+__ORA)}
 N.prototype=D.prototype;N.now=function(){return D.now()+__ORA};N.parse=D.parse;N.UTC=D.UTC;window.Date=N;window.__IDO=D})();
/* átnézésben (naplo_nezo.js) az intró kivárása nélkül: betöltéskor az időzítők gyorsítva futnak */
(function(){try{var c=JSON.parse(window.name);if(!c||c.ty==null)return}catch(e){return}var T=window.setTimeout;window.__T0=T;window.setTimeout=function(f,m){var a=[].slice.call(arguments,2);return T.apply(window,[f,(m||0)/10].concat(a))}})();
