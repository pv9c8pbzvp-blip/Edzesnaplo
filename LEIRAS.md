# Edzésnapló – leírás annak, aki először látja (ember vagy AI)

Magyar nyelvű, egyfájlos edzésnapló iPhone-ra (kezdőképernyős webapp). Egyetlen felhasználója van, iPhone 15 Pro-n.
**Az app 2027-01-02 óta élesben megy, a tárolóban igazi adat van: törölni, átnevezni, átalakítani csak a felhasználó kifejezett engedélyével szabad.** Ezt a fájlt minden viselkedést érintő módosításnál frissíteni kell.

## 1. Szabályok, mielőtt bármihez nyúlsz
1. **Feltölteni (push) és törölni csak a felhasználó kifejezett igenje után szabad.** A `main` ágra feltöltött változat azonnal az élő app.
2. Minden feltöltés előtt fusson le: `python3 teszt/ellenorzes.py`. Csak „MINDEN JÓ” után kérj engedélyt.
3. Egyszerű, rövid magyar mondatokban írj a felhasználónak. Ne adj neki végigpróbálandó listát.
4. Ami csak iPhone-on látszik, azt ne nevezd késznek gépi teszt alapján. Kérj képernyőfelvételt, és nézd meg kockánként.
5. A főoldal elemeinek helye és a kinézet (lámpafény felülről, üveggombok) eldöntött dolog. Ne változtasd meg kérés nélkül.
6. Színek: fekete #000, platina #D6DCE4, jégkék #96C8FF (a naplók tippjei is), piros #FF5464, zöld #1FB58A. A bemelegítés türkiz (#6FD6CC), a Zone 2 színe is ez a türkiz, a Tempóé a jégkék, mindenhol (Naptár, buborék, Vészüzemmód); a főoldalon a mai edzés neve mindig platina.

## 2. Fájlok
- `index.html` – az egész app (kinézet, HTML, működés). A tetején tartalomjegyzék van, minden rész kereshető fejléccel kezdődik („JS 4 ·”).
- `teszt/ellenorzes.py` – a teljes gépi ellenőrzés.
- `LEIRAS.md` – ez a fájl.

## 3. A terv logikája (JS 2 · ADAT)
- **Kezdőnap:** `CYCLE_START`, a kódban rögzítve: **2027-01-01, ez az igazi kezdőnap**, január 1. kimaradt nap (`cycle.miss`), az első Push január 2.; a kezdőnap előtti adatokat az app nem veszi figyelembe.
- **Éles indulás:** az első indításkor készülékenként egyszer (`app.indult`) az app letörli a próbaadatokat (másolat: `proba.masolat`), és beírja január 1-jét kimaradtnak. Nem töröl, ha a másolat már megvan, ha elmúlt 2027-01-09, vagy ha van január 2. utáni edzés. Biztonsági mentés visszatöltésekor az `app.indult` is kell, különben újra lefutna.
- **9 napos ciklus:** Push, Pull, Legs, pihenő, Push, Zone 2, Pull, Tempó, pihenő (`SLOT`).
- **`plan(n)`** a kezdőnaptól minden alkalommal újraszámolja a tervet a kimaradt és az előre dolgozott napokból. A terv nincs elmentve, csak ez a két lista.
- **Kimaradt nap** (`cycle.miss`): az edzés nem vész el, a sor egy nappal csúszik. Ha már nem férne ki a ciklusban, a Zone 2 összeolvad a következő Pull-lal („Pull + Z2”).
- **Előre dolgozás** (`cycle.fwd`): pihenőnapon edzel, a pihenő „eltevődik”. A következő kimaradt nap ezt használja el, nem csúszik a terv.
- **Korlát:** legfeljebb 10 edzésnap lehet egymás után (`MAXRUN`).
- **Deload:** minden 10. ciklus. A súly 75% (fél kilóra kerekítve), gyakorlatonként eggyel kevesebb sorozat, nincs RIR.

