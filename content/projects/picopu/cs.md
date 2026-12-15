---
title: PicoPU
summary: Velmi jednoduchá open-source grafická karta složená z mnoha mikrokontrolérů RP2350. Můj kamarád Caszuu píše firmware a ovladač, já navrhuju desky - od prvních desek brokeru a shaderů po kartu do PCIe.
specs:
  Výpočet: mikrokontroléry RP2350 jako shader jádra
  Spojení s PC: USB
  Výstup: DVI
  Desky: V1 broker + shadery, V2, karta PCIe
  Nástroje: KiCad, EasyEDA
  Moje část: hardware, web
  Firmware a ovladač: Caszuu (C, Go)
---
PicoPU je GPGPU - obecná grafická procesorová jednotka - kde výpočetní jádra nejsou vlastní křemík, ale levné mikrokontroléry RP2350. Je to projekt s mým kamarádem Caszuuem. On píše firmware a ovladač pro počítač, já navrhuju hardware. Se skutečnou grafikou soutěžit nikdy nebude, jde o to pochopit, jak funguje, tím že si každou její vrstvu postavíme sami.

## Jak to funguje

```
počítač --USB--> broker --> shader desky --> výstup DVI
```

- Na **počítači** běží `pdrv`, ovladač v uživatelském prostoru napsaný v Go, a posílá příkazy pro kreslení přes USB.
- **Broker** je přijme a rozdělí práci shaderům.
- Každý **shader** je RP2350 s `gcs`, malým softwarovým rendererem: zpracování vrcholů, rasterizace a stínování fragmentů. Poslední verze rasterizují na obou jádrech.
- Obraz odchází přes `dvid`, ovladač DVI postavený na periferii HSTX v RP2350, takže video signál generuje přímo čip.

## Desky

### V1 - broker a shadery

První skutečná verze je rozdělená na desku brokeru (základní desku) a menší shader desky, které se do ní zapojují. Broker má RP2350B, shadery RP2350A, každý s vlastní flash pamětí, broker navíc PSRAM. Začal jsem je kreslit v KiCadu v roce 2024, hned jak RP2350 vyšel, a později jsem je převedl do EasyEDA.

![V1 broker, horní měď](img/v1-broker-top.png)

### V2

V2 dává všechno na jednu 4vrstvou desku místo několika samostatných desek. Méně konektorů, kratší spoje mezi čipy a objednává se jedna deska místo několika.

![Deska V2, horní měď](img/v2-top.png)

### Karta PCIe

Aktuální verze, teď v KiCadu, je karta PCIe x16 v plné výšce, takže PicoPU sedí v počítači jako opravdová grafika. Konektor PCIe slouží pro napájení a jako vstup, ne pro PCIe data do RP2350, protože ty PCIe neumí:

- **Řadič uPD720202 z PCIe na USB 3** udělá ze slotu USB.
- **Pět USB hubů CH334F** ho rozvede k čipům, takže počítač s PicoPU mluví přes USB úplně stejně jako dřív a ovladač se nemění.
- **Napájení** jde ze slotu a 6pinového konektoru PCIe: 12 V do step-down měničů XL4015 a TPS563208 na 5 V a 3,3 V.
- **Obraz** jde ven přes HDMI konektory na záslepce. Vede se jimi signál DVI z HSTX, se kterým je HDMI-A kompatibilní.
- **Adresovatelný LED displej** z téměř dvou set LED na kartě a stavové LED pro každou napájecí větev, protože grafická karta má svítit.

![Karta PCIe, 3D render z KiCadu](img/pcie-top.png)

Karta je rozpracovaná.

## Web

Udělal jsem i web projektu, [picopu.c2coder.eu](https://picopu.c2coder.eu). Provede verzemi hardwaru, architekturou a softwarem a má prohlížeč vrstev, kde se dají listovat měděné vrstvy každé desky.

## Stav

Rozpracováno. Firmware zatím běží na Raspberry Pi Pico 2 jako náhradě skutečných desek, karta PCIe se navrhuje. Kód, firmware a podklady desek jsou v [Caszuuově repozitáři](https://github.com/caszuu/PicoPU).
