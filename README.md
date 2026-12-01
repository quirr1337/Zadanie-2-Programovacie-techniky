# Kalkulačka krútiaceho momentu elektromotora

Desktopová aplikácia v jazyku Python (Tkinter + matplotlib), ktorá počíta krútiaci moment elektromotora podľa vzorca

```
M = 9550 · P / n
```

| Veličina | Význam | Jednotka |
|---|---|---|
| M | krútiaci moment | N·m |
| P | výkon motora | kW |
| n | otáčky | ot/min |

**Autor:** Rostyslav Kharlashko, TUKE FVT Prešov, skupina sk2

## Funkcie

- **Výpočet pre ľubovoľné číslo:** zadáte výkon P a otáčky n a program vypočíta moment M. Akceptuje desatinnú čiarku aj bodku a kontroluje chybné vstupy.
- **Pole náhodných hodnôt:** vygeneruje sa min. 50 náhodných výkonov P z intervalu 0,5 – 30 kW (počet sa dá nastaviť, predvolene 60).
- **Práca s poľom:** zoradenie od najmenšej po najväčšiu hodnotu (vlastný bubble sort), priemer, medián, minimum a maximum.
- **Výpočet pre celé pole:** moment M sa vypočíta pre každú hodnotu P.
- **Graf:** pôvodné hodnoty (výkon P) aj vypočítané hodnoty (moment M) v jednom grafe, s priemermi a vyznačeným vlastným výpočtom.
- **Tabuľka:** všetky pôvodné a vypočítané hodnoty.

## Spustenie

Potrebný je Python 3.9 alebo novší (Tkinter je súčasťou inštalácie Pythonu vo Windows).

```bash
pip install -r requirements.txt
python kalkulacka_momentu.py
```

## Štruktúra kódu

| Časť | Funkcie |
|---|---|
| 1. Pole vstupných hodnôt | `vygeneruj_pole()` |
| 2. Práca s poľom | `zorad()`, `statistika()` |
| 3. Výpočet podľa vzorca | `krutiaci_moment()`, `vypocitaj_pole()`, `precitaj_cislo()` |
| 4. Grafické rozhranie | trieda `Aplikacia` (Tkinter + graf matplotlib) |

## Príklad

P = 7,5 kW, n = 1450 ot/min → M = 9550 · 7,5 / 1450 ≈ **49,40 N·m**