## 4. Lapok
- **A főoldali gombok üvege:** `--g1`, `--g2`, `--g3`, veszteségmentes képek (`teszt/uveg.py`); sötét, vékony üveg egyetlen éllel, lefelé haladva gyengébben csillan.
- **A Naptár és a Kontroll üvege:** ugyanaz a sötét üveg, mint a gomboké, ugyanonnan (`TÁBLÁK ÜVEGE` rész a CSS-ben: `--kn`, `--kk`, `--ks`, `--cw`, `--cwo`, `--cc`, `--cco`, `--cr`, `--cm`), a táblák pontos méretében. Ha egy tábla mérete változik, a képet újra kell számolni. A naplók táblái még CSS-ből rajzolt üvegek.
- **Lapváltáskor a lámpa végig ég:** nyitáskor és visszalépéskor a `body.lvissza` osztály tartja égve a főoldal fényét, amíg a napló lapja előjön vagy eltűnik.
- **Indulás:** a `<head>` első stílusa és a `html.toltes` osztály miatt minden fekete, amíg az app be nem töltött (különben az intró előtt felvillanna az égő lámpa és a félkész főoldal). Az intró csak akkor indul, ha minden kód lefutott és a képek ki vannak csomagolva (`kesz`, legfeljebb 3 mp), így nem akad az elején. A nagy képek nem a `<head>`-ben vannak, hanem a főoldal kódja előtt (`<style id="kepek">`), hogy a fekete lap azonnal megjelenjen.
- **A lámpa képe:** `--lf`, veszteségmentes webp (`teszt/lampa.py 1.0 2.9`), saját finom szemcsével; az intró, a főoldal és a naplók ugyanezt használják, ezért a fal felülete végig egyforma.
- **Intro:** a lámpa neoncsőként gyullad ki: kettőt halványan pislant, aztán erősen felgyullad; a cső, a fal, a felirat és a fölötte lévő kék csík egyszerre világosodik (csökkentett mozgásnál villogás nélkül). Végig egyetlen felirat repül. A végén a főoldal fentről lefelé, sorban jön elő (1,2 mp). Kb. 3,3 mp, a felirat és a két vonal a főoldali helyére repül. Nem hagyható ki. Vészkijárat nincs, a felhasználó nem kérte.
- **Főoldal:** fent KONTROLL és/vagy DELOAD (ha mindkettő van, váltakozik), pontosan félúton a lámpa és a dátum fölötti vonal között, dátum (Naptár), három gomb (naplók), lent a mai nap száma és neve (Vészüzemmód). A mai név sötét, fémes piros, ha a terv csúszik, sötét, fémes zöld, ha előre dolgoztál. Az EDZÉSNAPLÓ felirat nem nyit semmit: a Fejlődés oldal ki van kapcsolva (`FEJ_OFF`).
- **Platina, két erősség:** az intró, a főoldal, a Naptár és a Kontroll platina feliratai 100%-osak (fontos) vagy 55%-osak (mellékes: elmúlt napok, a hét napjai, dátum, edzésidő, „kg”, a szalag számai, ±0,0). Pirosból és zöldből szándékosan két árnyalat van: a világosabb a Kontrollban és a Naptárban, a sötétebb a főoldalon.
- **Kártyák nyílása (Naptár, Kontroll):** az üveg képe mozgás közben nem nyomódik össze (`.hgt`, `--bh`): a kép felülről, a végleges méretében látszik, az alsó széle külön keskeny kép (`--knb`, `--kkb`, `--ksb`; ha `--kn`/`--kk`/`--ks` újraszámolódik, ezt is újra kell vágni: az alsó 78 képpont, fent 42 képponton át halványulva). A kártya csak kb. 40 px magasságtól látszik.
- **Közös tempó (`__mT`, 2026.12.31.):** Kontroll, Naptár és a nap részletei egy arányban mozognak: 0,25 mp + képpontonként 3,55 ezredmp (legalább 0,75 mp), a zárás ennek 85%-a. Záráskor a kártya 48 képpont magasság előtt elhalványul, mert lejjebb a sarkai egymásba érnének.
- **A naplóban is ez a tempó (2027.01.01.):** gyakorlatok, Korábbi edzések és egy régi edzés: a növekedésből számolt `__mT`; zárásnál 85%. A bemelegítés és a levezetés 1,15 mp. Az idő (Kezdés / Vége) kártyája (`#pk`) 330 × 330, a Kontroll üvegével (`--ks`), ugyanúgy nyílik kék csíkkal, mint a dátum naptára.
- **Nap részletei, nyitás:** 0,25 mp várakozás + a közös tempó szerinti idő, a szöveg a nyílással együtt dereng fel.
- **Naptár, részletek oszlopai:** a súlyok a tizedesvesszőnél, az ismétlések sorozatonként egymás alatt állnak, a név és a számok egy alapvonalon, a vonalak egész képpontos, egyforma távolságra. Ha egy edzésben van tizedes súly, mindenhol kiírja (13,0).
- **Naptár:** csak a múltbeli napok nyithatók, a mai pedig akkor, ha az edzése már el van mentve. A buborék mindig ugyanakkora, és a sorok mindig kitöltik: kevesebb gyakorlatnál magasabb sor és nagyobb betű (Pull 11,6, Push 10,4, Legs 10,1 px), deload Legsnél a legkisebb (9,5 px). Ugyanaz az edzés mindig egyforma méretű; betű csak akkor csökken, ha egy név nem férne ki. Az évszám gördülését csak a legutóbbi lapozás fejezheti be (`__tok`), különben gyors lapozásnál 2026 és 2027 között végtelenül váltogatna. Napról napra a buborék a pillanatnyi helyéről alakul át (`freeze`, `slideTo`).
- **Naplók (Push / Pull / Legs):** csak mára vagy tegnapra lehet menteni. Minden mező kötelező: súly 0–999,5 (tizedes csak ,5), ismétlés 1–999, RIR 0–10. Ugyanarra a napra újramentésnél rákérdez, de csak ha valami változott; változatlan naplónál nem kérdez és nem ír semmit. Minden edzés megmarad, a lapon az utolsó 5 látszik.
- **Kontroll:** ugyanúgy nyílik, csukódik és ugyanúgy mosódik el mögötte a főoldal, mint a Naptárnál. Testsúly 9 naponta. Méretek a kezdőnapon, a 36. napon, majd 45 naponta. A felirat addig marad kint, amíg nincs kitöltve, előre nem figyelmeztet. A MENTÉS minden átállított csempét egyszerre ment (részletek az 5. pontban).
- **Vészüzemmód:** Tegnap / Ma kimaradtnak jelölése nyomva tartással, pihenőnapon előre dolgozás.

