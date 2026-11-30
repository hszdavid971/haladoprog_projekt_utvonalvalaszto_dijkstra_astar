import pygame

# 1. ALAPBEÁLLÍTÁSOK ÉS SZÍNEK
pygame.init()  # Szövegkiíráshoz (betűtípusokhoz) kötelező elindítani a pygame-et

SZELESSEG = 500          # A rács szélessége és magassága pixelben (500x500)
SEGEDLET_MAGASSAG = 85   # Az alsó információs sáv magassága pixelben (3 sornak)
SOROK = 30               # Hány kockából álljon egy sor és egy oszlop (30x30)
KOCKA_MERET = SZELESSEG // SOROK  # Egy darab kocka szélessége pixelben

# Színek megadása (Piros, Zöld, Kék keverékek)
FEHER = (255, 255, 255)      # Üres mező
FEKETE = (30, 30, 30)        # Fal / akadály
NARANCS = (255, 165, 0)      # Start kocka
TURKIZ = (64, 224, 208)      # Stop (Cél) kocka
VILAGOSKEK = (135, 206, 250) # Kockák, amiket már megvizsgáltunk
KEK = (30, 144, 255)         # Kockák, amik épp sorban állnak vizsgálatra
LILA = (128, 0, 128)         # A megtalált legrövidebb útvonal
SZURKE = (200, 200, 200)     # A rácsvonalak színe
PANEL_SZIN = (240, 240, 240) # Az alsó segédlet háttere

# Ablak létrehozása (500 + 85 pixel magas)
ABLAK = pygame.display.set_mode((SZELESSEG, SZELESSEG + SEGEDLET_MAGASSAG))
pygame.display.set_caption("Egyszerű Kétirányú Útvonalkereső")

# Betűtípus beállítása (kisebb, 18-as méret, hogy kényelmesen elférjen)
pygame.font.init()
BETUTIPUS = pygame.font.Font(None, 18)


# 2. RAJZOLÓ FÜGGVÉNY (Ez frissíti a pályát és az alsó segédletet is)
def rajzolas(racs):
    ABLAK.fill(FEHER)  # Teljes képernyő lefestése fehérre

    # Végigmegyünk az összes soron és oszlopon, és kiszínezzük a kockákat
    for sor in range(SOROK):
        for oszlop in range(SOROK):
            szin = racs[sor][oszlop]
            pygame.draw.rect(ABLAK, szin, (oszlop * KOCKA_MERET, sor * KOCKA_MERET, KOCKA_MERET, KOCKA_MERET))

    # Rácsvonalak behúzása, hogy látszódjanak a kockák határai
    for i in range(SOROK + 1):
        pygame.draw.line(ABLAK, SZURKE, (0, i * KOCKA_MERET), (SZELESSEG, i * KOCKA_MERET))
        pygame.draw.line(ABLAK, SZURKE, (i * KOCKA_MERET, 0), (i * KOCKA_MERET, SZELESSEG))

    # --- ALSÓ SEGÉDLET SÁV KIRAJZOLÁSA (3 sorban, hogy biztosan kiférjen) ---
    pygame.draw.rect(ABLAK, PANEL_SZIN, (0, SZELESSEG, SZELESSEG, SEGEDLET_MAGASSAG))
    pygame.draw.line(ABLAK, FEKETE, (0, SZELESSEG), (SZELESSEG, SZELESSEG), 2)

    szoveg1 = BETUTIPUS.render("1. BAL egér: Kiindulópont (Narancs)  |  2. BAL egér: Cél (Türkiz)", True, FEKETE)
    szoveg2 = BETUTIPUS.render("3+. BAL egér: Akadály (Fekete)  |  JOBB egér: Kocka törlése", True, FEKETE)
    szoveg3 = BETUTIPUS.render("SPACE: Keresés indítása  |  C: Új pálya", True, FEKETE)

    # Szövegek elhelyezése egymás alatt az alsó sávban
    ABLAK.blit(szoveg1, (15, SZELESSEG + 12))
    ABLAK.blit(szoveg2, (15, SZELESSEG + 35))
    ABLAK.blit(szoveg3, (15, SZELESSEG + 58))

    pygame.display.update()  # A kész kép megjelenítése az ablakban


