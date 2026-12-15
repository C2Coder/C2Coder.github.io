---
title: MiniPnP
summary: Malý osazovací automat (pick and place) vlastní konstrukce pro moje desky do 100x100 mm. Hliníkový rám, lineární vedení, jedna hlava se dvěma kamerami, vlastní řídicí deska a OpenPnP.
specs:
  Velikost desky: až 100 x 100 mm
  Součástky: od 0402 po QFN s roztečí 0,5 mm
  Přesnost: asi +-50 um, dorovná spodní kamera
  Rám: hliníkový profil 30x30, asi 420 x 400 mm
  Osy: X, Y (2 motory), Z (řemen + pružina), A (dutá hřídel)
  Řízení: vlastní 4vrstvá deska, STM32G0B1, 5x TMC2209
  Software: Marlin + OpenPnP
  Rozpočet: asi 9 400 Kč bez DPS a rámu
---
Osazuju čím dál víc desek s malými součástkami a ruční pokládání pinzetou je ta pomalá část, kde nejčastěji něco pokazím. Hotový stolní osazovák stojí hodně, tak si stavím vlastní. Nejde o rychlost, jde o to dostat 0402 a QFN na desku 100x100 mm bez třesoucích se rukou.

## Co má umět

- Desky do 100x100 mm, pracovní plocha pro všechno (deska, zásobníky, kamery, trysky) 250x250 mm.
- Součástky od 0402 po větší kusy, QFN s roztečí 0,5 mm. Rozteč 0,4 mm neřeším.
- Mechanika zhruba +-50 um, spodní kamera každou součástku před položením zkontroluje a srovná.
- Ruční zásobníky: nastříhané pásky v tištěném bloku a tácek na volné součástky. Žádné automatické podavače, na jednu desku stačí pár pásků.

Rozložení stolu je dané předem, takže každá část stroje má pevné místo:

```
Y 250 +-------------------------------------------------+
      |  blok na pásky: 18x 8 mm + 2x 12 mm             |
Y 140 +-------------------------------------------------+
Y 120 +------------------+------------------------------+
      |                  |  spodní kam. | stojan trysek |
      |   držák DPS      +------------------------------+
      |   DPS 100x100    |         tácek na díly        |
Y   0 +------------------+------------------------------+
     X 0                X 120                          X 250
```

## Mechanika

Pevný stůl, pohyblivý portál, rám z hliníkových profilů 30x30. Začal jsem s lineárními tyčemi, protože jsou levné, ale přešel jsem na lineární vedení od JLCMC. Vyšlo levněji, než jsem čekal, a za stejné peníze je mnohem tužší.

| Osa | Zdvih | Jak |
|---|---|---|
| X | 290 mm | vedení 12 mm, řemen GT2 10 mm, NEMA17 |
| Y | 250 mm | vedení 12 mm na obou stranách, na každé straně řemen a NEMA17 |
| Z | 30 mm | vedení 9 mm, řemen a vyrovnávací pružina |
| A | +-180° | tryska přímo na motoru NEMA11 s dutou hřídelí |

Pár věcí, které na začátku nebyly jasné:

- **X je o 40 mm delší než stůl**, protože horní kamera je asi 35 mm vedle trysky a obě musí dosáhnout na celý stůl.
- **Dva motory na Y, každý s vlastním driverem a koncákem.** Při najíždění do nuly se portál sám srovná do pravého úhlu. Motory jsou zrcadlově, takže na jednom je prohozená jedna cívka.
- **Z na řemenu potřebuje pružinu.** Řemen hlavu po vypnutí motorů neudrží, takže její váhu nese pružina a tryska nemůže spadnout do desky.
- **A nemá koncák.** Otáčení je v softwaru omezené na +-180°, aby se hadička na duté hřídeli nenamotala.

![Profil rámu s lineárním vedením](img/extrusion-rail.svg)

### Hlava

Hlava je hotová sada: motor NEMA11 s dutou hřídelí, mosazný držák trysek Juki dole a otočná spojka s 4mm rychlospojkou nahoře. Podtlak jde rovnou skrz hřídel motoru. Nakreslil jsem ji podle výkresu a fotek od prodejce, abych mohl navrhnout vozík dřív, než dorazí. Všechno označené `~` přeměřím šuplerou.

![Výkres hlavy](img/head.png)

Tři trysky Juki pokryjí všechno, co používám: 502 na 0402 a 0603, 504 na 0805 až SOT-223 a malé QFN, 506 na SOIC a větší QFN / LQFP. Kdyby součástka klouzala, existují mezivelikosti.

Podtlak dělá malá 24V membránová pumpa a ventil 3/2. Snímač podtlaku na odbočce u trysky říká OpenPnP, jestli na trysce opravdu něco drží.

## Řídicí deska

Původně měla stroj řídit deska z 3D tiskárny (BTT SKR Mini E3 V3). Má ale jen 4 drivery a já potřebuju 5 (dva na Y), nemá pořádný vstup pro snímač podtlaku ani USB hub pro kamery. Tak kreslím vlastní desku v KiCadu: 4 vrstvy, pod 100x100 mm.

![Blokové schéma řídicí desky](img/block-diagram.svg)

- **MCU:** STM32G0B1, stejný čip jako na SKR Mini E3 V3, takže Marlin i můj konfigurační skript z velké části zůstanou.
- **Drivery:** 5x TMC2209 přes UART. Jeden UART adresuje jen 4 drivery, takže X, Y levý, Y pravý a Z jsou na UART1 a A na UART2. Najíždění do nuly je bez koncáků přes piny DIAG, a kdyby to nebylo spolehlivé, jsou na desce konektory na spínače.
- **E-stop:** rozpínací kontakt v sérii se společným enable. Stisk vypne všechny drivery bez jakékoli účasti firmwaru, podtlak zůstane, aby součástka nespadla.
- **5 V:** step-down z 24 V, když je zapnutý zdroj, jinak napájení z USB, takže s MCU můžu mluvit na stole i bez 24 V.
- **USB:** na desce je 4portový hub CH334R. MCU i obě kamery jdou do počítače jedním kabelem místo tří.
- **Konektory:** kamery na JST-PH, motory na JST-XH, takže je nejde prohodit.

Schéma je hotové, další na řadě je návrh plošného spoje. Celé schéma je v souborech vpravo.

## Software

- **Firmware:** neupravený Marlin 2.1.2.8. Místo forku repozitáře upravuje původní konfigurační soubory Python skript (`configure.py`), takže přechod na novou verzi Marlinu je jen nový tag.
- **OpenPnP** na notebooku s GCode driverem, páskovými zásobníky, táckem a spodní kamerou. G-code příkazy a regexy pro každé nastavení OpenPnP mám sepsané, takže se dá nastavení zopakovat.
- **Výkresy:** výkresy rámu, řemene a hlavy generují Python skripty. Když se změní rozměr, změním číslo a pustím je znovu.

## Cena

Asi 9 400 Kč za motory, vedení, řemeny, kladky, hlavu, trysky, pumpu, ventil, kamery a zdroj, hlavně z českých obchodů, vedení z JLCMC a hlava s pumpou z AliExpressu. Nepočítám profily, řídicí desku a šroubky.

## Stav

Díly jsou vybrané a nacenované, rám a hlava mají výkresy a 3D modely a schéma řídicí desky je hotové. Další je návrh plošného spoje, pak stavba a první pohyby. Stránka poroste spolu se strojem.