## 5. Rejtett viselkedések (szándékosak, a képernyőn semmi nem jelzi őket)
- **28 px-es védőzóna a kártyák körül** (Naptár, dátumválasztó, Kontroll; `__nearCard`): ha kicsivel a kártya mellé koppintasz, nem zár be. Így egy félrenyúlás nem léptet ki. Bezárni ennél távolabb, a sötét háttérre koppintva lehet.
- **Naptár lapozása:** függőleges húzás, felfelé a következő hónap, lefelé az előző. A kezdőhónapnál korábbra és 12 hónapnál előbbre nem enged. Nyitott buboréknál nem lapoz.
- **Buborék bezárása:** a buborékra (a gyakorlatlistán kívül), a kiválasztott napra vagy a naptár üres részére koppintva.
- **MA felirat:** csak másik hónapban látszik, a mai hónapra visz vissza.
- **Főoldal:** egy koppintás után 0,9 mp-ig nem fogad újabbat, hogy ne nyíljon meg két lap. Az intro alatt semmi nem koppintható.
- **Mentett edzés törlése:** 5 mp nyomva tartás, majd további 2 mp piros kitöltés, utána rákérdez.
- **Csukható gyakorlatok (Push, Pull, Legs):** egyszerre legfeljebb egy gyakorlat van nyitva. Új edzésnél mind csukva; félbehagyott edzésnél az nyílik ki, ahol abbamaradt (ha az kész, a következő hiányos). A nyitott nevére koppintva becsukódik, így mind lehet csukva. A csukottra koppintva az nyílik ki, a sorrend nem kötött. A múltkori súly és ismétlés halványan a mezőkben áll (`placeholder`): sosem számít beírt értéknek, mentéskor a kitöltetlen mező ugyanúgy piros. A bemelegítés végig ugyanolyan: beíráskor nem halványul el, és újranyitáskor is ott van (a `dim` és `gone` osztálynak nincs látható hatása). Magától semmi nem nyílik és nem csukódik (a felhasználó kérése): az utolsó mező után kb. 1 mp-cel (1-es RIR-nél 1,7; ha a súly az utolsó, vagy kész gyakorlatban javítasz: 2,2) csak a billentyűzet megy le, a gyakorlat nyitva marad. A következőt semmi nem jelöli (a felhasználó kérése), csak a kész gyakorlat eredménye jégkék. Koppintásra a régi becsukódik (kéken ott marad az eredménye), az új kinyílik. A nyitott gyakorlat mindig a képernyő közepén áll (`cenY`, `root.__center`), billentyűzetnél a szabad hely közepén; a lap alján szükség szerint pótlék kerül (`--xp`). A lap megnyitásakor nincs görgetés: a fejléc látszik. **Minden nyílás és csukódás (gyakorlat, régi edzés, bemelegítés) és a billentyűzethez igazodás csak eltolással (transform) és áttűnéssel mozog** (`__fx`, `openEx`, `smoothToggle`, `glide`): a lap azonnal a végső elrendezésébe kerül, a doboz alját két egymás ellen csúszó réteg vágja. Magasság- vagy top-animációt ne használj: a 2026.12.28-i telefonfelvételen azzal minden 5-8. kocka kimaradt (a régi edzésnél a kockák 40%-a), eltolással egy sem. A bemelegítés záródása a nyitás fordítottja: alulról felfelé, soronként. A csukott hiányos gyakorlat mentéskor piros keretet kap. Deload napon nincs halvány szám.
- **A naplók kinézete (2026.12.30.):** a lenyitható részek a főoldali gombok üvegéből vannak (`--uv`, `--us`, `--ur`; mozgás közben a `.fxi`/`.fxf` rétegek rajzolják ugyanezt). A nyitott tábla akkora, amekkora a tartalma (bemelegítés nélkül alacsonyabb; 2026.12.31., a felhasználó kérésére). A sorozatok egymás mellett vannak (`.sets`): nagyban az ismétlés, alatta kicsiben a RIR, felirat nélkül. Minden betű vékony és lefelé halványul (soronkénti `mask`), kivéve a halvány régi számot. A beírt szám végig platina, csak a kék vonal jelzi, hol jár a beírás. Hiányzó adatnál a vonal és a csukott tábla széle piros. Az Edzésidőnél az első percig halványan a múltkori áll, 1 perctől az új számol élőben; a Végénél a beírásáig vagy a mentésig halványan a múltkori időpont. Egyik halvány szám sem számít beírt értéknek. A Dinamikus bemelegítés és a Levezetés nem tábla, hanem felirat, mint a főoldalon a KONTROLL. A fény az egész appban ugyanaz: vékony fényrúd közvetlenül az óra alatt, a fénye a falra esik, alul nincs fény (`--lf`, `--ln`, kiszámolt kép, `teszt/lampa.py` készíti; intró, főoldal, Naptár, Kontroll: `body::before`, naplók: `.lfeny`). Az iPhone az óra mögötti sávot (0–50 px) kb. felére sötétíti, ezért van a rúd alatta. A naplókban a fény csak a lap legtetején és legalján van, a lappal együtt gördül (`.lfeny`); a rögzített `body::before` fény a naplókban le van kapcsolva. Az utolsó tábla alatt akkora a hézag, mint a táblák között, a korábbi edzések üvege pedig fekete alapú, hogy a fény ne látsszon át rajta.
- **Egyforma betűk (2026.12.30.):** a főoldal, a Naptár, a Kontroll és az intró betűi és számai ugyanolyan vékonyak és fémesek (lefelé sötétednek, nem világítanak), mint a naplókban. A színek (edzéstípus, mai nap, módosított érték, piros) maradtak. A mai nap feliratánál a betű maga kapja az átmenetet, hogy a mögötte lévő nagy szám ne változzon.
- **Csukott gyakorlat (2026.12.30.):** csak szöveg, se tábla, se vonal; mindig csak a kinyitott gyakorlat üvegtábla. Nyitáskor az üveg lágyan felderül, csukáskor elhalványul. Ha mentéskor hiányzik adat, a csukott gyakorlat alatt piros vonal jelzi.
- **Korábbi edzések (2026.12.30.):** a naplók alján egyetlen üvegtábla (`details.kor`). Koppintásra kinyílik, benne az utolsó öt edzés csak szöveg; egy dátumra koppintva jön elő az aznapi edzés, és a tábla vele együtt nő. A napló minden megnyitásakor csukva van. Ha nincs mentett edzés, a tábla sincs ott.
- **Beírás sorrendje:** egy sorozatban előbb az ismétlés, utána a RIR. Amíg nincs ismétlés, a RIR-re koppintva is az ismétlés jön; ha mindkettő megvan, bárhova koppintva a RIR (`pair`). Törlésnél az üres RIR-ről a következő törlés átlép az ismétlésre.
- **Bemelegítés rúddal:** a kiírás `10 × rúd`, alatta a munkasúly százaléka (20 kg-mal számolva). az üres rúd kb. 20 kg, ezért a 20 kg vagy könnyebb százalékos lépések kimaradnak.
- **Üres lap, nem mentett edzés (2026.12.31.):** nincs Törlés gomb és nincs kérdés. Az elmentett edzés aznap és másnap a lapon marad (javítható), a 2. naptól a lap üres, friss tippekkel. Ami be van írva, de nincs elmentve, azt az app másnap, megnyitáskor magától elmenti arra a napra (`magatol`). Ha a tároló nem fogadja el, semmit nem dob el.
- **Üresen hagyott lap:** ha 10 percen belül kilépsz vagy bezárod az appot (`.seen`: mikor volt utoljára nyitva), és 5 percnél tovább nem jössz vissza, a nap és a kezdés is eltűnik. Másnapra mindig eltűnik. A telefon lezárása nem kilépés.
- **Vége (2027.01.01.):** mentésig vonal. Ha te mentesz, mindig a mostani idő. Ha az app ment magától, az utolsó gyakorlat utolsó RIR-jének (deloadnál ismétlésének) első beírása + 15 perc (`utolsoSzam`, `LEV`), ha az üres, az utoljára újonnan beírt szám (`.typed`) + 15 perc. Ez becsült (`be`): felül jégkék, alatta „becsült”, a Korábbi edzésekben csak jégkék. Ha a Végét az app írta (`ea`) és mentés után új szám került be, a következő mentés frissíti (`regiVeg`, `.ended`); a kézzel írthoz nem nyúl. A javítás nem számít új számnak (`.times`).
- **Edzésidő:** a 10. percig halványan a múltkori, onnan élőben. 8 óra fölött (pl. 18:00–17:30) vonal, és a mentés piros „Idő”-t jelez.
- **Időtartam kiírása:** 60 perctől „1 óra 40 perc” (`orap`), az Edzésidőnél és a Korábbi edzésekben is. A Korábbi edzések sorai oszlopokban állnak: dátum, D (deload), óra, perc, kezdés–vége (`hido`), egyforma széles számokkal; ha csak óra vagy csak perc van, az a két oszlop közepén áll.
- **Éjfél:** az Edzésidő éjfél után is számol, ha a lapot tegnap nyitottad meg (`most`), legfeljebb 8 óráig.
- **Üzenetek a MENTÉS alatt:** a „Hiányzik”, „Felülírod?” és „Törlöd?” egyforma dizájn, lágyan nyílik és csukódik, és ha lelógna, az oldal odacsúszik (`msgLat`).
- **Áthelyezés és törlés:** a lap megjegyzi, melyik nap alatt van elmentve (`sd`): átírt dátumnál az edzés átkerül, nem másolódik. Ha azt az edzést törlöd, ami a lapon van, a lap is kiürül.
- **Rudas gyakorlatok** (fekvenyomás, guggolás, román felhúzás): a bemelegítő és a deload súly 2,5 kg-ra kerekít, 20 kg a legkevesebb (`rud`).
- **Kék csík a 4 felső mezőnél:** a mezők közti igazi vonalról indul és oda ér vissza (`__vonal`): Dátum és Kezdés a bal, Vége a jobb vonal közepéről; addig az igazi vonal nem látszik (`vk`).
- **Egy korábbi edzés nyitása:** a képernyő a nyílással együtt lágyan lejjebb görget, hogy az egész edzés látszódjon (kérte vissza, 2027-01-02). Csukáskor a görgetés rögtön a végső helyre áll, nem rándul a végén (`mx`).
- **Eldöntve:** a dátum/idő kártyája csukáskor áttetsző maradhat, nem kell rajta változtatni.
- **Görgetés az iPhone-on:** a lap végén túlra kért görgetés ott túlszalad és visszaugrik (videó: 2027-01-02 12:58, 36 pont). Ezért minden magától görgetés a `__gor`-on megy át, ami a lap végénél megáll.
- **Visszajelzés:** sikeres mentéskor jégkék fény fut végig a gombon (`feny`), a „Hiányzik” lágyan nyílik és csukódik (`msgNyit`, `msgZar`). A naptár, dátum és idő zárásánál a csík a kártyával együtt indul vissza (`LS`). Az iPhone szürke koppintás-téglalapja a `html`-en kikapcsolva.
- **Kihagyott gyakorlat:** a „Hiányzik” alatt „Mentés így is” gomb (`__partOK`), ha csak gyakorlat hiányzik; a nem csinált gyakorlat nem kerül a mentésbe (`csakKesz`). A tipp és a halvány szám gyakorlatonként az utolsó teljes alkalomból jön (`kesz`, `lastReal`).
- **PPL-teszt csak az előnézetben:** `teszt/naplo_fej.js` (állítható óra) és `teszt/naplo_teszt.js` (14 helyzet).
- **„Emelhetsz” és nem nyúlsz a súlyhoz:** az első ismétlésnél a halvány, múltkori súly beíródik (`raiseW`). „Vegyél vissza” esetén és deloadnál nem.
- **Napló Mentés gombja:** mentés után 1,2 mp-ig nem fogad újabb nyomást (dupla koppintásnál ne kérdezzen rá rögtön a felülírásra).
- **Vészüzemmód gombjai (Tegnap / Ma / Pihenő):** nyomva tartás. Kb. 1,5 mp után elengedve is végigfut. Ugyanígy lehet visszavonni.
- **Kontroll, dupla koppintás:** mentés után 0,7 mp-ig nem ment újra, hogy a következő csempe régi értéke ne mentődjön el véletlenül.
- **Naptár- és Kontroll-kártya alapja:** 88%-os sötét alap van az üveg alatt, hogy a főoldal elmosott feliratai ne üssenek át foltként. A Naptárnál az elmosás erősítése nem segít, mert a `#kal` maga is `backdrop-filter`-es. A két kártya saját `backdrop-filter`-e ki van kapcsolva (a sötét alap alatt nem látszott, de kockánként újraszámolta), csak a háttér elmosása maradt. A kiválasztott csempe fénye külön rétegen (`::before`) az átlátszóságával úszik át, nem `box-shadow` átmenettel: így kevesebb a rajzolás energiatakarékos módban.
- **Kontroll, késői mérés:** az érték az esedékes naphoz kerül, nem a mérés napjához. Javítani csak aznap lehet. A csempén kék a szám, ha aznap hozzányúltak (átállított vagy már mentett), fehér, ha még nem. Hozzányúlásnak számít a +, a − és a szalag is, akkor is, ha a szám végül ugyanannyi maradt: így menthető a változatlan méret. Ugyanezt tudja a nagy számra koppintás is (középen, ±80 px): kékre vált, még egy koppintás visszavonja; átállított vagy már mentett számnál nem csinál semmit. Csak testsúlyos napon nincs csempeszám, ott maga a nagy szám lesz kék. A MENTÉS az összes átállítottat elmenti, amihez nem nyúltak, az mind pirosan villan és nem mentődik. Mentéskor a kék (mentett) és a piros (kimaradt) egyszerre, azonos ütemben villan: kétszer, 1,4 mp-enként (`ksav` és `kmiss` időzítése legyen mindig azonos). A keret csak a piros kialvása után (kb. 2,9 mp) úszik át a következő mentetlen csempére, ha közben nem nyúlt máshoz. Egy csempén sosem látszik egyszerre kék keret és piros villanás: ha épp a kiválasztott villan, a kerete addig elhalványul. Csempeváltáskor semmi nem ugrik: a keret 0,38, a nagy szám 0,56 mp alatt gördül a saját sávjában, mint a kilométeróra (későbbi csempére felfelé, korábbira lefelé), közben a vonalzó áttűnik. Ha már mind el van mentve, a MENTÉS nem ír semmit, csak mind a 7 csempe villan kéken; ha utána semmi nem változott, a következő MENTÉS bezárja a lapot. Ha a mentéssel lett meg minden, már a rákövetkező MENTÉS bezár. Mentetlen értékkel a kártya mellé koppintva először csak a MENTÉS villan fel, a következő koppintás (0,5 mp után) bezár, és a mentetlen érték elvész. Gyors koppintás-sorozat a MENTÉS-en csak egy csempét ment: a mentés után 0,7 mp-ig, utána pedig minden elnyelt koppintástól újabb 0,4 mp-ig nem ment (így az iPhone nagyítója sem ugrik fel). Kitöltés után a KONTROLL felirat aznap még kint marad, hogy javítani lehessen. A szalag első mérésnél a teljes tartományt mutatja (testsúly 50–150), utána az előző érték ±10%-át, ötösre kerekítve. Ez szándékos, ne vedd ki.

