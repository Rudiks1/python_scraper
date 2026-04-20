# 24.hu Hírelemző
Python alapú konzolos alkalmazás, amely a 24.hu belföldi rovatának cikkeit gyűjti össze, majd statisztikai elemzéseket készít a letöltött adatokból. A projekt a requests, BeautifulSoup és pandas könyvtárakra épül.

## Funkciók
A program indításakor egy interaktív menüből választható ki a kívánt művelet:

### 1. Adatok lekérdezése (Web scraping)
A szkript végiglapozza a portál belföldi rovatát, és összegyűjti legalább 500 cikk adatait (cím, hivatkozás, szerző, publikálás ideje). A kinyert adatokat egy cikkek.csv fájlba menti későbbi feldolgozásra.

### 2. Adatvizualizáció (Elemzés)
A mentett CSV fájl beolvasása után a program három elemzést futtat le és jelenít meg a parancssorban:
 - Legtöbbet publikáló újságírók: Top 5-ös lista a legaktívabb szerzőkről, százalékos aránnyal (a generikus "24.hu" szerző kiszűrésével).
 - Publikálási trendek: Egy egyedi, parancssorba rajzolt oszlopdiagram, amely megmutatja a cikkek megjelenésének óra szerinti megoszlását.
 - Gyakori szavak: A cikkek címeiben leggyakrabban előforduló 10 szó toplistája, a központozás és a gyakori magyar kötőszavak automatikus eltávolítása után.
