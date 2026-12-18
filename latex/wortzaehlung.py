#!/usr/bin/env python3
"""Zählt Fachbegriffe über alle Notizen im Root — disjunkt.

Jedes Wort zählt für **genau einen** Begriff: Die Liste wird von oben nach unten
geprüft, der erste Treffer gewinnt. Spezifische Zusammensetzungen stehen deshalb
vor den allgemeinen Begriffen, sonst schluckt „Druck" auch `Hochdruck`,
`Betriebsdruck` und `Ruhedruck` und die Summe zählt dieselbe Stelle mehrfach.

Ausgabe: TSV (Begriff, Kategorie, n, Notizen) nach stdout, sortiert nach n.
Aufruf:  python3 latex/wortzaehlung.py        (im Projekt-Root)
"""
import glob
import re
import sys

# Meta-Dateien und die daraus erzeugte Aufbereitung selbst gehören nicht zum Korpus.
AUSGENOMMEN = {"CLAUDE.md", "README.md", "KI_prompts.md", "Klimaanlage_Aufbereitung.md"}

# Kategorien = die sechs Hauptäste der Mind Map
KAT = {
    "K": ("Kreislauf", "#00E5FF"),
    "S": ("Stoff", "#00FF66"),
    "M": ("Messen & Diagnose", "#FF8A3D"),
    "V": ("Service", "#FF3B5C"),
    "E": ("Elektrik & Regelung", "#4FA3FF"),
    "R": ("Recht & Sicherheit", "#FF6B6B"),
}

# Reihenfolge ist bedeutungstragend: spezifisch vor allgemein.
BEGRIFFE = [
    # -- spezifische Zusammensetzungen zuerst -------------------------------
    ("Kältemittelmangel",   "M", r"kältemittelmangel\w*"),
    ("Kältemittelöl",       "S", r"(kältemittelöl|kompressoröl|kältemaschinenöl|pag)\w*"),
    ("Umgebungstemperatur", "M", r"umgebungstemperatur\w*"),
    ("Ausströmtemperatur",  "M", r"ausström\w*"),
    ("Verdampfungswärme",   "K", r"(verdampfungswärme|verdampfungsenthalpie)\w*"),
    ("Betriebsdruck",       "M", r"betriebsdruck\w*"),
    ("Ruhedruck",           "M", r"ruhedruck\w*"),
    ("Absolutdruck",        "M", r"absolutdruck\w*"),
    ("Relativdruck",        "M", r"(relativdruck|überdruck)\w*"),
    ("Hochdruck",           "M", r"hochdruck\w*"),
    ("Niederdruck",         "M", r"niederdruck\w*"),
    ("Druckschalter",       "E", r"(druckschalter|druckwächter|drucksensor)\w*"),
    ("Magnetkupplung",      "E", r"magnetkupplung\w*"),
    ("Spannungsteiler",     "E", r"spannungsteiler\w*"),
    ("Steuergerät",         "E", r"steuergerät\w*"),
    ("Expansionsventil",    "K", r"(expansionsventil|blockexpansionsventil)\w*"),
    ("Festdrossel",         "K", r"festdrossel\w*"),
    ("Filtertrockner",      "V", r"(filtertrockner|trocknereinsatz|trockenmittel)\w*"),
    ("Pollenfilter",        "V", r"(pollenfilter|innenraumfilter)\w*"),
    ("Klimaservice",        "V", r"(klimaservice\w*|servicegerät\w*|klimaservicegerät\w*)"),
    ("Serviceabsperrschieber", "V", r"(serviceabsperrschieber|absperrschieber)\w*"),
    ("kritischer Punkt",    "S", r"(kritisch\w*|überkritisch\w*|transkritisch\w*|unterkritisch\w*)"),
    ("Dampftafel",          "S", r"(dampftafel|dampfdruckkurve|dampfdrucktabelle)\w*"),
    ("Siedetemperatur",     "S", r"(siedepunkt|siedetemperatur|siedet)\w*"),
    ("Sublimation",         "S", r"(sublim\w*|trockeneis\w*|tripelpunkt\w*)"),
    ("Verdampfer",          "K", r"verdampfer\w*"),
    ("Verflüssiger",        "K", r"(verflüssiger|kondensator|gaskühler)\w*"),
    ("Verdichter",          "K", r"(verdichter|kompressor|kompressoren)\w*"),
    ("Wärmepumpe",          "K", r"wärmepumpe\w*"),
    ("Wärmetauscher",       "K", r"wärmetauscher\w*"),
    # -- allgemeine Begriffe ------------------------------------------------
    ("Kältemittel",         "S", r"kältemittel\w*"),
    ("R134a",               "S", r"r134a"),
    ("R1234yf",             "S", r"r1234yf"),
    ("R744",                "S", r"(r744|co2|co₂)"),
    ("R290",                "S", r"(r290|propan)"),
    ("GWP",                 "S", r"(gwp|treibhauspotenzial|treibhausgas)\w*"),
    ("Enthalpie",           "S", r"enthalpie\w*"),
    ("Druck",               "M", r"(druck|drucks|drückes|drücke|drücken|druckes)"),
    ("Temperatur",          "M", r"(temperatur|temperaturen|temperaturmessung)"),
    ("Manometer",           "M", r"manometer\w*"),
    ("Leckage",             "M", r"(leckage\w*|undicht\w*|leckortung\w*|lecksuche\w*)"),
    ("verstopft",           "M", r"verstopf\w*"),
    ("Schauglas",           "M", r"schauglas\w*"),
    ("Diagnose",            "M", r"(diagnose\w*|fehlersuche\w*)"),
    ("Überhitzung",         "K", r"überhitz\w*"),
    ("Unterkühlung",        "K", r"unterkühl\w*"),
    ("Drosselung",          "K", r"(drossel|drosselung|drosselorgan|gedrosselt)\w*"),
    ("Kreislauf",           "K", r"(kreislauf|kreisprozess|kältekreis)\w*"),
    ("Wärme",               "K", r"(wärme|wärmen|wärmemenge|wärmeabgabe|wärmeaufnahme)"),
    ("Trockner",            "V", r"trockner\w*"),
    ("Absaugen",            "V", r"absaug\w*"),
    ("Evakuieren",          "V", r"evakuier\w*"),
    ("Vakuum",              "V", r"vakuum\w*"),
    ("Spülen",              "V", r"(spül\w*|gespült)"),
    ("Füllmenge",           "V", r"(füllmenge\w*|füllgewicht\w*)"),
    ("Auffüllen",           "V", r"(auffüll\w*|befüll\w*)"),
    ("Gebläse",             "E", r"gebläse\w*"),
    ("Lüfter",              "E", r"lüfter\w*"),
    ("NTC",                 "E", r"ntc"),
    ("PWM",                 "E", r"(pwm|tastverhältnis)\w*"),
    ("Sachkunde",           "R", r"(sachkund\w*|sachkenntnis\w*)"),
    ("UVV",                 "R", r"(uvv|dguv|betrsichv)"),
    ("F-Gas",               "R", r"f-gas\w*"),
    ("Schutzausrüstung",    "R", r"(schutzbrille\w*|schutzhandschuh\w*|schutzausrüstung\w*)"),
    ("Erfrierung",          "R", r"erfrier\w*"),
]

