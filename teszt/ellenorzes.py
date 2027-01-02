"""Edzésnapló - teljes ellenőrzés. Minden feltöltés előtt futtatandó.
Futtatás:  python3 teszt/ellenorzes.py [mappa a képeknek]
Kell hozzá: Python 3, playwright csomag, Chrome (vagy CHROME=/ut/a/chrome). Kb. 5-6 perc.
Mit néz: 42 állapot (kilógás, átfedés, kódhiba), minden nap buborékja, gyors nyomkodás, mentés és újranyitás.
Mit NEM lát: az iPhone (Safari) saját hibáit - ahhoz képernyőfelvétel kell a telefonról.
"""
import json,random,re,sys,itertools
from datetime import date,timedelta
from playwright.sync_api import sync_playwright
import os,tempfile,shutil,http.server,threading,functools
# helyi webszerverről fut, nem fájlból: fájlként megnyitva a Chrome néha üres tárolót ad újratöltéskor (téves riasztás)
GY=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
class _H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
_srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(_H,directory=GY));threading.Thread(target=_srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:%d/index.html'%_srv.server_address[1];KEP=sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp();os.makedirs(KEP,exist_ok=True)
CHROME=os.environ.get('CHROME') or shutil.which('google-chrome') or shutil.which('chromium');S0=date.fromisoformat(re.search(r'CYCLE_START=(?:window\.__TESZT\|\|)?"([\d-]+)"',open(os.path.join(GY,'index.html'),encoding='utf-8').read()).group(1))
iso=lambda i:(S0+timedelta(i)).isoformat()
FIN="()=>document.getAnimations().forEach(a=>{try{var t=a.effect.getComputedTiming();if(t.iterations!==Infinity)a.finish()}catch(e){}})"
out=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
    def new(day,st,T=False):
        c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=1.5,has_touch=True)
        d=S0+timedelta(day);t="new RD(%d,%d,%d,18,0,0).getTime()"%(d.year,d.month-1,d.day)
        c.add_init_script("""(function(){var RD=Date,off=%s-RD.now();window.__ugr=function(ms){off+=ms};function D(){var a=arguments;if(!(this instanceof D))return new RD(RD.now()+off).toString();return a.length?new (Function.prototype.bind.apply(RD,[null].concat([].slice.call(a)))):new RD(RD.now()+off)}D.prototype=RD.prototype;D.now=function(){return RD.now()+off};D.parse=RD.parse;D.UTC=RD.UTC;window.Date=D;
        var s=%s;if(!localStorage.getItem('__s')){localStorage.clear();for(var k in s)localStorage.setItem(k,typeof s[k]==='string'?s[k]:JSON.stringify(s[k]));localStorage.setItem('app.indult','t');localStorage.setItem('__s','1')}
        document.addEventListener('DOMContentLoaded',function(){var r=document.documentElement.style;r.setProperty('--sat','59px');r.setProperty('--sab','34px')})})();"""%(t,json.dumps(st)))
        c.add_init_script(open(os.path.join(GY,'teszt','allapotok.js'),encoding='utf-8').read())
        pg=c.new_page();pg._e=[];pg.on('pageerror',lambda e:pg._e.append(str(e)[:150]));pg.goto(U);pg.wait_for_timeout(4300);return pg
    HOME="""()=>{var q=['#fntop','#todaydate','#view-launcher .day','#view-launcher .day:nth-of-type(3)','#footnote','#view-launcher h1'],o=[],last=-1e9,W=innerWidth;
     q.forEach(function(s){var e=document.querySelector(s);if(!e||!e.textContent.trim())return;var r=document.createRange();r.selectNodeContents(e);var x=r.getBoundingClientRect();if(x.top<last-1)o.push('átfedés: '+s);last=x.bottom;if(x.left<0||x.right>W)o.push('kilóg: '+s)});return o}"""
    def add(cs,nm,why,pg,chk=None,clip=None,full=False):
        f=os.path.join(KEP,'%02d.jpg'%len(out));pg.screenshot(path=f,type='jpeg',quality=72,full_page=full);bad=list(chk or [])+pg._e;out.append([cs,nm,why,f,bad]);bad and print('HIBA:',cs,'|',nm,'|',bad)
        
    allBM=lambda n:{'body.m':{iso(q):{'bk':36,'jk':36.5,'me':104,'de':88,'co':59,'va':39} for q in range(n)},'body.w':{iso(q):82.4 for q in range(n)}}
    # --- tervkeresés
    pg=new(20,{})
    P=pg.evaluate("""()=>{function sh(t){var r=plan(t+20),off=false;for(var j=t;j<r.length;j++)if(r[j]!==SLOT[j%9]){off=true;break}return [r[t],off,!!(off&&((r.bk&&r.bk[t]>0)||(r.fw&&r.fw[t])))]}
      var F={};function T(m,f){localStorage.setItem('cycle.miss',JSON.stringify(m.map(isoAt)));localStorage.setItem('cycle.fwd',JSON.stringify(f.map(isoAt)));for(var t=0;t<30;t++){var x=sh(t),k=x[0]==='Pull+Z2'?'pz':x[2]?'ahead':x[1]?'warn':null;if(k&&!F[k])F[k]=[t,m,f,x[0]]}}
      for(var a=0;a<12;a++){T([a],[]);T([],[a]);for(var c=a+1;c<14;c++){T([a,c],[]);T([],[a,c])}}localStorage.removeItem('cycle.miss');localStorage.removeItem('cycle.fwd');return F}""")
    pg.context.close()
    # --- FŐOLDAL
    G='Főoldal'
    names=['Push','Pull','Legs','Pihenő','Push','Zone 2','Pull','Tempó','Pihenő']
    for d in (1,2,3,5,7):
        pg=new(d,allBM(8));add(G,'Alul: '+names[d],'nincs teendő fent',pg,pg.evaluate(HOME));pg.context.close()
    pg=new(4,{});add(G,'Fent: KONTROLL','van elmaradt mérés',pg,pg.evaluate(HOME));pg.context.close()
    pg=new(82,allBM(120));add(G,'Fent: DELOAD','deload hét',pg,pg.evaluate(HOME));pg.context.close()
    pg=new(82,{});e=pg.evaluate(HOME);add(G,'Fent: DELOAD és KONTROLL váltakozva (1)','deload hét és mérés is van',pg,e);pg.wait_for_timeout(5300);add(G,'Fent: DELOAD és KONTROLL váltakozva (2)','ugyanaz, 4 mp-cel később',pg,pg.evaluate(HOME));pg.context.close()
    for k,nm,w in (('pz','Alul: Pull + Z2','összevont nap kihagyás után'),('warn','Eltolt terv (kimaradt nap után)','a jelzés színe más'),('ahead','Előre dolgoztál','a jelzés színe más')):
        if k in P:
            t,m,f,v=P[k];pg=new(t,dict(allBM(120),**{'cycle.miss':[iso(x) for x in m],'cycle.fwd':[iso(x) for x in f]}));add(G,nm,w,pg,pg.evaluate(HOME));pg.context.close()
    pg=new(-3,{});add(G,'A ciklus kezdete előtt','alul nincs nap',pg,pg.evaluate(HOME));pg.context.close()
    # --- adatok
    ex=None;pg=new(1,{});ex=pg.evaluate("()=>Object.fromEntries(Object.keys(EXCFG).map(k=>[k,EXCFG[k].map(e=>[e[2],e[1],e[3]])]))");SL=pg.evaluate("()=>{var r=plan(130);return r.slice(0,130)}");pg.context.close()
    def rec(k,i,mode,dl=False,w=60):
        r={'date':iso(i),'st':'17:00','en':'18:21','dur':'81','s':{},'w':{}}
        if dl:r['dl']=1
        for n,(rg,sets,thr) in enumerate(ex[k]):
            lo,hi=map(int,rg.split('–'));ww=str(w-n*5+.5)
            r['w'][str(n)]=ww
            for q in range(sets-(1 if dl else 0)):
                rr=hi if mode in('up','rir') else lo+1 if mode=='stay' else (lo-1 if q==0 else hi) if mode=='warn' else lo-1
                x={'w':ww,'r':str(rr)}
                if not dl:x['i']=str(thr if mode!='rir' else 0)
                r['s']['%d-%d'%(n,q)]=x
        return r
    H={'Push':[],'Pull':[],'Legs':[]}
    for i in range(0,89):
        k=SL[i]
        if k in H and i not in(29,): H[k].append(rec(k,i,['stay','up','rir'][i%3],dl=81<=i<90))
    full=dict(allBM(120),**{k.lower()+'log.hist':v for k,v in H.items()})
    # --- NAPTÁR
    G='Naptár'
    KAL="()=>{var o=[],B=document.querySelector('#kal .box').getBoundingClientRect();document.querySelectorAll('#kgr .sb').forEach(e=>{var p=e.parentNode.getBoundingClientRect(),r=e.getBoundingClientRect();if(r.width>p.width+2)o.push('felirat szélesebb a cellánál: '+e.textContent);if(r.bottom>B.bottom-2)o.push('kilóg alul: '+e.textContent)});return [...new Set(o)]}"
    BUB="()=>{var d=document.getElementById('kdet'),o=[];if(!d.classList.contains('on'))return ['nem nyílt meg'];var x=d.getBoundingClientRect(),B=document.querySelector('#kal .box').getBoundingClientRect(),b=d.querySelector('.bd');if(x.top<B.top||x.bottom>B.bottom)o.push('kilóg a kártyából');if(b.scrollHeight>b.clientHeight+1)o.push('nem fér ki minden sor');d.querySelectorAll('li>*').forEach(e=>{if(e.scrollWidth>e.clientWidth+1&&e.clientWidth)o.push('levágott szöveg: '+e.textContent)});return o}"
    def kal(day,st,nav=0):
        pg=new(day,st);pg.evaluate("openKal()");pg.wait_for_timeout(2600)
        for _ in range(abs(nav)): pg.evaluate("document.getElementById('%s').click()"%('knext' if nav>0 else 'kprev'));pg.wait_for_timeout(1500)
        pg.evaluate(FIN);pg.wait_for_timeout(150);return pg
    pg=kal(5,full);add(G,'5 soros hónap','december',pg,pg.evaluate(KAL));pg.context.close()
    pg=kal((date(2027,2,7)-S0).days,full);add(G,'4 soros hónap','2027 február, hétfőn kezdődik',pg,pg.evaluate(KAL));pg.context.close()
    pg=kal((date(2027,5,31)-S0).days,full);add(G,'6 soros hónap','2027 május: a sorok szűkebbek',pg,pg.evaluate(KAL));pg.context.close()
    pg=kal(50,full,1);add(G,'Másik hónap: megjelenik a MA gomb','visszavisz a mai naphoz',pg,pg.evaluate(KAL));pg.context.close()
    if 'pz' in P:
        t,m,f,v=P['pz'];pg=kal(t,dict(full,**{'cycle.miss':[iso(x) for x in m],'cycle.fwd':[iso(x) for x in f]}));add(G,'Kimaradt nap és Pull+Z2 nap','piros vonal, összevont felirat',pg,pg.evaluate(KAL));pg.context.close()
    def bub(day,target,st,nm,w):
        pg=kal(day,st);q=iso(target)
        if not pg.evaluate("i=>!!document.querySelector('#kgr div[data-iso=\"'+i+'\"]')",q): pg.evaluate("document.getElementById('kprev').click()");pg.wait_for_timeout(1800);pg.evaluate(FIN);pg.wait_for_timeout(200)
        pg.evaluate("i=>{var e=document.querySelector('#kgr div[data-iso=\"'+i+'\"]');e&&e.click()}",q);pg.wait_for_timeout(150);pg.evaluate(FIN);pg.wait_for_timeout(250);add(G,nm,w,pg,pg.evaluate(BUB));pg.context.close()
    f=lambda k,a,z:[i for i in range(a,z) if SL[i]==k][0]
    bub(60,f('Push',50,58),full,'Buborék: Push','7 gyakorlat');bub(60,f('Pull',50,58),full,'Buborék: Pull','6 gyakorlat');bub(60,f('Legs',44,60),full,'Buborék: Legs','8 gyakorlat, a leghosszabb')
    dl=f('Legs',81,89);bub(88,dl,full,'Buborék: Legs + Deload','8 gyakorlat és plusz felirat: itt szűkebbek a sorok')
    bub(88,f('Push',81,89),full,'Buborék: Push + Deload','eggyel kevesebb sorozat')
    ns=dict(full);kk=SL[f('Legs',44,60)];ns['legslog.hist']=[r for r in H['Legs'] if r['date']!=iso(f('Legs',44,60))];bub(60,f('Legs',44,60),ns,'Buborék: nincs mentett edzés','elfelejtett mentés')
    bub(60,[i for i in range(50,60) if SL[i] is None][0],full,'Buborék: Pihenő','nincs lista');bub(60,f('Zone 2',48,60),full,'Buborék: Zone 2','nincs lista')
    if 'warn' in P:
        ms=dict(full);ms['cycle.miss']=[iso(46)];bub(60,46,ms,'Buborék: Kimaradt','piros felirat')
    # --- PPL
    G='Push / Pull / Legs lap'
    PPL="()=>{var o=[],v=[...document.querySelectorAll('main.daylog')].find(e=>getComputedStyle(e).display!=='none');if(!v)return ['nem nyílt meg'];if(document.documentElement.scrollWidth>innerWidth)o.push('vízszintesen kilóg');v.querySelectorAll('h2,.t,.hint *,.warm *,.dlt *').forEach(e=>{var r=e.getBoundingClientRect();if(r.width&&(r.left<0||r.right>innerWidth))o.push('kilóg: '+e.textContent.slice(0,30));if(e.scrollWidth>e.clientWidth+1&&e.clientWidth&&getComputedStyle(e).overflow==='hidden')o.push('levágott: '+e.textContent.slice(0,30))});return [...new Set(o)]}"
    def ppl(day,k,st,nm,w):
        pg=new(day,st);pg.evaluate("k=>document.querySelector('#view-launcher .day[data-target='+k+']').click()",k.lower());pg.wait_for_timeout(4200);pg.evaluate(FIN);pg.wait_for_timeout(200);add(G,nm,w,pg,pg.evaluate(PPL));pg.context.close()
    ppl(0,'Push',{},'Első edzés','még nincs előző adat, nincs tipp')
    for mode,nm,w in (('up','Tipp: Emelhetsz','minden sorozat elérte a felső határt'),('stay','Tipp: Maradj ennél','nem lett meg mindenhol'),('rir','Tipp: Ne emelj még','a RIR szerint bukásközeli'),('warn','Tipp: figyelmeztetés','egy sorozat az alsó határ alatt'),('down','Tipp: Vegyél vissza','minden sorozat az alsó határ alatt')):
        ppl(4,'Push',dict(allBM(9),**{'pushlog.hist':[rec('Push',0,mode)]}),nm,w)
    ppl(dl,'Legs',full,'Deload hét','eggyel kevesebb sorozat, 75% súly, nincs RIR')
    # --- KONTROLL
    G='Kontroll'
    KB="()=>{var s=document.getElementById('bsheet');var o=[];if(!s||getComputedStyle(s).display==='none')return ['nem nyílt meg'];s.querySelectorAll('*').forEach(e=>{var r=e.getBoundingClientRect();if(r.width&&r.height&&e.children.length===0&&e.textContent.trim()&&(r.top<0||r.bottom>innerHeight))o.push('kilóg: '+e.textContent.slice(0,20))});return [...new Set(o)]}"
    def kon(day,st,nm,w):
        pg=new(day,st);pg.evaluate("document.getElementById('fntop').click()");pg.wait_for_timeout(3200);add(G,nm,w,pg,pg.evaluate(KB));pg.context.close()
    kon(0,{},'Teljes mérés','testsúly és 6 méret')
    w0=allBM(1);kon(9,w0,'Csak testsúly','9 naponta')
    m0=allBM(1);m0['body.m'][iso(0)].pop('va');m0['body.m'][iso(0)].pop('de');kon(2,m0,'Félig kitöltött','a mentett csempék már számot mutatnak')
    # --- VÉSZ
    G='Vészüzemmód'
    def ves(day,st,nm,w):
        pg=new(day,st);pg.evaluate("document.getElementById('footnote').click()");pg.wait_for_timeout(4500);er=pg.evaluate("()=>{var v=document.getElementById('view-cycle');return getComputedStyle(v).display==='none'?['nem nyílt meg']:document.documentElement.scrollWidth>innerWidth?['vízszintesen kilóg']:[]}");add(G,nm,w,pg,er);pg.context.close()
    ves(5,allBM(9),'Átlagos nap','Tegnap és Ma gomb');ves(0,allBM(9),'Legelső nap','nincs tegnap');ves(3,allBM(9),'Pihenőnap','a Ma gomb más');ves(82,allBM(120),'Deload hét','')
    if 'pz' in P:
        t,m,f2,v=P['pz'];ves(t,dict(allBM(120),**{'cycle.miss':[iso(x) for x in m],'cycle.fwd':[iso(x) for x in f2]}),'Kimaradt nap után','eltolt kör')
    # --- minden múltbeli nap buborékja + gyors nyomkodás
    CK="i=>document.querySelector('#kgr div[data-iso=\"'+i+'\"]').click()"
    pg=new(88,full);pg.evaluate("openKal()");pg.wait_for_timeout(2600);n=0;bad=[];mag={}
    for m in range(4):
        if m: pg.evaluate("document.getElementById('kprev').click()");pg.wait_for_timeout(1500)
        for i in pg.evaluate("()=>[...document.querySelectorAll('#kgr div.past[data-iso]')].filter(e=>e.dataset.v).map(e=>e.dataset.iso)"):
            pg.evaluate(CK,i);pg.wait_for_timeout(50);pg.evaluate(FIN);pg.wait_for_timeout(50);n+=1;bad+=[(i,x) for x in pg.evaluate(BUB)]
            z=pg.evaluate("()=>{const d=document.getElementById('kdet'),u=d.querySelector('ul');if(!u||!u.children.length)return null;const g=document.createRange();return [d.querySelector('.tt').textContent+(/deload/i.test(d.textContent)?' deload':'')+' '+u.children.length,getComputedStyle(u.querySelector('span')).fontSize,Math.round(u.getBoundingClientRect().height/u.children.length*2)/2,Math.round(d.getBoundingClientRect().bottom-u.getBoundingClientRect().bottom),[...u.querySelectorAll('span')].filter(q=>{g.selectNodeContents(q);return g.getBoundingClientRect().width+2>q.getBoundingClientRect().width}).length]}")
            if z:
                mag.setdefault(z[0],set()).add(tuple(z[1:3]))
                if z[3]>10: bad.append((i,'nem tölti ki alul: %s px'%z[3]))
                if z[4]: bad.append((i,'levágott név'))
            pg.evaluate("()=>document.getElementById('kdet').click()");pg.wait_for_timeout(50);pg.evaluate(FIN);pg.wait_for_timeout(50)
    bad+=['nem mindig egyforma: %s %s'%(k,sorted(v)) for k,v in mag.items() if len(v)>1]
    extra=[('Naptár: %d nap buborékja'%n,bad+pg._e)]
    # gyors lapozás évhatáron: az évszám nem váltogathat tovább magától
    pg2=new(88,full);pg2.evaluate("openKal()");pg2.wait_for_timeout(2600);z=pg2.evaluate("""async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms)),N=document.getElementById('knext'),P=document.getElementById('kprev'),Y=document.getElementById('kyr');let i=0;
      while(new Date(Y.textContent,0).getFullYear()===+Y.textContent&&!/január/i.test(document.getElementById('kttl').textContent)&&i++<12){P.click();await w(950)}
      for(const g of [120,300,60]){for(const b of [P,N,P,N,P,N]){b.click();await w(g)}}await w(2200);let c=0;const o=new MutationObserver(m=>c+=m.length);o.observe(Y,{childList:true,subtree:true,characterData:true});await w(2500);o.disconnect();return [Y.textContent,c]}""")
    extra.append(('Naptár: gyors lapozás évhatáron',([] if z[1]==0 and len(z[0])==4 else ['az évszám magától váltogat: %s'%z])+pg2._e));pg2.context.close()
    random.seed(3)
    for _ in range(200):
        a=random.random()
        if a<.72: pg.evaluate("n=>{var c=document.querySelectorAll('#kgr div.past[data-iso]');if(c.length)c[n%c.length].click()}",random.randrange(100))
        elif a<.86: pg.evaluate("document.getElementById(Math.random()<.6?'kprev':'knext').click()")
        else: pg.evaluate("document.getElementById('kdet').click()")
        pg.wait_for_timeout(random.choice([15,60,150,300,600]))
    pg.wait_for_timeout(2500);pg.evaluate("()=>document.getElementById('kdet').click()");pg.wait_for_timeout(1500)
    r=pg.evaluate("()=>[document.getElementById('kdet').classList.contains('on')?1:0,document.querySelectorAll('#kal .box>i').length,document.querySelectorAll('#kgr .sel').length,+getComputedStyle(document.getElementById('kgr')).opacity]")
    extra.append(('Naptár: 200 gyors nyomás',([] if r==[0,0,0,1] else ['beragadt: %s'%r])+pg._e));pg.context.close()
    # --- rejtett védőzóna: 28 px-en belül nem zár, távolabb igen
    for nm,op,card,on in (('Naptár',"openKal()",'#kal .box',"document.getElementById('kal').classList.contains('on')"),('Kontroll',"document.getElementById('fntop').click()",'#bsheet .sh',"document.getElementById('bsheet').classList.contains('on')")):
        pg=new(0,{});e=[];pg.evaluate(op);pg.wait_for_timeout(3000)
        x,y=pg.evaluate("q=>{var r=document.querySelector(q).getBoundingClientRect();return [r.left+r.width/2,r.bottom]}",card)
        pg.touchscreen.tap(x,y+20);pg.wait_for_timeout(2600)
        if not pg.evaluate(on): e.append('20 px-re mellé koppintva bezárt')
        pg.touchscreen.tap(x,y+45);pg.wait_for_timeout(2800)
        if pg.evaluate(on): e.append('45 px-re koppintva nem zárt be')
        extra.append(('Védőzóna: '+nm,e+pg._e));pg.context.close()
    # --- mentés: beírás -> MENTÉS -> tároló -> újranyitás -> naptár
    for k,day in (('Push',0),('Pull',1),('Legs',2)):
        pg=new(day,allBM(9));e=[];lo=k.lower()
        pg.evaluate("k=>document.querySelector('#view-launcher .day[data-target='+k+']').click()",lo);pg.wait_for_timeout(3000)
        SAVE="k=>document.querySelector('#view-'+k+' [data-role=save]').click()";GET="k=>JSON.parse(localStorage.getItem(k+'log.hist')||'[]')"
        pg.evaluate(SAVE,lo);pg.wait_for_timeout(400)
        if pg.evaluate(GET,lo): e.append('üresen is mentett')
        pg.evaluate("""k=>{var v=document.getElementById('view-'+k),S=(n,x)=>{n.value=x;n.dispatchEvent(new Event('input',{bubbles:true}))};S(v.querySelector('[data-role=st]'),'17:00');
          v.querySelectorAll('.wr input').forEach((n,i)=>S(n,(40+i*2.5+'').replace('.',',')));v.querySelectorAll('.row[data-k] input').forEach(n=>S(n,n.dataset.f==='r'?'9':'2'))}""",lo);pg.wait_for_timeout(300)
        pg.evaluate(SAVE,lo);pg.wait_for_timeout(1200);h=pg.evaluate(GET,lo)
        if len(h)!=1 or h[0]['date']!=iso(day): e.append('nem mentett jól: %s'%str(h)[:120])
        else:
            want=sum(x[1] for x in ex[k])
            if len(h[0]['s'])!=want: e.append('sorozatok: %d a %d helyett'%(len(h[0]['s']),want))
            if any(x['r']!='9' or x['i']!='2' for x in h[0]['s'].values()) or h[0]['w'].get('1')!='42.5': e.append('rossz érték a mentésben')
        pg.evaluate("k=>{const n=document.querySelector('#view-'+k+' .row[data-k] input');n.value='8';n.dispatchEvent(new Event('input',{bubbles:true}))}",lo);pg.wait_for_timeout(200)
        pg.evaluate(SAVE,lo);pg.wait_for_timeout(500)
        if not pg.evaluate("k=>!!document.querySelector('#view-'+k+' [data-role=ovyes]')",lo): e.append('nem kérdez rá a felülírásra')
        pg.reload();pg.wait_for_timeout(4300)
        if pg.evaluate(GET,lo)!=h: e.append('újranyitás után más az adat')
        extra.append(('Mentés: '+k,e+pg._e));pg.context.close()
    # --- napló: dupla Mentés nem kérdez rá
    pg=new(0,{});e=[];pg.evaluate("document.querySelector('#view-launcher .day[data-target=push]').click()");pg.wait_for_timeout(3000)
    pg.evaluate("()=>{var v=document.getElementById('view-push'),S=(n,x)=>{n.value=x;n.dispatchEvent(new Event('input',{bubbles:true}))};S(v.querySelector('[data-role=st]'),'17:00');v.querySelectorAll('.wr input').forEach(n=>S(n,'40'));v.querySelectorAll('.row[data-k] input').forEach(n=>S(n,n.dataset.f==='r'?'9':'2'))}")
    NM="[...document.querySelectorAll('#view-push .ex input')].filter(n=>n.value).length";n0=pg.evaluate(NM)
    for g in (150,700): pg.evaluate("document.querySelector('#view-push [data-role=save]').click()");pg.wait_for_timeout(g)
    if pg.evaluate("!!document.querySelector('#view-push [data-role=ovyes]')"): e.append('dupla Mentés után rögtön felülírást kérdez')
    if len(pg.evaluate("JSON.parse(localStorage.getItem('pushlog.hist')||'[]')"))!=1: e.append('dupla Mentés: nem egy edzés lett')
    OV="!!document.querySelector('#view-push [data-role=ovyes]')";SV="document.querySelector('#view-push [data-role=save]').click()"
    pg.wait_for_timeout(1300);pg.evaluate(SV);pg.wait_for_timeout(300)
    if pg.evaluate(OV): e.append('változatlan naplónál is kérdez')
    pg.wait_for_timeout(1300);pg.evaluate("()=>{const n=document.querySelector('#view-push .row[data-k] input');n.value='8';n.dispatchEvent(new Event('input',{bubbles:true}))}");pg.evaluate(SV);pg.wait_for_timeout(300)
    if not pg.evaluate(OV): e.append('megváltozott naplónál nem kérdez rá')
    extra.append(('Napló: dupla Mentés',e+pg._e));pg.context.close()
    # --- napló: elmentett edzés két nap múlva üres lappal nyílik, a nem mentett másnap magától elmentődik, „Emelhetsz” súlya beíródik
    FL="(all)=>{var v=document.getElementById('view-push'),S=(n,x)=>{n.value=x;n.dispatchEvent(new Event('input',{bubbles:true}))};S(v.querySelector('[data-role=st]'),'17:00');v.querySelectorAll('.wr input').forEach(n=>S(n,'40'));v.querySelectorAll('.row[data-k] input').forEach((n,i)=>{if(all||i<9)S(n,n.dataset.f==='r'?'9':'2')})}"
    CT="[...document.querySelectorAll('#view-push .row[data-k] input')].filter(n=>n.value).length"
    def nyit(pg): pg.evaluate("document.querySelector('#view-launcher .day[data-target=push]').click()");pg.wait_for_timeout(2600)
    e=[]
    for mentve in (True,False):
        for nap in (1,2,4):
            pg=new(0,{});nyit(pg);pg.evaluate(FL,mentve);n0=pg.evaluate(CT)
            if mentve: pg.evaluate("document.querySelector('#view-push [data-role=save]').click()");pg.wait_for_timeout(1400)
            pg.evaluate("document.querySelector('#view-push [data-back]').click()");pg.wait_for_timeout(1600);pg.evaluate("__ugr(%d*864e5)"%nap);nyit(pg)
            n=pg.evaluate(CT);u='%s, %d nap: '%('mentve' if mentve else 'nem mentve',nap)
            if n!=(0 if nap>1 else n0): e.append(u+'%d mező van kitöltve, volt %d'%(n,n0))
            h=pg.evaluate("JSON.parse(localStorage.getItem('pushlog.hist')||'[]').map(x=>Object.values(x.s).filter(y=>y.r).length)")
            if len(h)!=1 or h[0]!=(18 if mentve else 5): e.append(u+'a mentett edzés: %s sorozat'%h)
            e+=pg._e;pg.context.close()
    pg=new(0,{'teszt.on':'1'});nyit(pg)
    w=pg.evaluate("()=>[...document.querySelectorAll('#view-push section.ex')].map(x=>{const w=x.querySelector('.wr input'),n=x.querySelector('.row[data-k] input'),t=x.querySelector('.hs').textContent;n.value='9';n.dispatchEvent(new Event('input',{bubbles:true}));return [t,!!w.value]})")
    for t0,v in w:
        if v==t0.startswith('Vegyél'): e.append('súly az első ismétlés után: %s %s'%(t0,v))
    extra.append(('Napló: üres lap mentés után, félbehagyott edzés, Emelhetsz súlya',e+pg._e));pg.context.close()
    # --- főoldal: a mai edzés neve pirosan is ugyanott áll; 60 nap dátuma és napszáma helyes
    P0=[]
    for st in ({},{'cycle.miss':[iso(1)]}):
        pg=new(0,st);P0.append(pg.evaluate("()=>{const r=document.getElementById('footnote').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(x=>Math.round(x*2)/2)}"));e=[]
        for d in range(1,61):
            pg.evaluate("()=>{__ugr(24*3600e3);document.dispatchEvent(new Event('visibilitychange'))}");pg.wait_for_timeout(60);o=pg.evaluate("[todayIdx(),document.getElementById('todaydate').innerText.replace(/\\s+/g,' ').trim()]")
            if o[0]!=d or ' %d.'%int(iso(d)[-2:]) not in o[1] or iso(d)[:4] not in o[1]: e.append((d,o))
        extra.append(('Főoldal: 60 nap %s'%('csúszással' if st else ''),e[:3]+pg._e));pg.context.close()
    if P0[0]!=P0[1]: extra.append(('Főoldal: piros felirat helye',['elcsúszik: %s'%P0]))
    # --- csukható gyakorlatok
    for lo,day in (('push',0),('pull',1),('legs',2),('push',81)):
        pg=new(0,{'teszt.on':'1'}) if day<9 else new(day,full);e=[];pg.evaluate("k=>document.querySelector('#view-launcher .day[data-target='+k+']').click()",lo);pg.wait_for_timeout(3000)
        OP=lambda:pg.evaluate("k=>[...document.querySelectorAll('#view-'+k+' section.ex')].map((c,i)=>c.classList.contains('shut')?-1:i).filter(i=>i>=0)",lo)
        if OP()!=[]: e.append('új edzésnél nem mind csukva: %s'%OP())
        HG=lambda:pg.evaluate("async k=>{const w=ms=>new Promise(r=>setTimeout(r,ms)),S=[...document.querySelectorAll('#view-'+k+' section.ex')],a=[],b=[];for(const c of S){c.click();await w(2000);a.push(c.offsetHeight);b.push(...S.filter(x=>x!==c).map(x=>x.offsetHeight))}S[S.length-1].querySelector('h2').click();await w(2000);return [[...new Set(a)],[...new Set(b)]]}",lo)
        h=HG()
        if len(h[1])!=1 or max(h[0])>400: e.append('rossz táblamagasság: %s'%h)
        if OP()!=[]: e.append('a nyitott nevére koppintva nem csukódott be: %s'%OP())
        u=pg.evaluate("""async k=>{const w=ms=>new Promise(r=>setTimeout(r,ms)),S=[...document.querySelectorAll('#view-'+k+' section.ex')];let x=5,l=0;for(let i=0;i<40;i++){x=(x*1103515245+12345)&0x7fffffff;l=x%S.length;S[l].click();await w([0,40,150,400,700][x%5])}await w(2600);if(S[1].classList.contains('shut')){S[1].click();await w(1600)}
          return {nyitva:S.map((c,i)=>c.classList.contains('shut')?-1:i).filter(i=>i>=0),maradek:S.filter(c=>c.classList.contains('shutting')||c.style.overflow||c.getAnimations().length).length,minh:document.getElementById('view-'+k).style.minHeight,odo:document.querySelectorAll('#view-'+k+' section.shut .odo').length*0}}""",lo)
        if u['nyitva']!=[1] or u['maradek'] or u['minh']: e.append('gyors váltogatás után: %s'%u)
        # valódi beírás: az utolsó mező után a következő nyílik; a halvány szám nem számít értéknek
        F="(a)=>{const n=document.querySelectorAll(a[0])[a[1]];n.focus({preventScroll:true});n.value=a[2];n.dispatchEvent(new Event('input',{bubbles:true}))}"
        q='#view-%s section.ex:nth-of-type(2) '%lo;nn=pg.evaluate("q=>document.querySelectorAll(q+'.row[data-k] input').length",q)
        pg.evaluate(F,[q+'.wr input',0,'40']);pg.evaluate("q=>document.querySelector(q+'.row[data-k] input').focus()",q);pg.wait_for_timeout(1500)
        # az első ismétlés beírása közben (két számjegy) semmi nem mozdulhat; a bemelegítés végig ugyanolyan marad
        mz=pg.evaluate("async q=>{const n=document.querySelector(q+'.row[data-k] input'),o=[],t0=performance.now();let k=0;await new Promise(z=>(function f(){const t=performance.now()-t0;if(k<1||(k<2&&t>300)){k++;n.value='1'.repeat(k);n.dispatchEvent(new Event('input',{bubbles:true}))}o.push(n.getBoundingClientRect().top);t<1800?requestAnimationFrame(f):z()})());return Math.max(...o)-Math.min(...o)}",q)
        if mz>.5: e.append('az első ismétlésnél %.1f képpontot mozdul a mező'%mz)
        if pg.evaluate("q=>{const w=document.querySelector(q+'.warm');return !!w&&+getComputedStyle(w).opacity<.95}",q): e.append('a bemelegítés elhalványult')
        for i in range(1,nn): pg.evaluate(F,[q+'.row[data-k] input',i,'9' if day>9 or i%2==0 else '2'])
        pg.wait_for_timeout(3400)
        MID="k=>{const S=[...document.querySelectorAll('#view-'+k+' section.ex')],r=S.find(c=>!c.classList.contains('shut')).getBoundingClientRect(),a=safeT()+8,b=innerHeight-safeB()-8;return Math.abs(r.top+r.height/2-(a+b)/2)}"
        u=[OP(),pg.evaluate("document.getElementById('kpad').classList.contains('on')")]
        if u!=[[1],False]: e.append('az utolsó mező után (nyitva, billentyűzet): %s'%u)
        if pg.evaluate(MID,lo)>2: e.append('a billentyűzet után nem középen áll')
        # sima mozgás: nyitás, bemelegítés és régi edzés közben csak eltolás és áttűnés futhat (magasság- vagy top-animációtól az iPhone kockákat hagy ki), és a végén semmi nem ugorhat
        SM="""async([k,s])=>{const R=document.querySelector('#view-'+k),q=R.querySelector(s);if(!q)return [];q.click();const bad=new Set(),W=[...R.querySelectorAll('section.ex,.bar')],o=[];const chk=()=>document.getAnimations().forEach(a=>{if(a.animationName||a.transitionProperty||!a.effect.target.closest||!a.effect.target.closest('#view-'+k))return;a.effect.getKeyframes().forEach(f=>{for(const p of ['height','top','marginTop','marginBottom','maxHeight'])if(p in f)bad.add(p+' '+a.effect.target.className)})});const t0=performance.now();await new Promise(z=>(function f(){chk();o.push(W.map(e=>e.getBoundingClientRect().top));performance.now()-t0<3200?requestAnimationFrame(f):z()})());const e=o.slice(-24);const u=Math.max(...W.map((_,i)=>Math.max(...e.map(x=>x[i]))-Math.min(...e.map(x=>x[i]))));if(u>1)bad.add('a végén még mozog: '+u);if(R.querySelector('.fxb'))bad.add('ottmaradt réteg');return [...bad]}"""
        if pg.evaluate("k=>{const o=document.querySelector('#view-'+k+' .kor');return !o||o.open}",lo): e.append('a korábbi edzések nem csukva várnak')
        for sel in ('section.ex.shut','details.dynwarm summary','details.dynwarm summary','.kor>summary','.histitem summary','.histitem summary','.kor>summary'):
            m=pg.evaluate(SM,[lo,sel]);pg.wait_for_timeout(1500)
            if m: e.append('nem sima mozgás (%s): %s'%(sel,m))
        for j in range(pg.evaluate("k=>document.querySelectorAll('#view-'+k+' section.ex').length",lo)-1,-1,-1):
            pg.evaluate("a=>document.querySelectorAll('#view-'+a[0]+' section.ex')[a[1]].click()",[lo,j]);pg.wait_for_timeout(2000);m=pg.evaluate(MID,lo)
            if m>2: e.append('%d. gyakorlat nyitva nem középen: %.1f'%(j+1,m))
        pg.evaluate("q=>document.querySelector(q).click()",q);pg.wait_for_timeout(2000)
        if pg.evaluate("q=>{const w=document.querySelector(q+'.warm');return !!w&&!w.offsetHeight}",q): e.append('a bemelegítés újranyitáskor eltűnt')
        pg.evaluate(F,[q+'.row[data-k] input',0,'8']);pg.wait_for_timeout(3000)
        if OP()!=[1]: e.append('kész gyakorlat javítása közben magától becsukódott: %s'%OP())
        pg.evaluate("k=>document.querySelector('#view-'+k+' [data-role=save]').click()",lo);pg.wait_for_timeout(300)
        if pg.evaluate("k=>[...document.querySelectorAll('#view-'+k+' section.ex')].filter(c=>c.querySelector('.invalid')).length",lo)!=pg.evaluate("k=>document.querySelectorAll('#view-'+k+' section.ex').length",lo)-1: e.append('a halvány számokat beírtnak vette mentéskor')
        extra.append(('Csukható gyakorlatok: %s %s'%(lo,'deload' if day>9 else ''),e+pg._e));pg.context.close()
    # --- beírás sorrendje: ismétlés → RIR, törléskor RIR → ismétlés; félbehagyott edzés ott nyílik, ahol tartott
    pg=new(0,{});nyit(pg);e=[];pg.evaluate("document.querySelector('#view-push section.ex').click()");pg.wait_for_timeout(1500)
    AK=lambda:pg.evaluate("()=>{const c=__kpAct(),r=document.querySelector('#view-push .row[data-k=\"0-0\"]');return (c?c.dataset.f:'-')+' '+[...r.querySelectorAll('input')].map(n=>n.value||'_').join('/')}")
    def tp(f): pg.locator('#view-push .row[data-k="0-0"] input[data-f=%s]'%f).tap();pg.wait_for_timeout(700)
    def gb(k,w=200): pg.locator('#kpad [data-k="%s"]'%k).tap();pg.wait_for_timeout(w)
    o=[]
    for f in (lambda:tp('i'),lambda:(gb('1'),gb('0',1300)),lambda:gb('3'),lambda:tp('r'),lambda:gb('del'),lambda:gb('2'),lambda:(gb('del'),gb('del')),lambda:gb('del')): f();o.append(AK())
    if o!=['r _/_','i 10/_','i 10/3','i 10/3','i 10/_','i 10/2','r 1/_','r _/_']: e.append('a sorrend nem jó: %s'%o)
    extra.append(('Napló: ismétlés és RIR sorrendje',e+pg._e));pg.context.close()
    # --- Edzésidő és Vége: Edzésidő halványan a múltkori, a 10. perctől az új; Vége: vonal
    pg=new(0,{'teszt.on':'1'});nyit(pg);e=[];DS=lambda:pg.evaluate("()=>{const d=document.querySelector('#view-push [data-role=dursum]');return [!!d.querySelector('i'),d.textContent]}")
    a=DS();g=pg.evaluate("getComputedStyle(document.querySelectorAll('#view-push .top .pkf')[2],'::before').content")
    if not a[0] or not a[1][0].isdigit() or '—' not in g: e.append('halvány edzésidő vagy vonal hiányzik: %s %s'%(a,g))
    pg.evaluate("__ugr(8*60e3)");pg.wait_for_timeout(6500);a=DS()
    if not a[0]: e.append('8 percnél már számol: %s'%a)
    pg.evaluate("__ugr(3*60e3)");pg.wait_for_timeout(6500);a=DS()
    if a!=[False,'11perc']: e.append('11 perc után nem az új számol: %s'%a)
    extra.append(('Napló: múltkori és új edzésidő',e+pg._e));pg.context.close()
    e=[]
    for i,kesz,var in ((0,True,1),(4,False,4)):
        pg=new(0,{});nyit(pg);pg.evaluate("([i,k])=>{const c=document.querySelectorAll('#view-push section.ex')[i],S=(n,x)=>{n.value=x;n.dispatchEvent(new Event('input',{bubbles:true}))};S(c.querySelector('.wr input'),'40');[...c.querySelectorAll('.row[data-k] input')].forEach((n,j)=>{if(k||!j)S(n,n.dataset.f==='r'?'9':'2')})}",[i,kesz]);pg.wait_for_timeout(1500)
        pg.reload();pg.wait_for_timeout(4300);nyit(pg);g=pg.evaluate("[...document.querySelectorAll('#view-push section.ex')].map((c,i)=>c.classList.contains('shut')?-1:i).filter(i=>i>=0)")
        if g!=[var]: e.append('%d. gyakorlat %s: nyitva %s'%(i+1,'kész' if kesz else 'félkész',g))
        e+=pg._e;pg.context.close()
    extra.append(('Napló: félbehagyott edzés ott nyílik, ahol tartott',e))
    # --- a kezdőnap előttről maradt adat nem zavarhat be
    old=(S0-timedelta(6)).isoformat();y=(S0-timedelta(1)).isoformat()
    pg=new(0,{'body.w':{old:132},'body.m':{old:{'bk':35.3}},'body.last':{'on':y,'d':0,'m':''},'cycle.miss':[y],'cycle.fwd':[old]})
    e=[];r=pg.evaluate("()=>[todayIdx(),plan(20).slice(0,9).join(),plan(20).slice(9,18).join(),SLOT.join(),document.getElementById('footnote').textContent.replace(/\\s+/g,' ').trim(),document.getElementById('fntop').textContent.trim()]")
    if r[0]!=0 or r[1]!=r[3] or r[2]!=r[3] or 'Push' not in r[4] or 'Kontroll' not in r[5]: e.append(str(r))
    pg.evaluate("document.getElementById('fntop').click()");pg.wait_for_timeout(3000)
    v=pg.evaluate("()=>[...document.querySelectorAll('#bsheet .tch button em')].map(x=>x.textContent.trim())")
    if len(v)!=7 or any(x!='–' for x in v): e.append('régi mérés látszik: %s'%v)
    extra.append(('Első nap, régi adatokkal: '+' | '.join(map(str,r[4:])),e+pg._e));pg.context.close()
    # --- Kontroll: dupla koppintás a MENTÉS-re, ±10%-os szalag
    pg=new(36,{'body.m':{iso(0):{'bk':36,'jk':36.5,'me':104,'de':88,'co':59,'va':39}},'body.w':{iso(i):82 for i in range(0,36,9)}});e=[]
    pg.evaluate("document.getElementById('fntop').click()");pg.wait_for_timeout(3000)
    l=pg.evaluate("[...document.querySelectorAll('#bsheet .ttk span')].map(x=>+x.textContent)")
    if (l[0],l[-1])!=(70,95): e.append('a ±10%%-os szalag nem jó: %s-%s'%(l[0],l[-1]))
    q=pg.evaluate("()=>{var r=document.querySelector('#bsheet .save').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}")
    PL=lambda:pg.evaluate("document.querySelector('#bsheet .tpm[data-s=\"1\"]').click()");RED=lambda:pg.evaluate("document.querySelectorAll('#bsheet .tch .miss').length")
    PL();pg.touchscreen.tap(*q);pg.wait_for_timeout(180);pg.touchscreen.tap(*q);pg.wait_for_timeout(300)
    if iso(36) not in pg.evaluate("localStorage.getItem('body.w')"): e.append('az átállított súly nem mentődött')
    if iso(36) in pg.evaluate("localStorage.getItem('body.m')"): e.append('dupla koppintás a következőt is mentette')
    pg.wait_for_timeout(700);pg.touchscreen.tap(*q);pg.wait_for_timeout(300)
    if RED()!=6 or iso(36) in pg.evaluate("localStorage.getItem('body.m')"): e.append('amihez nem nyúlt, nem mind villant pirosan (vagy elmentődött)')
    pg.wait_for_timeout(300);C1=lambda k:pg.evaluate("k=>document.querySelector('#bsheet [data-k='+k+']').click()",k);C1('bk');PL();pg.evaluate("document.querySelector('#bsheet .tpm[data-s=\"-1\"]').click()");pg.touchscreen.tap(*q);pg.wait_for_timeout(300)
    if iso(36) not in pg.evaluate("localStorage.getItem('body.m')"): e.append('a hozzányúlt, de változatlan méret nem mentődött')
    pg.wait_for_timeout(900);C1('va');PL();n0=pg.evaluate("document.querySelectorAll('#bsheet .tch .ok').length")
    for g in (160,250,140,270,130,120): pg.touchscreen.tap(*q);pg.wait_for_timeout(g)
    n1=pg.evaluate("document.querySelectorAll('#bsheet .tch .ok').length")
    if n1!=n0+1: e.append('koppintás-sorozat %d csempét mentett 1 helyett'%(n1-n0))
    extra.append(('Kontroll: dupla koppintás, ±10%-os szalag',e+pg._e));pg.context.close()
    # --- Kontroll: egy MENTÉS minden átállított csempét elment, kilépéskor szól
    MM={iso(0):{'bk':36,'jk':36.5,'me':104,'de':88,'co':59,'va':39}};C=lambda q:pg.evaluate("q=>document.querySelector('#bsheet '+q).click()",q)
    ON=lambda:pg.evaluate("document.getElementById('bsheet').classList.contains('show')&&document.querySelector('#bsheet .sh').getAnimations().length===0")
    pg=new(36,{'body.m':MM,'body.w':{iso(i):82 for i in range(0,37,9)}});e=[];pg.evaluate("document.getElementById('fntop').click()");pg.wait_for_timeout(3500)
    for k in ('jk','me'): C('[data-k=%s]'%k);C('.tpm[data-s="1"]')
    C('[data-k=de]');C('.dim');pg.wait_for_timeout(150)
    if not ON(): e.append('mentetlen értékkel elsőre bezárt')
    C('.save');pg.wait_for_timeout(200);g=pg.evaluate("JSON.parse(localStorage.getItem('body.m'))").get(iso(36))
    if g!={'jk':36.6,'me':104.1}: e.append('nem a két átállítottat mentette: %s'%g)
    g=pg.evaluate("[...document.querySelectorAll('#bsheet .tch button')].filter(x=>x.classList.contains('miss')).map(x=>x.dataset.k).sort().join()")
    if g!='bk,co,de,va': e.append('mentés után nem a maradék villan pirosan: %s'%g)
    g=pg.evaluate("['me','de'].map(k=>{const c=getComputedStyle(document.querySelector('#bsheet [data-k='+k+']'),'::after');return [c.animationName,c.animationDuration,c.animationIterationCount,+c.opacity]})")
    if [x[0] for x in g]!=['ksav','kmiss'] or g[0][1:3]!=g[1][1:3] or abs(g[0][3]-g[1][3])>.03: e.append('a kék és a piros nem egy ütemben villan: %s'%g)
    ON2=lambda:pg.evaluate("document.querySelector('#bsheet .tch .on').dataset.k")
    o1=ON2();pg.wait_for_timeout(3300);o2=ON2()
    if o1!='de': e.append('a keret nem a piros után lép tovább: %s %s'%(o1,o2))
    BG=lambda:(pg.evaluate("()=>{const r=document.querySelector('#bsheet .tbig').getBoundingClientRect();window.__bg=[r.left+r.width/2,r.top+r.height/2]}"),pg.touchscreen.tap(*pg.evaluate("window.__bg")),pg.wait_for_timeout(120))
    CH=lambda:pg.evaluate("document.querySelector('#bsheet [data-k=de]').classList.contains('ch')")
    C('[data-k=de]');BG();a1=CH();BG();a2=CH();BG();a3=CH();pg.wait_for_timeout(800);C('.save');pg.wait_for_timeout(200)
    g=pg.evaluate("JSON.parse(localStorage.getItem('body.m'))").get(iso(36))
    if [a1,a2,a3]!=[True,False,True] or g!={'jk':36.6,'me':104.1,'de':88}: e.append('nagy számra koppintás: %s %s'%([a1,a2,a3],g))
    for k in ('w','bk','co','va'):
        if pg.evaluate("k=>!document.querySelector('#bsheet [data-k='+k+']').classList.contains('ok')",k): C('[data-k=%s]'%k);C('.tpm[data-s="1"]')
    pg.wait_for_timeout(3000);C('.save');pg.wait_for_timeout(3000);b0=pg.evaluate("localStorage.getItem('body.m')+localStorage.getItem('body.w')");C('.save');pg.wait_for_timeout(2600)
    # ha már minden megvan, a következő MENTÉS bezárja a lapot, és az adat nem változik
    if b0!=pg.evaluate("localStorage.getItem('body.m')+localStorage.getItem('body.w')"): e.append('a záró MENTÉS módosította az adatot')
    if pg.evaluate("document.getElementById('bsheet').classList.contains('on')"): e.append('minden mentve: a következő MENTÉS nem zárta be')
    extra.append(('Kontroll: több csempe egy mentéssel, kilépés',e+pg._e));pg.context.close()
    pg=new(9,{'body.m':MM,'body.w':{iso(0):80}});e=[];pg.evaluate("document.getElementById('fntop').click()");pg.wait_for_timeout(3500);C('.tpm[data-s="1"]');C('.dim');pg.wait_for_timeout(700)
    if not ON(): e.append('súlynapon elsőre bezárt')
    C('.save');pg.wait_for_timeout(200)
    if pg.evaluate("JSON.parse(localStorage.getItem('body.w'))").get(iso(9))!=80.1: e.append('a súly nem mentődött')
    extra.append(('Kontroll: csak testsúlyos nap',e+pg._e));pg.context.close()
    # --- két gyors koppintás a főoldalon: csak egy dolog nyílhat
    e=[];Z=['#fntop','#todaydate','#view-launcher .day','#footnote']
    for x,y in itertools.permutations(Z,2):
        pg=new(0,{});pg.evaluate("([a,b])=>{document.querySelector(a).click();setTimeout(()=>document.querySelector(b).click(),120)}",[x,y]);pg.wait_for_timeout(3500)
        n=pg.evaluate("()=>['kal','bsheet'].filter(i=>document.getElementById(i).classList.contains('on')).length+[...document.querySelectorAll('main.daylog,#view-cycle')].filter(v=>getComputedStyle(v).display!=='none').length")
        if n!=1 or pg._e: e.append('%s + %s: %d nyílt %s'%(x,y,n,pg._e))
        pg.context.close()
    extra.append(('Főoldal: két gyors koppintás',e))
    # --- éjfél nyitott appal
    pg=new(0,{});pg.evaluate("__ugr(6.1*3600e3)");pg.wait_for_timeout(21000);t=pg.evaluate("document.getElementById('todaydate').textContent+document.getElementById('footnote').textContent")
    extra.append(('Éjfél nyitott főoldallal',([] if 'Pull' in t else [t])+pg._e));pg.context.close()
    b.close()
hib=[x for x in out if x[4]]+[x for x in extra if x[1]]
for nm,e in extra: print(('HIBA: ' if e else 'jó: ')+nm,e or '')
print('%d állapot lefotózva, ebből hibás: %d'%(len(out),sum(1 for x in out if x[4])));print('KÉPEK:',KEP);print('EREDMÉNY:','MINDEN JÓ' if not hib else '%d HIBA'%len(hib));sys.exit(1 if hib else 0)