# 3. SZOMSZÉDOK MEGKERESÉSE (Megnézi, merre lehet lépni egy kockáról)
def szomszedok_lekerese(racs, sor, oszlop):
    szomszedok = []
    # A 4 lehetséges irány: le, fel, jobbra, balra
    iranyok = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    
    for d_sor, d_oszlop in iranyok:
        uj_sor = sor + d_sor
        uj_oszlop = oszlop + d_oszlop
        # Csak akkor léphetünk oda, ha nem lóg ki a pályáról ÉS nem fekete fal
        if 0 <= uj_sor < SOROK and 0 <= uj_oszlop < SOROK:
            if racs[uj_sor][uj_oszlop] != FEKETE:
                szomszedok.append((uj_sor, uj_oszlop))
    return szomszedok


# 4. ÚTVONAL VISSZARAJZOLÁSA (Ha összeért a két keresés, lilára festi az utat)
def utvonal_rajzolasa(racs, honnan_start, honnan_cel, talalkozasi_pont, start, cel):
    # A találkozási ponttól visszalépkedünk a Startig, és lilára festjük
    aktualis = talalkozasi_pont
    while aktualis is not None:
        if aktualis != start and aktualis != cel:
            racs[aktualis[0]][aktualis[1]] = LILA
        aktualis = honnan_start[aktualis]
        rajzolas(racs)

    # A találkozási ponttól visszalépkedünk a Stopig (Célig), és lilára festjük
    aktualis = talalkozasi_pont
    while aktualis is not None:
        if aktualis != start and aktualis != cel:
            racs[aktualis[0]][aktualis[1]] = LILA
        aktualis = honnan_cel[aktualis]
        rajzolas(racs)


# 5. MAGA A KÉTIRÁNYÚ DIJKSTRA ALGORITMUS
def dijkstra(racs, start, cel):
    # Két várólista: az egyik a Startból indul, a másik a Célból
    varolista_start = [start]
    varolista_cel = [cel]

    # Itt jegyezzük meg, hogy melyik kockára honnan léptünk rá (hogy vissza tudjuk rajzolni az utat)
    honnan_start = {start: None}
    honnan_cel = {cel: None}

    # Addig megyünk, amíg mindkét irányban van még mit vizsgálni
    while varolista_start and varolista_cel:
        # Ne fagyjon le az ablak futás közben, lehessen bezárni
        for esemeny in pygame.event.get():
            if esemeny.type == pygame.QUIT:
                pygame.quit()
                return

        # --- A) LÉPÉS A START OLDALRÓL ---
        aktualis_s = varolista_start.pop(0)  # Kivesszük a sorban következő kockát
        
        # Ha ez a kocka már szerepel a Cél oldal listájában, akkor ÖSSZEÉRTEK!
        if aktualis_s in honnan_cel:
            utvonal_rajzolasa(racs, honnan_start, honnan_cel, aktualis_s, start, cel)
            return

        # Megnézzük az összes szomszédját
        for szomszed in szomszedok_lekerese(racs, aktualis_s[0], aktualis_s[1]):
            if szomszed not in honnan_start:      # Ha még nem jártunk itt a Start felől
                honnan_start[szomszed] = aktualis_s # Felírjuk, honnan jöttünk ide
                varolista_start.append(szomszed)    # Betesszük a várólistába
                if szomszed != cel:
                    racs[szomszed[0]][szomszed[1]] = KEK  # Kékre festjük (sorban áll)

        if aktualis_s != start:
            racs[aktualis_s[0]][aktualis_s[1]] = VILAGOSKEK  # Világoskékre festjük (kész van)

        # --- B) LÉPÉS A STOP (CÉL) OLDALRÓL ---
        aktualis_c = varolista_cel.pop(0)  # Kivesszük a sorban következő kockát

        # Ha ez a kocka már szerepel a Start oldal listájában, akkor ÖSSZEÉRTEK!
        if aktualis_c in honnan_start:
            utvonal_rajzolasa(racs, honnan_start, honnan_cel, aktualis_c, start, cel)
            return

        # Megnézzük az összes szomszédját
        for szomszed in szomszedok_lekerese(racs, aktualis_c[0], aktualis_c[1]):
            if szomszed not in honnan_cel:        # Ha még nem jártunk itt a Cél felől
                honnan_cel[szomszed] = aktualis_c   # Felírjuk, honnan jöttünk ide
                varolista_cel.append(szomszed)      # Betesszük a várólistába
                if szomszed != start:
                    racs[szomszed[0]][szomszed[1]] = KEK  # Kékre festjük (sorban áll)

        if aktualis_c != cel:
            racs[aktualis_c[0]][aktualis_c[1]] = VILAGOSKEK  # Világoskékre festjük (kész van)

        rajzolas(racs)  # Kirajzoljuk az aktuális állást a képernyőre


