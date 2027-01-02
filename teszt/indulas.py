"""Az éles indulás ellenőrzése: python3 teszt/indulas.py [kepek_mappa]
Próbaadat egyszer törlődik, január 1. kimaradt, utána semmi nem törlődik többé."""
import json,os,sys
from playwright.sync_api import sync_playwright
import http.server,threading,functools
GY=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
SZ=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=GY));threading.Thread(target=SZ.serve_forever,daemon=True).start()
# webcímen, nem fájlként: a fájlként nyitott lapoknak a Chrome néha külön, üres tárolót ad
U='http://127.0.0.1:%d/index.html'%SZ.server_address[1];KI=sys.argv[1] if len(sys.argv)>1 else '/tmp'
S={"0-0":{"r":"5","i":"5"}};PR={'pushlog.hist':[{"date":"2026-12-18","st":"20:54","en":"04:46","dur":"472","s":S,"w":{"0":"5"}},{"date":"2027-01-02","st":"12:58","en":"13:59","dur":"61","s":S,"w":{"0":"5"}}],'pushlog.draft':{"date":"2027-01-02","st":"12:58","s":S,"w":{"0":"5"}},'pushlog.opened':'1','body.w':{"2026-12-27":80},'body.m':{"2026-12-27":{"kar":40}},'cycle.miss':["2026-12-30"],'cycle.fwd':["2026-12-31"],'kijelzo':{"a":1}}
OK=[]
def C(n,f,i=''): OK.append(bool(f));print('JÓ  ' if f else 'HIBA',n,'' if f else i)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def nyit(st,ora,c=None):
        c=c or b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True);pg=c.new_page();pg.e=[];pg.on('pageerror',lambda x:pg.e.append(str(x)))
        pg.add_init_script("(function(){var RD=Date,off=new RD('%s').getTime()-RD.now();function D(){var a=arguments;if(!(this instanceof D))return new RD(RD.now()+off).toString();return a.length?new (Function.prototype.bind.apply(RD,[null].concat([].slice.call(a)))):new RD(RD.now()+off)}D.prototype=RD.prototype;D.now=function(){return RD.now()+off};D.parse=RD.parse;D.UTC=RD.UTC;window.Date=D;var s=%s;if(s&&!localStorage.getItem('__s')){for(var k in s)localStorage.setItem(k,typeof s[k]==='string'?s[k]:JSON.stringify(s[k]));localStorage.setItem('__s','1')}document.addEventListener('DOMContentLoaded',function(){var r=document.documentElement.style;r.setProperty('--sat','59px');r.setProperty('--sab','34px')})})()"%(ora,json.dumps(st)))
        pg.goto(U);pg.wait_for_timeout(4500);return pg
    T="()=>{const o={};for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);o[k]=localStorage.getItem(k)}return o}"
    for nev,st in (('próbaadattal',PR),('üres telefonon',None)):
        pg=nyit(st,'2027-01-02T18:00:00');t=pg.evaluate(T)
        C(nev+': csak az induló adat maradt',sorted(k for k in t if k.split('.')[0] in('pushlog','pulllog','legslog','body','cycle'))==['cycle.miss'] and json.loads(t['cycle.miss'])==['2027-01-01'] and t.get('app.indult')=='2027-01-01',t)
        if st: m=json.loads(t['proba.masolat']);C('másolat teljes',sorted(m)==sorted(k for k in PR if k!='kijelzo'),m.keys());C('kijelző adata megmaradt','kijelzo' in t)
        print('   terv:',pg.evaluate("plan(17).map((x,i)=>shortDate(i)+' '+(x==='K'?'KIMARADT':x||'pihenő')).join(', ')"));print('   deload:',pg.evaluate("[deloadIn(),isDeload('2027-01-02','Push')]"))
        print('   főoldal:',pg.evaluate("[document.querySelector('#fntop')?.innerText,document.querySelector('#todaydate').innerText,document.querySelector('#footnote').innerText].map(x=>(x||'').replace(/\\s+/g,' '))"));pg.screenshot(path=KI+'/ind_fo.png')
        # igazi edzés mentése, majd újraindítás: semmi nem tűnhet el
        pg.evaluate("document.querySelector('#view-launcher .day[data-target=push]').click()");pg.wait_for_timeout(3200);pg.screenshot(path=KI+'/ind_push.png')
        C('napló üres, nincs korábbi',pg.evaluate("document.querySelector('#view-push .kor').hidden&&![...document.querySelectorAll('#view-push .row[data-k] input,#view-push .wr input')].some(n=>n.value)"))
        pg.evaluate("()=>{const S=(n,x)=>{n.value=x;n.dispatchEvent(new Event('input',{bubbles:true}))};document.querySelectorAll('#view-push section.ex').forEach((c,q)=>{S(c.querySelector('.wr input'),String(40+q));c.querySelectorAll('.row[data-k] input').forEach(n=>S(n,n.dataset.f==='r'?'9':'2'))});const E=document.querySelector('#view-push [data-role=en]');E.value='19:10';E.dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('#view-push [data-role=save]').click()}");pg.wait_for_timeout(1500)
        a=pg.evaluate(T);C('igazi edzés elmentve',len(json.loads(a.get('pushlog.hist','[]')))==1,a.get('pushlog.hist'))
        for d in ('2027-01-02T20:00:00','2027-01-03T09:00:00','2027-02-10T09:00:00'):
            q=nyit(None,d,pg.context);z=q.evaluate(T);('pushlog.hist' in z) or print('HIÁNY',d,'régi lap:',sorted(pg.evaluate(T)),'új lap:',z);C('újranyitva '+d[:10]+': az edzés megvan',z['pushlog.hist']==a['pushlog.hist'] and z['cycle.miss']==a['cycle.miss'] and z.get('proba.masolat')==a.get('proba.masolat'),z)
            if d[8:10]=='03':
                q.screenshot(path=KI+'/ind_3.png');q.evaluate("openKal()");q.wait_for_timeout(2800);q.screenshot(path=KI+'/ind_kal.png')
            C('nincs kódhiba',not q.e,q.e);q.close()
        if st is None:
            pg.evaluate("document.querySelector('#view-push [data-back]').click()");pg.wait_for_timeout(2500);pg.evaluate("document.querySelector('#footnote').click()");pg.wait_for_timeout(3000);pg.screenshot(path=KI+'/ind_vesz.png')
        C('nincs kódhiba',not pg.e,pg.e);pg.context.close()
    IG={'pushlog.hist':[{"date":"2027-01-06","st":"18:00","en":"19:00","dur":"60","s":S,"w":{"0":"5"}}],'body.w':{"2027-01-06":80}}
    for nev,st,ora in (('zár: január 2. utáni edzés',IG,'2027-01-07T18:00:00'),('zár: elmúlt január 9.',dict(PR),'2027-01-20T18:00:00'),('zár: már lefutott (van másolat)',dict(PR,**{'proba.masolat':{}}),'2027-01-02T18:00:00')):
        pg=nyit(st,ora);t=pg.evaluate(T);C(nev+' → nem töröl',all(k in t for k in st) and [h['date'] for h in json.loads(t['pushlog.hist'])]==[h['date'] for h in st['pushlog.hist']] and t.get('app.indult'),t);pg.context.close()
    print('EREDMÉNY:','MINDEN JÓ' if all(OK) else 'VAN HIBA',len(OK));b.close()
