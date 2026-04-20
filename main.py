from requests import get
from bs4 import BeautifulSoup
import pandas
import sys

def gyujt():
    print("Adatgyűjtés megkezdése...")

    #deklaráció
    gyujt = 0
    oldal_ind = 1

    #gyűjteni kívánt cikkek minimum száma
    min_cel = 500

    #tömb amiben tárolni fogjuk a cikkeket
    cikkek = []

    #ciklus a minimum cél cikk szám eléréséig
    while min_cel >= gyujt:
        #weblap lekérdezése az első oldalról indulva
        try:
            valasz = get(f"https://24.hu/belfold/page/{oldal_ind}/")
        except Exception:
            print("Sikertelen hozzáférés az oldalhoz!")
            sys.exit()
        
        oldal = BeautifulSoup(valasz.text, "html.parser")

        #cikkek listájának kinyerése a nyers adatból
        nyers_cikk_lista = oldal.find("div", class_="wpb_wrapper")
        nyers_cikkek = nyers_cikk_lista.find_all("div", class_="m-articleWidget__wrapTitleCnt")

        if not nyers_cikk_lista or not nyers_cikkek:
            print("Sikertelen kiolvasás az oldalról vagy az oldal megváltozott!")
            sys.exit()

        #az első cikk minden oldalon a kiemelt, így nem akarjuk figyelembe venni
        elso = True

        for nyers_cikk in nyers_cikkek:
            #minden oldalon a kiemelt első cikket nem dolgozzuk fel
            if elso:
                elso = False
                continue
            
            #szótár létrehozása az aktuális cikknek
            cikk = {}

            #cím és link kinyerése az adatból
            cim = nyers_cikk.find("a", class_="m-articleWidget__link")
            if cim:
                cikk["cim"] = cim.get_text(strip=True)
                cikk["link"] = cim.get("href")

            #a dátumot és írót tartalmazó elem kinyerése
            datum_elem = nyers_cikk.find("div", class_="m-articleWidget__etcWrap")

            if datum_elem:
                #megkeresi az írót és időt tartalmazó elemeket
                cikk["iro"] = datum_elem.find("a", class_="m-author__name").get_text(strip=True)
                cikk["ido"] = datum_elem.find("span", class_="a-date").get_text(strip=True)

            #hozzáadjuk a cikket a teljes cikk listához és növeljük a gyűjtött cikkek számát
            cikkek.append(cikk)
            gyujt+=1

        #oldal léptetése
        oldal_ind += 1

    #dataframe létrehozása
    frame = pandas.DataFrame(cikkek)

    #adatok oszlopait új sorrendbe rendezzük
    frame = frame[["cim", "iro", "ido", "link"]]

    #kiírjuk az adatokat fájlba
    try:
        frame.to_csv("cikkek.csv", encoding="utf-8-sig")
        print("Sikeres adatgyűjtés!")
    except Exception:
        print("Hiba a fájl elmentése során!")

def irok_elemzese(cikkek, ossz_cikk_db):
    #halmaz létrehozása az íróknak
    irok = set()

    #minden specifikált cikk írót belehelyezzök a halmazba
    for cikk in cikkek:
        if cikk["iro"] != "24.hu":
            irok.add(cikk["iro"])

    #lista létrehozása az írók és írt cikkekik darabszámához
    irok_cikk_db = []

    #minden íróhoz megkeressük azokat a cikkeket amiket ő írt és hozzáadjuk a darabszámhoz
    for iro in irok:
        db = 0
        for cikk in cikkek:
            if cikk["iro"] == iro:
                db += 1
        #belehelyezzük a listába [író_neve, írt_cikkek_száma] formátumban
        irok_cikk_db.append([iro, db])
    
    #a listát az írt cikkek száma szerint csökkenő sorba rendezzük
    irok_cikk_db.sort(key=lambda x:x[1], reverse=True)

    #kiírjuk a címet
    print("\n24.hu belföldi rovat analitika")
    print("\n" + "-" * 75 + "\n")
    print("Legtöbbet publikáló újságírók\n")

    #deklaráció
    i = 0

    #legtöbbet pubilákó újságírok kiírása
    #ha nincs top 5 akkor a meglévőkből alkotott toplista
    while i < min(len(irok), 5):
        #tabulátorok száma a név hossza alapján
        t_db = 1
        if len(irok_cikk_db[i][0]) < 16:
            t_db = 2
        print(f"{i+1}.\t{irok_cikk_db[i][0]}{'\t'*t_db}{irok_cikk_db[i][1]} db ({round((irok_cikk_db[i][1]/ossz_cikk_db)*100, 1)}%)")
        i += 1