WORT = re.compile(r"[A-Za-zÄÖÜäöüß0-9][A-Za-zÄÖÜäöüß0-9\-₂]*")


def korpus():
    """Dateiname -> Fließtext ohne Frontmatter und ohne Codeblöcke."""
    for f in sorted(glob.glob("*.md")):
        if f in AUSGENOMMEN:
            continue
        t = open(f, encoding="utf-8").read()
        t = re.sub(r"^---\n.*?\n---\n", "", t, count=1, flags=re.S)   # Frontmatter
        t = re.sub(r"```.*?```", " ", t, flags=re.S)                   # Codeblöcke
        yield f, t.lower()


def zaehlen():
    muster = [(name, kat, re.compile(f"^(?:{pat})$")) for name, kat, pat in BEGRIFFE]
    n = {name: 0 for name, _, _ in muster}
    docs = {name: set() for name, _, _ in muster}
    dateien = 0
    for f, text in korpus():
        dateien += 1
        for w in WORT.findall(text):
            for name, _, rx in muster:          # erster Treffer gewinnt
                if rx.match(w):
                    n[name] += 1
                    docs[name].add(f)
                    break
    return n, docs, dateien


if __name__ == "__main__":
    n, docs, dateien = zaehlen()
    kat = {name: k for name, k, _ in BEGRIFFE}
    print(f"# Korpus: {dateien} Notizen", file=sys.stderr)
    print("Begriff\tKategorie\tn\tNotizen")
    for name in sorted(n, key=lambda x: (-n[x], x)):
        if n[name] == 0:
            continue
        print(f"{name}\t{kat[name]}\t{n[name]}\t{len(docs[name])}")
