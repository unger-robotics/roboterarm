---
titel: "RC-Servo-Roboterarm – Offene Punkte aus der Überarbeitung"
typ: aufgaben
tags: [roboterarm, rc-servo, aufgaben, ueberarbeitung]
verwandt: ["[[rc-servo-roadmap]]", "[[rc-servo-plaene]]", "[[rc-servo-stueckliste]]"]
status: offen
---

# RC-Servo-Roboterarm – Offene Punkte aus der Überarbeitung

**KI:** Claude Opus 5.5 · **Version:** 2026-12-14

Am 14.12.2026 wurden `doku/`, `latex/` und `README.md` in drei getrennten Durchgängen überarbeitet: Argumentation und Logik, sprachliche Klarheit, Rechtschreibung und Formalia (Loviscach 2025, Abschnitt „Strategien für den Schreibprozess“). Was eindeutig war, ist geändert (Commits eb12d35, b8c7f20, b7721cb, 737f04b). Die Punkte, die danach eine Entscheidung des Verfassers brauchten, sind bis auf die folgenden abgearbeitet; die erledigten Punkte stehen in der Fassung von Commit 7ae7f9a (`git show 7ae7f9a:doku/projekt/rc-servo-offene-punkte.md`). Offen bleiben Entscheidungen des Verfassers, Messungen und Angaben, die nur der Nutzer machen kann.

## Sicherheit und Messkonzept (Dokument 20)

- [ ] FMEA: Die Werte $B'$, $A'$ und $E'$ von F4 und alle Werte von F12 und F13 hat die KI am 14.12.2026 vorgeschlagen; der Verfasser prüft sie (Dokument 20, Abschnitt 4.2).
- [ ] Injektionstests nach Abschnitt 4.5 von Dokument 20: Der USB-Abriss (HIL am Arm, Beobachtung und Strom am Netzteil protokollieren) ist noch nicht gefahren. Der Prompt-Grenzfall steht seit 14.12.2026 als SIL-Test in `tests/test_prompt_grenzfall.py`; offen ist der eine Lauf mit dem lokalen LLM (Befehl in [[befehle]]), sobald Ollama und das Modell auf dem Mac installiert sind.

## Stückliste

- [ ] [[rc-servo-stueckliste]]: Messbereich und Teilung der Küchenwaage eintragen; sie ist das zweite Kraftmessmittel neben dem Kraftmesser.

## IMRAD-Bericht

- [ ] [[bericht_imrad]]: Die Stichwortgerüste (SCHREIBIMPULS, GEPLANT) beim Ausformulieren in Absätze umsetzen, wie Loviscach verlangt. Das bleibt Aufgabe des Nutzers: Die Schreibimpulse sind zum Selbstverfassen gedacht, die GEPLANT-Teile brauchen erst die Messwerte aus MS2 bis MS4.
- [ ] [[bericht_imrad]]: Die Untertitelzeile nennt den Arm „cyber-physisch“. Seit 14.12.2026 ist entschieden, dass das LLM lokal auf dem Mac läuft. Damit reicht die Planung nicht mehr über die Systemgrenze, und Stufe 0 bleibt nach Loviscachs Kriterium mechatronisch (Abschnitt „Einordnung als cyber-physisches System“). Der Verfasser entscheidet, ob der Untertitel so bleibt.

## Dokument 15

- [ ] Die Gesamtkosten sind nach dem Slicer-Lauf nicht nachgerechnet; der Kasten oben im Dokument vermerkt das. Ein Filamentpreis fehlt noch (Nutzer, 14.12.2026: offen lassen).

# Quellen

Loviscach, J. (2025): *Aufbau und Form wissenschaftlicher Arbeiten.* Lehrtext zum Modul Regenerative Energiewirtschaft, Wintersemester 2025/26, Version 2025-11-08. Online unter [j3l7h.de/lectures/2526ws](https://j3l7h.de/lectures/2526ws/). Lokale Kopie `2526ws_lehrmaterial_roboterarm/Regenerative_Energiewirtschaft/Material/Aufbau_und_Form.docx`.
