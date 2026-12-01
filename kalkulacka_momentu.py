"""
Kalkulačka krútiaceho momentu elektromotora
Vzorec (rovnaký ako v aplikácii PohonCalc v Mendixe):

    M = 9550 · P / n

    M ... krútiaci moment [N·m]
    P ... výkon motora [kW]
    n ... otáčky [ot/min]

Autor: Rostyslav Kharlashko, TUKE FVT Prešov
"""

import random
import statistics
import tkinter as tk
from tkinter import ttk, font as tkfont

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# ------------------------------------------------------------------
# Nastavenia
# ------------------------------------------------------------------
POCET_HODNOT = 60          # min. 50 náhodných hodnôt
P_MIN, P_MAX = 0.5, 30.0   # rozsah výkonov [kW]
N_PREDVOLENE = 1450        # otáčky [ot/min]


# ------------------------------------------------------------------
# 1. Pole vstupných hodnôt
# ------------------------------------------------------------------
def vygeneruj_pole(pocet=POCET_HODNOT):
    """Vráti pole (list) náhodných výkonov P [kW] zaokrúhlených na 2 des. miesta."""
    return [round(random.uniform(P_MIN, P_MAX), 2) for _ in range(pocet)]


# ------------------------------------------------------------------
# 2. Práca s poľom hodnôt
# ------------------------------------------------------------------
def zorad(pole):
    """Zoradí hodnoty od najmenšej po najväčšiu (bubble sort – bez sorted())."""
    p = list(pole)
    for i in range(len(p) - 1):
        for j in range(len(p) - 1 - i):
            if p[j] > p[j + 1]:
                p[j], p[j + 1] = p[j + 1], p[j]
    return p


def statistika(pole):
    """Vráti priemer, minimum, maximum a medián poľa."""
    return {
        "priemer": statistics.mean(pole),
        "min": min(pole),
        "max": max(pole),
        "median": statistics.median(pole),
    }


# ------------------------------------------------------------------
# 3. Výpočet podľa vzorca
# ------------------------------------------------------------------
def krutiaci_moment(p_kw, n_otmin):
    """M = 9550 · P / n   [N·m]"""
    if n_otmin <= 0:
        raise ValueError("Otáčky n musia byť väčšie ako 0.")
    return 9550 * p_kw / n_otmin


def vypocitaj_pole(pole_p, n_otmin):
    """Vypočíta krútiaci moment pre každú hodnotu v poli."""
    return [round(krutiaci_moment(p, n_otmin), 2) for p in pole_p]


def precitaj_cislo(text, nazov):
    """Prevedie text z inputu na číslo (akceptuje aj desatinnú čiarku)."""
    try:
        return float(text.strip().replace(",", "."))
    except ValueError:
        raise ValueError(f"Zadajte platné číslo pre {nazov}.")


# ------------------------------------------------------------------
# 4. Grafické rozhranie (Tkinter) + graf (matplotlib)
# ------------------------------------------------------------------

# --- farebná schéma rozhrania ---
BG = "#eef2f7"          # pozadie okna
KARTA = "#ffffff"       # pozadie kariet
OKRAJ = "#dbe2ea"       # okraje
TEXT = "#0f172a"        # hlavný text
SIVA = "#64748b"        # vedľajší text
HLAVICKA = "#0f2a4a"    # tmavá hlavička
AKCENT = "#2563eb"      # modrá – tlačidlá, výkon P
AKCENT_TMAVY = "#1d4ed8"
AKCENT_SVETLY = "#eaf1ff"
ORANZ = "#ea580c"       # oranžová – moment M
ORANZ_SVETLY = "#fff3eb"
CHYBA = "#dc2626"

FARBA_P = AKCENT        # pôvodné hodnoty (výkon)
FARBA_M = ORANZ         # vypočítané hodnoty (moment)