## 6. Tippek a naplóban (a legutóbbi, nem deload edzésből)
| Mi történt | Mit ír |
|---|---|
| minden sorozat elérte a felső határt, a RIR rendben | Emelhetsz |
| elérte, de a RIR túl alacsony volt | Ne emelj még |
| nem minden sorozat érte el a felső határt | Maradj ennél |
| egy-két sorozat az alsó határ alatt | Legközelebb érd el az alsó határt |
| minden sorozat az alsó határ alatt, vagy kétszer egymás után volt alatta ugyanazon a súlyon | Vegyél vissza |

## 7. Tárolt adatok (localStorage, csak a telefonon)
| Kulcs | Tartalom |
|---|---|
| `pushlog.hist`, `pulllog.hist`, `legslog.hist` | mentett edzések: `{date, st, en, dur, w:{gyakorlat: súly}, s:{"gyakorlat-sorozat": {w, r, i}}, dl}` (`r` ismétlés, `i` RIR, `dl` deload) |
| `pushlog.draft` stb. | félkész, még nem mentett napló |
| `cycle.miss`, `cycle.fwd` | kimaradt és előre dolgozott napok dátumai |
| `body.w`, `body.m` | testsúly és méretek dátum szerint (`bk` bal, `jk` jobb, `me` mellkas, `de` derék, `co` comb, `va` vádli) |
| `body.last` | az utolsó mérés napja |