def orak_elemzese(cikkek, ossz_cikk_db):
    #lista létrehozása a cikkek publikálás alapú megszámolásához, 0 db kezdőértékkel
    #formátum: [[0,0],[1,0],[2,0],...[23,0]]
    orak = [[i, 0] for i in range(0, 24)]
    
    #minden órához megkeressük a cikkek számát amit akkor publikáltak
    for ora in orak:
        db = 0
        for cikk in cikkek:
            #idő string feldolgozása
            ido = cikk["ido"].split(". ")[-1]
            nyers_ora = ido.split(":")[0]
            cikk_ora = int(nyers_ora.strip())

            if ora[0] == cikk_ora:
                db += 1
        ora[1] = db

    #átszámítjuk cikk darabszámot százalékra
    orak_szazalek = []

    for ora in orak:
        #kiszámoljuk és kerekítjük tizesekre a százalék értéket
        orak_szazalek.append([ora[0], round((ora[1]/ossz_cikk_db)*100, 1)])

    #legmagasabb százalék megkeresése a grafikonhoz
    ered_magassag = int(max(orak_szazalek, key=lambda x:x[1])[1])
    
    #alcím kiírása
    print("\n" + "-" * 75 + "\n")
    print("Cikkek megjelenésének ideje óra szerinti megoszlásban\n")

    #idő alapú tábla kirajzolása felülről
    #y tengely tetejére számozás
    if len(str(ered_magassag)) == 1:
        sor = f" {ered_magassag}%"
    else:
        sor = f"{ered_magassag}%"
    
    #csökkenő magasság követése
    akt_magassag = ered_magassag

    #soronként megyünk végig
    while akt_magassag > 0:
        #minden óránál eldöntjük, hogy be kell-e rajzolni a diagramot vagy üresen hagyni
        for ora in orak_szazalek:
            #ha nagyobb vagy egyenlő a %-kal akkor kitöltjük, ha nem, üresen hagyjuk
            if ora[1] >= akt_magassag:
                sor += "██ "
            else:
                sor += "   "
        
        #sor kiírása
        print(sor)

        #y tengely kb feléhez számozás különben vonal
        if akt_magassag == round(ered_magassag/2, 0)+1:
            #elcsúszás megelőzése ha nem két számjegyű
            if len(str(akt_magassag-1)) == 1:
                sor = f" {akt_magassag-1}%"
            else:
                sor = f"{akt_magassag-1}%"
        else:
            sor = " | "
        
        #aktuális kirajzolt magasság csökkentése
        akt_magassag -= 1

    #x tangely kiírása
    print("   00 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23")

def szavak_elemzese(cikkek):
    #leggyakoribb címszavak megszámolása
    #összefűzzük az összes cikk címét egy stringbe
    teljes_szoveg = " "

    for cikk in cikkek:
        teljes_szoveg += cikk['cim'] + " "

    #kisbetűssé alakítás
    tiszta_szoveg = teljes_szoveg.lower()

    #írásjelek törlése
    tilos_jel = ["!", '"', "#", "%", "&", "(", ")", "*", "+", ",", "-", ".", "/", ":", ";", "=", "?", "@", "[" ,"]"]
    for jel in tilos_jel:
        tiszta_szoveg = tiszta_szoveg.replace(jel, "")

    #szavak listájra bontjuk
    szoveg_szavak = tiszta_szoveg.split()
    
    #kötőszavakat kivesszük mivel a lista nagyrészét ezek foglalják el
    koto = ["a", "az", "és", "hogy", "van", "nem", "de", "is", "meg", "egy", "már", "volt", "csak", "még", "lehet",
            "kell", "mint", "vagy", "több", "nagy", "ki", "be", "fel", "le", "aki", "miatt", "lesz", "után"]

    #minden előforduló nem kötőszó és 2 karakternél hosszabb szó halmaza
    szavak_halmaz = set()

    #halmaz feltöltése a megfelelő szavakkal
    for szo in szoveg_szavak:
        if szo not in koto and len(szo) > 2:
            szavak_halmaz.add(szo)

    #lista létrehozása a szavaknak és gyakoriságuknak
    szavak_db = []

    #szavak megszámolása
    for szo in szavak_halmaz:
        db = 0
        for szo2 in szoveg_szavak:
            if szo == szo2:
                db += 1
        #belehelyezzük a listába [szó, szó_darab] formátumban
        szavak_db.append([szo, db])
    
    #a listát a szó darabszáma szerint csökkenő sorba rendezzük
    szavak_db.sort(key=lambda x:x[1], reverse=True)

    #alcím kiírása
    print("\n" + "-" * 75 + "\n")
    print("Leggyakrabban előforduló szavak\n")

    #top 10 szó kiírása
    i = 0
    while i < 10:
        if (len(szavak_db[i][0]) < 8):
            print(f"{i+1}.\t{szavak_db[i][0]}\t\t{szavak_db[i][1]} db")
        else:
            print(f"{i+1}.\t{szavak_db[i][0]}\t{szavak_db[i][1]} db")
        i += 1
    
    print()

def elemzes():
    #beolvassuk a cikkeket tartalmazó fájlt
    try:
        beolv = pandas.read_csv("cikkek.csv", encoding="utf-8-sig")
    except Exception:
        print("Nem sikerült megnyitni a fájlt!")
        sys.exit()

    #szótárrá alakítjuk az elemeket
    cikkek = beolv.to_dict("records")

    #ellenőrízzük, hogy van-e adat a fájlban
    if not cikkek:
        print("Nincs elmentett adat!")
        sys.exit()

    #összes cikket megszámoljuk későbbi százalék számításhoz
    ossz_cikk_db = len(cikkek)
    
    irok_elemzese(cikkek, ossz_cikk_db)
    orak_elemzese(cikkek, ossz_cikk_db)
    szavak_elemzese(cikkek)

def main():
    while True:
        #funkció kiválasztása
        print("Kérlek írd be a funkció számát!\n1 - Adatok lekérdezése\n2 - Adatvizualizáció")
        valaszt = input("> ")

        try:
            match int(valaszt):
                case 1:
                    gyujt()
                    break
                case 2:
                    elemzes()
                    break
                case _:
                    print("Hibás opció!")
        except ValueError:
            print("Hibás opció!")

if __name__ == "__main__":
    main()