def zapni_ostre_pismo_windows():
    """Na Windows so zväčšením obrazovky (125 %, 150 %) zabráni rozmazanému textu."""
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


class Aplikacia(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Kalkulačka krútiaceho momentu")
        self.geometry("1280x800")
        self.minsize(1100, 700)
        self.configure(bg=BG)

        dostupne = set(tkfont.families())
        self.F = "Segoe UI" if "Segoe UI" in dostupne else "DejaVu Sans"
        self.F_MONO = "Consolas" if "Consolas" in dostupne else "DejaVu Sans Mono"

        self.pocet = tk.IntVar(value=POCET_HODNOT)
        self.pole_p = vygeneruj_pole(self.pocet.get())
        self.zoradene = tk.BooleanVar(value=True)
        self.posledny_bod = None

        self._styly()
        self._hlavicka()

        telo = tk.Frame(self, bg=BG)
        telo.pack(fill=tk.BOTH, expand=True, padx=18, pady=18)
        self._lavy_panel(telo)
        self._pravy_panel(telo)

        self.vypocitaj_jedno()      # zobrazí výsledok aj graf hneď po spustení

    # ================= vzhľad =================
    def _styly(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        F = self.F

        s.configure("Akcent.TButton", font=(F, 11, "bold"), foreground="white",
                    background=AKCENT, borderwidth=0, focusthickness=0, padding=(14, 10))
        s.map("Akcent.TButton", background=[("pressed", AKCENT_TMAVY), ("active", AKCENT_TMAVY)])

        s.configure("Obrys.TButton", font=(F, 10), foreground=AKCENT, background=KARTA,
                    bordercolor=AKCENT, lightcolor=KARTA, darkcolor=KARTA,
                    borderwidth=1, focusthickness=0, padding=(12, 8))
        s.map("Obrys.TButton", background=[("pressed", AKCENT_SVETLY), ("active", AKCENT_SVETLY)])

        s.configure("TEntry", fieldbackground="#f8fafc", foreground=TEXT,
                    bordercolor=OKRAJ, lightcolor=OKRAJ, darkcolor=OKRAJ, padding=(8, 6))
        s.map("TEntry", bordercolor=[("focus", AKCENT)], lightcolor=[("focus", AKCENT)])

        s.configure("TSpinbox", fieldbackground="#f8fafc", foreground=TEXT, arrowsize=13,
                    bordercolor=OKRAJ, lightcolor=OKRAJ, darkcolor=OKRAJ, padding=(8, 5))
        s.map("TSpinbox", bordercolor=[("focus", AKCENT)])

        s.configure("Karta.TCheckbutton", background=KARTA, foreground=TEXT, font=(F, 10),
                    indicatorcolor="#f8fafc", indicatormargin=(0, 0, 8, 0))
        s.map("Karta.TCheckbutton", background=[("active", KARTA)],
              indicatorcolor=[("selected", AKCENT)])

        s.configure("TNotebook", background=BG, borderwidth=0, tabmargins=(0, 0, 0, 0))
        s.configure("TNotebook.Tab", font=(F, 10, "bold"), padding=(18, 8),
                    background=BG, foreground=SIVA, borderwidth=0)
        s.map("TNotebook.Tab", background=[("selected", KARTA)],
              foreground=[("selected", AKCENT)])

        s.configure("Treeview", font=(F, 10), rowheight=28, background=KARTA,
                    fieldbackground=KARTA, foreground=TEXT, borderwidth=0)
        s.configure("Treeview.Heading", font=(F, 10, "bold"), background="#f1f5f9",
                    foreground=SIVA, borderwidth=0, padding=(8, 6))
        s.map("Treeview", background=[("selected", AKCENT_SVETLY)],
              foreground=[("selected", TEXT)])
        s.configure("Vertical.TScrollbar", background="#e2e8f0", troughcolor=KARTA,
                    bordercolor=KARTA, arrowcolor=SIVA, lightcolor="#e2e8f0", darkcolor="#e2e8f0")

    def _karta(self, rodic, nadpis=None):
        """Biela karta s jemným okrajom a voliteľným nadpisom."""
        ram = tk.Frame(rodic, bg=KARTA, highlightbackground=OKRAJ, highlightthickness=1)
        if nadpis:
            tk.Label(ram, text=nadpis.upper(), bg=KARTA, fg=SIVA,
                     font=(self.F, 9, "bold")).pack(anchor="w", padx=18, pady=(16, 0))
        vnutro = tk.Frame(ram, bg=KARTA)
        vnutro.pack(fill=tk.BOTH, expand=True, padx=18, pady=(10, 18))
        return ram, vnutro

    # ================= hlavička =================
    def _hlavicka(self):
        h = tk.Frame(self, bg=HLAVICKA, height=74)
        h.pack(fill=tk.X)
        h.pack_propagate(False)

        lavo = tk.Frame(h, bg=HLAVICKA)
        lavo.pack(side=tk.LEFT, padx=22)
        tk.Label(lavo, text="⚙", bg=HLAVICKA, fg="#93c5fd",
                 font=(self.F, 24)).pack(side=tk.LEFT, padx=(0, 12))
        texty = tk.Frame(lavo, bg=HLAVICKA)
        texty.pack(side=tk.LEFT)
        tk.Label(texty, text="Kalkulačka krútiaceho momentu", bg=HLAVICKA, fg="white",
                 font=(self.F, 16, "bold")).pack(anchor="w")
        tk.Label(texty, text="Elektrický pohon  •  porovnanie výkonu a momentu", bg=HLAVICKA,
                 fg="#a5b4cb", font=(self.F, 10)).pack(anchor="w")

        vzorec = tk.Frame(h, bg="#17375f", padx=16, pady=8)
        vzorec.pack(side=tk.RIGHT, padx=22)
        tk.Label(vzorec, text="M = 9550 · P / n", bg="#17375f", fg="white",
                 font=(self.F_MONO, 14, "bold")).pack()
        tk.Label(vzorec, text="M [N·m]   P [kW]   n [ot/min]", bg="#17375f", fg="#a5b4cb",
                 font=(self.F, 8)).pack()

    # ================= ľavý panel =================
    def _pole_vstupu(self, rodic, popis, jednotka, hodnota):
        riadok = tk.Frame(rodic, bg=KARTA)
        riadok.pack(fill=tk.X, pady=(0, 10))
        tk.Label(riadok, text=popis, bg=KARTA, fg=TEXT,
                 font=(self.F, 10)).pack(anchor="w", pady=(0, 4))
        spodok = tk.Frame(riadok, bg=KARTA)
        spodok.pack(fill=tk.X)
        vstup = ttk.Entry(spodok, font=(self.F, 12))
        vstup.insert(0, hodnota)
        vstup.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(spodok, text=jednotka, bg=KARTA, fg=SIVA, width=6, anchor="w",
                 font=(self.F, 10)).pack(side=tk.LEFT, padx=(8, 0))
        return vstup

    def _lavy_panel(self, telo):
        lavy = tk.Frame(telo, bg=BG, width=350)
        lavy.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 18))
        lavy.pack_propagate(False)

        # --- výpočet pre ľubovoľné číslo ---
        karta, v = self._karta(lavy, "Výpočet pre ľubovoľné číslo")
        karta.pack(fill=tk.X)

        self.vstup_p = self._pole_vstupu(v, "Výkon motora P", "kW", "7,5")
        self.vstup_n = self._pole_vstupu(v, "Otáčky n", "ot/min", str(N_PREDVOLENE))

        ttk.Button(v, text="Vypočítať", style="Akcent.TButton", cursor="hand2",
                   command=self.vypocitaj_jedno).pack(fill=tk.X, pady=(4, 14))

        self.box_vysledok = tk.Frame(v, bg=ORANZ_SVETLY, padx=14, pady=10)
        self.box_vysledok.pack(fill=tk.X)
        self.label_popis_vysl = tk.Label(self.box_vysledok, text="Krútiaci moment M",
                                         bg=ORANZ_SVETLY, fg=SIVA, font=(self.F, 9),
                                         anchor="w", justify=tk.LEFT, wraplength=270)
        self.label_popis_vysl.pack(anchor="w")
        self.label_vysledok = tk.Label(self.box_vysledok, text="—", bg=ORANZ_SVETLY,
                                       fg=ORANZ, font=(self.F, 22, "bold"),
                                       anchor="w", justify=tk.LEFT, wraplength=270)
        self.label_vysledok.pack(anchor="w", fill=tk.X)

        for vstup in (self.vstup_p, self.vstup_n):
            vstup.bind("<Return>", lambda e: self.vypocitaj_jedno())

        # --- pole hodnôt ---
        karta2, v2 = self._karta(lavy, "Pole náhodných hodnôt")
        karta2.pack(fill=tk.X, pady=(18, 0))

        r = tk.Frame(v2, bg=KARTA)
        r.pack(fill=tk.X, pady=(0, 12))
        tk.Label(r, text="Počet hodnôt (min. 50)", bg=KARTA, fg=TEXT,
                 font=(self.F, 10)).pack(side=tk.LEFT)
        ttk.Spinbox(r, from_=50, to=500, increment=10, width=6, font=(self.F, 11),
                    textvariable=self.pocet).pack(side=tk.RIGHT)

        ttk.Button(v2, text="⟳  Vygenerovať nové hodnoty", style="Obrys.TButton",
                   cursor="hand2", command=self.nove_hodnoty).pack(fill=tk.X)
        ttk.Checkbutton(v2, text="Zoradiť od najmenšej po najväčšiu",
                        style="Karta.TCheckbutton", variable=self.zoradene,
                        command=self.prekresli).pack(anchor="w", pady=(12, 0))

        tk.Label(lavy, text=f"P náhodne z intervalu {P_MIN:g} – {P_MAX:g} kW",
                 bg=BG, fg=SIVA, font=(self.F, 9)).pack(anchor="w", pady=(10, 0))

    # ================= pravý panel =================
    def _dlazdica(self, rodic, nadpis, farba):
        d = tk.Frame(rodic, bg=KARTA, highlightbackground=OKRAJ, highlightthickness=1)
        tk.Frame(d, bg=farba, width=4).pack(side=tk.LEFT, fill=tk.Y)
        vn = tk.Frame(d, bg=KARTA, padx=14, pady=10)
        vn.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tk.Label(vn, text=nadpis, bg=KARTA, fg=SIVA, font=(self.F, 9)).pack(anchor="w")
        hodnota = tk.Label(vn, text="—", bg=KARTA, fg=TEXT, font=(self.F, 15, "bold"))
        hodnota.pack(anchor="w")
        pod = tk.Label(vn, text="", bg=KARTA, fg=SIVA, font=(self.F, 9))
        pod.pack(anchor="w")
        return d, hodnota, pod

    def _pravy_panel(self, telo):
        pravy = tk.Frame(telo, bg=BG)
        pravy.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # --- dlaždice so štatistikou ---
        rad = tk.Frame(pravy, bg=BG)
        rad.pack(fill=tk.X, pady=(0, 18))
        self.dlazdice = {}
        for i, (kluc, nadpis, farba) in enumerate((
                ("p_avg", "Priemer výkonu P", FARBA_P),
                ("p_rng", "Min – max výkonu P", FARBA_P),
                ("m_avg", "Priemer momentu M", FARBA_M),
                ("m_rng", "Min – max momentu M", FARBA_M))):
            d, h, pod = self._dlazdica(rad, nadpis, farba)
            d.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 12, 0))
            rad.columnconfigure(i, weight=1, uniform="dl")
            self.dlazdice[kluc] = (h, pod)

        # --- záložky: graf / tabuľka ---
        nb = ttk.Notebook(pravy)
        nb.pack(fill=tk.BOTH, expand=True)

        tab_graf = tk.Frame(nb, bg=KARTA)
        tab_tab = tk.Frame(nb, bg=KARTA)
        nb.add(tab_graf, text="  Graf  ")
        nb.add(tab_tab, text="  Tabuľka hodnôt  ")

        self.fig = Figure(figsize=(8, 5), dpi=100, facecolor=KARTA)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=tab_graf)
        self.canvas.get_tk_widget().configure(bg=KARTA, highlightthickness=0)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ram = tk.Frame(tab_tab, bg=KARTA)
        ram.pack(fill=tk.BOTH, expand=True, padx=14, pady=14)
        self.tabulka = ttk.Treeview(ram, columns=("i", "p", "m"), show="headings")
        for col, nadpis, w in (("i", "#", 60), ("p", "Pôvodná hodnota – výkon P [kW]", 240),
                               ("m", "Vypočítaná hodnota – moment M [N·m]", 280)):
            self.tabulka.heading(col, text=nadpis)
            self.tabulka.column(col, width=w, anchor="e" if col != "i" else "center")
        self.tabulka.tag_configure("parny", background="#f8fafc")
        sb = ttk.Scrollbar(ram, orient=tk.VERTICAL, command=self.tabulka.yview)
        self.tabulka.configure(yscrollcommand=sb.set)
        self.tabulka.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

    # ================= logika =================
    def farba_vysledku(self, pozadie):
        for w in (self.box_vysledok, self.label_popis_vysl, self.label_vysledok):
            w.config(bg=pozadie)

    def zobraz_chybu(self, text):
        self.farba_vysledku("#fef2f2")
        self.label_popis_vysl.config(text="Chyba vstupu")
        self.label_vysledok.config(text=text, fg=CHYBA, font=(self.F, 11, "bold"))

    def citaj_n(self):
        n = precitaj_cislo(self.vstup_n.get(), "otáčky n")
        if n <= 0:
            raise ValueError("Otáčky n musia byť väčšie ako 0.")
        return n

    def vypocitaj_jedno(self):
        try:
            p = precitaj_cislo(self.vstup_p.get(), "výkon P")
            n = self.citaj_n()
            m = krutiaci_moment(p, n)
        except ValueError as chyba:
            self.zobraz_chybu(str(chyba))
            return
        self.farba_vysledku(ORANZ_SVETLY)
        self.label_popis_vysl.config(text=f"Krútiaci moment M  (P = {p:g} kW,  n = {n:g} ot/min)")
        self.label_vysledok.config(text=f"{m:.2f} N·m", fg=ORANZ, font=(self.F, 22, "bold"))
        self.posledny_bod = (p, m)
        self.prekresli()

    def nove_hodnoty(self):
        try:
            pocet = max(50, min(500, int(self.pocet.get())))
        except (tk.TclError, ValueError):
            pocet = POCET_HODNOT
        self.pocet.set(pocet)
        self.pole_p = vygeneruj_pole(pocet)
        self.prekresli()

    def aktualizuj(self):
        self.prekresli()

    def prekresli(self):
        try:
            n = self.citaj_n()
        except ValueError as chyba:
            self.zobraz_chybu(str(chyba))
            return

        zoradene = self.zoradene.get()
        pole_p = zorad(self.pole_p) if zoradene else list(self.pole_p)
        pole_m = vypocitaj_pole(pole_p, n)
        sp, sm = statistika(pole_p), statistika(pole_m)

        # --- dlaždice ---
        self.dlazdice["p_avg"][0].config(text=f"{sp['priemer']:.2f} kW")
        self.dlazdice["p_avg"][1].config(text=f"medián {sp['median']:.2f} kW")
        self.dlazdice["p_rng"][0].config(text=f"{sp['min']:.1f} – {sp['max']:.1f}")
        self.dlazdice["p_rng"][1].config(text=f"kW  •  {len(pole_p)} hodnôt")
        self.dlazdice["m_avg"][0].config(text=f"{sm['priemer']:.2f} N·m")
        self.dlazdice["m_avg"][1].config(text=f"medián {sm['median']:.2f} N·m")
        self.dlazdice["m_rng"][0].config(text=f"{sm['min']:.1f} – {sm['max']:.1f}")
        self.dlazdice["m_rng"][1].config(text=f"N·m  •  pri n = {n:g} ot/min")

        # --- tabuľka ---
        self.tabulka.delete(*self.tabulka.get_children())
        for i, (p, m) in enumerate(zip(pole_p, pole_m), start=1):
            self.tabulka.insert("", tk.END, values=(i, f"{p:.2f}", f"{m:.2f}"),
                                tags=("parny",) if i % 2 == 0 else ())

        # --- graf: pôvodné aj vypočítané hodnoty v jednom grafe ---
        ax = self.ax
        ax.clear()
        x = list(range(1, len(pole_p) + 1))
        hustota = len(x) <= 120

        ax.fill_between(x, pole_m, color=FARBA_M, alpha=0.08, lw=0)
        ax.fill_between(x, pole_p, color=FARBA_P, alpha=0.10, lw=0)
        ax.plot(x, pole_m, "-", color=FARBA_M, lw=2, marker="o" if hustota else None,
                ms=3.5, label="Vypočítané hodnoty – moment M [N·m]")
        ax.plot(x, pole_p, "-", color=FARBA_P, lw=2, marker="o" if hustota else None,
                ms=3.5, label="Pôvodné hodnoty – výkon P [kW]")
        ax.axhline(sm["priemer"], color=FARBA_M, ls="--", lw=1, alpha=0.7,
                   label=f"Priemer M = {sm['priemer']:.2f} N·m")
        ax.axhline(sp["priemer"], color=FARBA_P, ls="--", lw=1, alpha=0.7,
                   label=f"Priemer P = {sp['priemer']:.2f} kW")

        if self.posledny_bod is not None:
            p_bod, m_bod = self.posledny_bod
            popis = f"Váš výpočet: {p_bod:g} kW → {m_bod:.2f} N·m"
            if zoradene:
                pozicia = sum(1 for v in pole_p if v < p_bod) + 0.5
                ax.plot([pozicia], [m_bod], "*", color=TEXT, ms=16, zorder=5, label=popis)
            else:
                ax.axhline(m_bod, color=TEXT, ls=":", lw=1.3, label=popis)

        poradie = "zoradené vzostupne" if zoradene else "pôvodné poradie"
        ax.set_title(f"Pôvodné vs. vypočítané hodnoty  ·  {poradie}  ·  n = {n:g} ot/min",
                     loc="left", fontsize=11, fontweight="bold", color=TEXT, pad=12)
        ax.set_xlabel("Poradové číslo hodnoty", color=SIVA)
        ax.set_ylabel("Hodnota   (P v kW,  M v N·m)", color=SIVA)
        ax.set_xlim(0.5, len(x) + 0.5)
        ax.set_ylim(bottom=0)
        ax.set_facecolor(KARTA)
        for strana in ("top", "right"):
            ax.spines[strana].set_visible(False)
        for strana in ("left", "bottom"):
            ax.spines[strana].set_color(OKRAJ)
        ax.tick_params(colors=SIVA, labelsize=9)
        ax.grid(True, axis="y", color="#e5e9f0", lw=0.8)
        ax.set_axisbelow(True)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3,
                  fontsize=9, frameon=False, labelcolor=TEXT)

        self.fig.tight_layout()
        self.canvas.draw()


if __name__ == "__main__":
    zapni_ostre_pismo_windows()
    Aplikacia().mainloop()