A felhasználónak két ikonja van a telefonján, szándékosan. Mindegyik külön tárolja az adatait.

## 8. iPhone-hibák, amiket már megoldottunk – ne rontsd el újra
- **59 px-szel rövidebb képernyő:** az iPhone néha a valódinál kisebb magasságot mond. Teljes képernyőnél `window.__VH()` és a `--vhf` változó a helyes, nem az `innerHeight`.
- **Villogó alsó sáv:** ismétlődő (50 ms-os) képernyőmérés okozta. Az intro alatt ne legyen ismétlődő mérés, a változást `ResizeObserver` figyeli.
- **Késve beálló biztonsági sáv** hideg indításnál: ugyanez a `ResizeObserver` kezeli.
- **Lemaradó vonalak:** ami együtt mozog, azt azonos módon mozgasd (`transform`), különben iPhone-on egy képkockát késik.
- **Fehér villanás indításkor:** a `html` háttere a legelső stílusblokkban fekete. Ott kell maradnia.
- **Lassú indulás:** a régi offline mód (`sw.js`) minden indításnál a netre várt, ezért kikerült.

## 9. Hátralévő dolgok
- **Ikon:** a kezdőképernyős ikon még hátravan (a felhasználó kérte, hogy kerüljön a listára).
- **Beírás sorrendje:** ismétlés → RIR: 0,8 mp (ha a számból még kétjegyű lehet: 2 mp); RIR → a következő üres ismétlés: 0,8 mp (az 1-esnél is). Üres mezőnél a törlés az előző kitöltött számra lép és abból töröl; a súlyra csak rááll, azt a következő koppintás törli.
- **PPL lapok, apróságok:** a mezők csillanása gyakorlatonként csak az első kinyitáskor fut végig (amíg a lapon vagy; `seen` osztály). A számmezők sosem kapnak valódi iPhone-fókuszt (saját kijelölés: `__kpAct()`, `.kpon`), mert a csak olvasható, fókuszban lévő mezőre az iOS feldobja az „Automatikus kitöltés” buborékot; így a lapot sem rántja meg. Billentyűzetnél a nyitott csempe a szabad hely közepére csúszik (`reveal`), mezőről mezőre lépve nem mozdul. Üres Kezdésnél az első beírt sorozat írja be az időt.
- **Az intró felirata:** középen egy külön nagy felirat (`.sx`) van, de a repülés közepén, a leggyorsabb pillanatban az igazi EDZÉSNAPLÓ (`#fejbtn`) veszi át a helyét, és az érkezik le. A végén nincs csere: az iPhone a kettőt betűnként kb. 1 képponttal máshová rajzolta, és ez oldalra ugrásnak látszott (telefonos felvételen mérve). A betűk helye canvasból számol (`betuk`), mert az iPhone a Range-méréseket kerekíti.
- **Rögzített biztonsági sávok:** telepített appban a `--sat`/`--sab` a kijelzőn valaha látott legnagyobb érték (`__SAV`, tárolva: `kijelzo`), mert az iPhone menet közben néha 0-t mond, és attól elugrott az EDZÉSNAPLÓ. A nyers értéket külön mérőelem figyeli.
- **Tesztállapotok:** az appban már nincs teszt-léptető és kitalált adat. A 12 kitalált állapot a `teszt/allapotok.js`-ben van, csak a tesztek és az előnézet töltik be az app elé (`teszt.on` = 1…12); a kezdőnapot a `window.__TESZT` írja felül.
- **Net nélküli működés:** nincs, újra kell csinálni úgy, hogy ne lassítsa az indulást.
- Még átnézendő: főoldal, naplók, Kontroll, Vészüzemmód telefonos felvételen.