# 6. FŐPROGRAM (Itt kezeljük az egeret és a billentyűzetet)
def fo_program():
    # Létrehozunk egy 30x30-as táblát, amiben minden kocka kezdetben FEHER
    racs = [[FEHER for _ in range(SOROK)] for _ in range(SOROK)]
    start = None  # Még nincs lerakva a Start
    cel = None    # Még nincs lerakva a Stop
    fut = True

    while fut:
        rajzolas(racs)

        for esemeny in pygame.event.get():
            if esemeny.type == pygame.QUIT:  # Ha rákattintasz a piros X-re
                fut = False

            # BAL EGÉRGOMB: Start, Stop, vagy Fal lerakása
            if pygame.mouse.get_pressed()[0]:
                x, y = pygame.mouse.get_pos()  # Egér pozíciója pixelben
                # Csak akkor rajzolunk, ha a rácsra kattintottál, nem az alsó segédletre!
                if y < SZELESSEG:
                    oszlop = x // KOCKA_MERET  # Kiszámoljuk, melyik oszlopra kattintottál
                    sor = y // KOCKA_MERET     # Kiszámoljuk, melyik sorra kattintottál

                    if 0 <= sor < SOROK and 0 <= oszlop < SOROK:
                        kattintott = (sor, oszlop)
                        if start is None and kattintott != cel:
                            start = kattintott
                            racs[sor][oszlop] = NARANCS
                        elif cel is None and kattintott != start:
                            cel = kattintott
                            racs[sor][oszlop] = TURKIZ
                        elif kattintott != start and kattintott != cel:
                            racs[sor][oszlop] = FEKETE

            # JOBB EGÉRGOMB: Kocka törlése (visszafestése fehérre)
            elif pygame.mouse.get_pressed()[2]:
                x, y = pygame.mouse.get_pos()
                if y < SZELESSEG:
                    oszlop = x // KOCKA_MERET
                    sor = y // KOCKA_MERET

                    if 0 <= sor < SOROK and 0 <= oszlop < SOROK:
                        racs[sor][oszlop] = FEHER
                        if (sor, oszlop) == start:
                            start = None
                        elif (sor, oszlop) == cel:
                            cel = None

            # BILLENTYŰZET KEZELÉSE
            if esemeny.type == pygame.KEYDOWN:
                # SPACE: Elindítja a keresést (csak ha már van Start és Stop is)
                if esemeny.key == pygame.K_SPACE and start and cel:
                    dijkstra(racs, start, cel)

                # C betű: Letörli az egész pályát és újat kezd
                if esemeny.key == pygame.K_c:
                    start = None
                    cel = None
                    racs = [[FEHER for _ in range(SOROK)] for _ in range(SOROK)]

    pygame.quit()


# A program elindítása
fo_program()