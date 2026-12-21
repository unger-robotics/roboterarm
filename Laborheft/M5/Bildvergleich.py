"""Vergleich M5 aus dem Laborheft. Python 3.9 oder neuer, ohne weitere Pakete."""
import argparse
import csv
from collections import Counter
import math
from pathlib import Path
from statistics import mean

KLASSEN = ['Blau', 'Rot', 'Grün', 'Gelb', 'Schwarz', 'Lila', 'Leer']
METHODEN = ('OpenCV', 'KI')
LICHT = ('L1', 'L2', 'L3')


def einlesen(pfad):
    daten, ids = [], set()
    with Path(pfad).open(encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')
        pflicht = {'Bild_ID', 'Licht', 'Referenz', 'OpenCV', 'KI', 'OpenCV_ms', 'KI_ms'}
        if not pflicht.issubset(reader.fieldnames or []):
            raise ValueError('Spaltennamen prüfen. Trennzeichen ist das Semikolon.')
        for i, row in enumerate(reader, 2):
            if None in row or None in row.values():
                raise ValueError(f'Zeile {i}: Spaltenzahl stimmt nicht.')
            r = {k: v.strip() for k, v in row.items()}
            if not r['Bild_ID'] or r['Bild_ID'] in ids:
                raise ValueError(f'Zeile {i}: Bild-ID fehlt oder ist doppelt.')
            ids.add(r['Bild_ID'])
            if not any(r[k] for k in ('Referenz', 'OpenCV', 'KI', 'OpenCV_ms', 'KI_ms')):
                continue
            if r['Licht'] not in LICHT or r['Referenz'] not in KLASSEN:
                raise ValueError(f'Zeile {i}: Lichtlage oder Referenz prüfen.')
            for method in METHODEN:
                if r[method] not in KLASSEN + ['Unklar']:
                    raise ValueError(f'Zeile {i}: {method} fehlt oder ist ungültig. Ausfälle als Unklar erfassen.')
                key = method + '_ms'
                if r[key]:
                    try:
                        val = float(r[key].replace(',', '.'))
                        if not math.isfinite(val) or val < 0:
                            raise ValueError
                    except ValueError:
                        raise ValueError(f'Zeile {i}: {key} muss eine nichtnegative Zahl sein.') from None
                    r[key] = val
            daten.append(r)
    if any(n > 5 for n in Counter((r['Licht'], r['Referenz']) for r in daten).values()):
        raise ValueError('Mehr als fünf Bilder je Klasse und Lichtlage. Zusatzbilder getrennt auswerten.')
    return daten


def paare(daten):
    z = Counter((r['OpenCV'] == r['Referenz'], r['KI'] == r['Referenz']) for r in daten)
    return z[True, True], z[True, False], z[False, True], z[False, False]


def quote(a, b):
    return f'{a}/{b} ({100*a/b:.1f} %)'.replace('.', ',') if b else 'nicht definiert'


def bericht(label, daten):
    if not daten:
        return
    n = len(daten)
    beide, cv, ki, falsch = paare(daten)
    print(f'\n{label}  n = {n}')
    print(f'Beide richtig {beide} | nur OpenCV {cv} | nur KI {ki} | beide falsch {falsch}')
    print('Differenz KI minus OpenCV in Prozentpunkten', f'{100*(ki-cv)/n:+.2f}'.replace('.', ','))
    for m in METHODEN:
        richtig = sum(r[m] == r['Referenz'] for r in daten)
        leere = [r for r in daten if r['Referenz'] == 'Leer']
        fp = sum(r[m] in KLASSEN[:-1] for r in leere)
        unklar = sum(r[m] == 'Unklar' for r in daten)
        zeiten = [r[m+'_ms'] for r in daten if r[m+'_ms'] != '']
        print(m, 'Treffer', quote(richtig, n), '| Leerbild-Fehlalarme', quote(fp, len(leere)), '| Unklar', unklar)
        if zeiten:
            print(f'Mittlere Zeit {mean(zeiten):.1f} ms aus {len(zeiten)} von {n} Messungen'.replace('.', ','))
        print('Referenz / erkannt  ' + ' '.join(f'{k:>7}' for k in KLASSEN+['Unklar']))
        for k in KLASSEN:
            werte = Counter(r[m] for r in daten if r['Referenz'] == k)
            print(f'{k:19} ' + ' '.join(f'{werte[j]:7d}' for j in KLASSEN+['Unklar']))
    print('Nur eine Methode richtig:', ', '.join(r['Bild_ID'] for r in daten if (r['OpenCV']==r['Referenz']) != (r['KI']==r['Referenz'])) or 'keine')


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('datei', type=Path, nargs='?', default=Path(__file__).with_suffix('.csv'))
    args = arg.parse_args()
    try:
        daten = einlesen(args.datei)
    except (OSError, ValueError, csv.Error) as e:
        arg.error(str(e))
    print('Vollständiger Prüfsatz' if len(daten) == 105 else 'Zwischenstand', len(daten), 'von 105 Bildern')
    for licht in LICHT:
        bericht(licht, [r for r in daten if r['Licht']==licht])
    bericht('Gesamt', daten)


if __name__ == '__main__':
    main()
