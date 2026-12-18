# RC-Servo-Roboterarm – Kompakte Download- und Zitierliste (v5)
#roboterarm #rc-servo #quellen #imrad
Stand: 2026-12-14 (Version 5)  
Hinweis zur Urheberschaft: Erstellt mit KI-Unterstützung (Gemini), von Jan Unger gepromptet – bibliografische Details in v5 gegen Online-Primärquellen geprüft, am 14.12.2026 erneut über Crossref, arXiv-API und die Links (Dagalakis, Powers, Zimmermann, Szeliski und Verlag des Springer-Handbuchs berichtigt). Vor einer Zitation im Bericht muss dennoch jede verwendete Quelle selbst heruntergeladen, gelesen und verifiziert werden.

**Wichtige Zitierregeln aus dem Kurs:**
* **Nur zitieren, was tatsächlich selbst gelesen wurde** (wichtig für das Kolloquium). In `references.bib` ist `urldate` deshalb bewusst als auszufüllender Kommentar hinterlegt – erst nach eigenem Abruf eintragen.
* **Keine ISBN/ISSN im Literaturverzeichnis** (aus `references.bib` entfernt); **DOIs** hingegen angeben, sobald verfügbar.
* **Gesetze und EU-Verordnungen** (z. B. Art. 5 Abs. 1 DSGVO, Verordnung (EU) 2023/988 [ProdSVO], Verordnung (EU) 2023/1230 [Maschinenverordnung]) werden direkt im Text präzise benannt und gehören **nicht** ins Literaturverzeichnis; **Normen** hingegen gehören ins Literaturverzeichnis (sofern selbst gelesen; sonst die gelesene Sekundärquelle zitieren).
* **Hersteller-Webseiten und Programme** gehören im Bericht in Fußnoten, nicht ins Literaturverzeichnis. Bei den vier technischen Datenblättern/Handbüchern in Abschnitt 3 entscheiden, ob sie im Abschnitt *Quellen* oder als Fußnoten stehen sollen.

---

## 1. Die zwei Fachbücher & empfohlene Kapitel (kostenpflichtig – optional)

*Hinweis: Erst nach Kauf/Ausleihe und tatsächlicher Lektüre im Bericht zitieren.*

### 1.1 Springer Handbook of Robotics (2. Aufl., 2016) – *Tertiärliteratur / Handbuch*
* **Gesamtwerk (`@siciliano2016handbook`):** Siciliano, B. & Khatib, O. (Hrsg., 2016): *Springer Handbook of Robotics* (2. Aufl.). Cham: Springer International Publishing. [DOI](https://doi.org/10.1007/978-3-319-32552-1)
  * **Kap. 4 – Mechanism and Actuation (`@scheinman2016mechanism`, Kaufempfehlung 1):** Scheinman, V., McCarthy, J. M. & Song, J.-B. (2016), S. 67–90. Fokus: 4.4, 4.6–4.9 (*Robot Performance*) für **M1–M3, M6, ANF-AUF-01**. [Kapitel-DOI](https://doi.org/10.1007/978-3-319-32552-1_4)
  * **Kap. 54 – Industrial Robotics (`@haegele2016industrial`, Kaufempfehlung 2 – Fokus Leitfrage):** Hägele, M., Nilsson, K., Pires, J. N. & Bischoff, R. (2016), S. 1385–1422. Fokus: 54.3–54.7 als Industrie-Benchmark für **ANF-AUF-06** („Spielzeug oder mehr?“). [Kapitel-DOI](https://doi.org/10.1007/978-3-319-32552-1_54)
  * **Kap. 6 – Model Identification (`@hollerbach2016identification`, Alternative zu Kap. 54 – Fokus Messtechnik/M3):** Hollerbach, J., Khalil, W. & Gautier, M. (2016), S. 113–138. Fokus: 6.2 (*Kinematic Calibration*) für **M3** und Tabellen-Kinematik. [Kapitel-DOI](https://doi.org/10.1007/978-3-319-32552-1_6)
  * **Hinweis zu Kap. 34:** **Kapitel 34 (*Visual Servoing*) musst du nicht kaufen**, weil es als offizielles Autoren-PDF legal frei auf HAL Inria liegt (siehe Punkt 1 unter den 0-€-Quellen).

### 1.2 Robotics, Vision and Control (Python, 2023) – *Tertiärliteratur / Lehrbuch*
* **Gesamtwerk (`@corke2023robotics`):** Corke, P. (2023): *Robotics, Vision and Control: Fundamental Algorithms in Python* (3. Aufl., Springer Tracts in Advanced Robotics, Bd. 146). Cham: Springer. [Buch beim Verlag (DOI)](https://doi.org/10.1007/978-3-031-06469-2) | [Offizielle Buchseite & Python-Ressourcen (kostenlos)](https://petercorke.com/rvc3p/home/)
  * Besonders relevant für deinen Python-/Vision-Stack: **Kap. 2** (*Representing Position & Orientation*), **Kap. 7** (*Robot Arm Kinematics*), **Kap. 10 / Teil IV** (*Computer Vision*) und **Kap. 15** (*Visual Servoing*).

---

## 2. Kostenlose 0-€-Quellen mit direktem Download (vor Zitation selbst lesen & prüfen)

### 2.1 Robotik, Kinematik & Messtechnik
1. **Chaumette, F., Hutchinson, S. & Corke, P. (2016) (`@chaumette2016visual`)** – *Tertiär-/Handbuchkapitel (Autoren-PDF)*: *Visual Servoing* – **Kapitel 34 aus dem *Springer Handbook of Robotics* (2. Aufl., S. 841–866)**; kein Kauf nötig, da das offizielle Autoren-PDF legal frei auf HAL Inria liegt (Eye-to-Hand vs. Look-and-Move, Latenz-Einordnung in M4). [DOI](https://doi.org/10.1007/978-3-319-32552-1_34) | [HAL Inria (PDF-Download)](https://inria.hal.science/hal-01355384)
2. **Lynch, K. M. & Park, F. C. (2017) (`@lynch2017modern`)** – *Tertiärliteratur / Lehrbuch (offizielles Preprint-PDF, Titelseite: May 3, 2017)*: *Modern Robotics: Mechanics, Planning, and Control*. Cambridge University Press (Kinematik, Statik/Drehmomente für M1, ANF-AUF-01, ANF-AUF-02). [Direkt-PDF (MR.pdf)](https://hades.mech.northwestern.edu/images/7/7f/MR.pdf)
3. **JCGM (2008): JCGM 100:2008 (GUM) (`@jcgm2008gum`)** – *Institutioneller Leitfaden / Standard (BIPM)*: *Evaluation of measurement data – Guide to the expression of uncertainty in measurement* (Messunsicherheit und Fehlerfortpflanzung für M1–M3). [Direkt-PDF (BIPM)](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf)
4. **Dagalakis, N. G. (1998) (`@dagalakis1998standards`)** – *Handbuchkapitel (Kap. 27 in Nof, S. Y. (Hrsg.): Handbook of Industrial Robotics, 2. Aufl., Wiley; Jahr nach NIST-Eintrag, Seiten im Buch nachsehen; freie Fassung bei NIST)*: *Industrial Robotics Standards* (ISO-9283-Kennwerte für Positionier- und Wiederholgenauigkeit, M3, ANF-AUF-06). [Direkt-PDF (NIST)](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=820605)
5. **IHK (o. J.) (`@ihk_din461`)** – *Institutioneller Leitfaden*: *Anleitung zur graphischen Darstellung in Koordinatensystemen* (angelehnt an DIN 461; Grundlage für die Matplotlib-Diagramme zu M1–M4). [Direkt-PDF (IHK)](https://www.ihk.de/blueprint/servlet/resource/blob/3756624/1155ec73711414b1b5b5855761651145/elektroberufe-teil1-graphische-darstellung-data.pdf)

### 2.2 Computer Vision, Evaluation & KI im Betrieb
6. **Szeliski, R. (2022) (`@szeliski2022vision`)** – *Tertiärliteratur / Lehrbuch (offizieller elektronischer Final Draft)*: *Computer Vision: Algorithms and Applications* (2. Aufl., Springer, DOI `10.1007/978-3-030-34372-9`; Farbräume, Filter, Homographie, Bildrate für M2, M5, ANF-AUF-03). [Offizielle Buchseite & PDF-Download](https://szeliski.org/Book/)
7. **Powers, D. M. W. (2020) (`@powers2020evaluation`)** – *Sekundär-/Methodenpapier (arXiv-Fassung v1 vom 11.10.2020 eines Zeitschriftenartikels: International Journal of Machine Learning Technology 2(1), 2011, S. 37–63; die Zeitschrift ist laut Autor eingestellt, die arXiv-Fassung behebt die Satzfehler des Verlags)*: *Evaluation: from precision, recall and F-measure to ROC, informedness, markedness and correlation* (Metriken der Konfusionsmatrix inkl. Basisraten-Abhängigkeit für M5, ANF-AUF-03). [DOI](https://doi.org/10.48550/arXiv.2010.16061) | [Direkt-PDF](https://arxiv.org/pdf/2010.16061)
8. **Yang, J. et al. (2023) (`@yang2023som`)** – *Primärliteratur (arXiv-Preprint, nicht peer-reviewt)*: *Set-of-Mark Prompting Unleashes Extraordinary Visual Grounding in GPT-4V* (Basis für die Kegel-Nummerierung im Bild, M5, ANF-AUF-03, ANF-AUF-05). [DOI](https://doi.org/10.48550/arXiv.2310.11441) | [Direkt-PDF](https://arxiv.org/pdf/2310.11441)
9. **Liu, F., Fang, K., Abbeel, P. & Levine, S. (2024) (`@liu2024moka`)** – *Primärliteratur (arXiv-Preprint; auch Konferenzbeitrag RSS 2024)*: *MOKA: Open-World Robotic Manipulation through Mark-Based Visual Prompting* (*Hinweis: Exakte arXiv-Version prüfen – v1 hieß „Open-Vocabulary“, ab v2/v3 „Open-World“*; Bildmarken im Kamerabild, ANF-AUF-04, ANF-AUF-05). [DOI](https://doi.org/10.48550/arXiv.2403.03174) | [Direkt-PDF](https://arxiv.org/pdf/2403.03174)
10. **Firoozi, R. et al. (2023) (`@firoozi2023foundation`)** – *Sekundärliteratur / Survey (arXiv-Preprint Dez. 2023; begutachtete Journal-Fassung: IJRR 2025, Vol. 44, No. 5, S. 701–739, DOI `10.1177/02783649241281508`)*: *Foundation Models in Robotics: Applications, Challenges, and the Future* (*Exakt die tatsächlich gelesene Fassung zitieren*; Latenz, Halluzinationen, Erklärbarkeit und Sicherheitsgrenzen, M4, ANF-AUF-05). [DOI (Preprint)](https://doi.org/10.48550/arXiv.2312.07843) | [Direkt-PDF (arXiv)](https://arxiv.org/pdf/2312.07843)

### 2.3 Sicherheit, Risikoanalyse & Industrie-Benchmark
11. **Leveson, N. G. & Thomas, J. P. (2018) (`@leveson2018stpa`)** – *Institutionelles Handbuch (MIT)*: *STPA Handbook* (MIT Partnership for Systems Approaches to Safety and Security; Basis für systemorientierte Analyse unsicherer Kontrollaktionen, Schutzschicht und Sicherheitsproben, ANF-AUF-04). [Direkt-PDF (MIT)](https://psas.scripts.mit.edu/home/get_file.php?name=STPA_handbook.pdf)
12. **DGUV (2015): DGUV Information 209-074 (`@dguv2015_209_074`)** – *Institutionelle Publikation (Unfallversicherung)*: *Industrieroboter* (Kinematik-Typen, Schutzmaßnahmen, Abgrenzung für ANF-AUF-01 & ANF-AUF-06). [Direkt-PDF (BGHM)](https://www.bghm.de/fileadmin/user_upload/Arbeitsschuetzer/Gesetze_Vorschriften/Informationen/209-074.pdf)
13. **DGUV Fachbereich Holz und Metall (2017): FB HM-080 (`@dguv2017_fbhm080`)** – *Institutionelle Publikation (Unfallversicherung)*: *Kollaborierende Robotersysteme – Planung von Anlagen mit der Funktion „Leistungs- und Kraftbegrenzung“* (Kraft-/Druckgrenzwerte für M6 & ANF-AUF-06). [Direkt-PDF (DGUV)](https://www.dguv.de/medien/fb-holzundmetall/publikationen-dokumente/infoblaetter/infobl_deutsch/080_roboter.pdf)
14. **Zimmermann, J. (2023) (`@zimmermann2023sicherheit`)** – *Fachzeitschriftenbeitrag (IFA/DGUV)*: *Sicherheit von Kollaborierenden Robotern richtig bewerten – Zum Stand der Forschung* (*sicher ist sicher* 74 (3), März 2023, S. 122–127; ANF-AUF-06). [Direkt-PDF (DGUV/IFA)](https://www.dguv.de/medien/ifa/de/akt/pdf/sis_2023_zimmermann.pdf)

---

## 3. Hardware-Primärquellen (bereits lokal im Projektordner gelesen)

*Hinweis nach `Quellen.docx` & `Zitieren.docx`: Herstellerangaben liefern technische Basisdaten, können aber vereinfacht oder optimistisch sein und sind am eigenen Aufbau zu prüfen (vgl. gemessener PCA9685-Takt 25,848 MHz gegen den typischen Wert 25 MHz im Datenblatt). Diese vier Dokumente sind laut `rc-servo-plaene` bereits am 02.12.2026 gelesen worden.*

15. **NXP Semiconductors (2009) (`@nxp2009pca9685`)** – *PCA9685. 16-channel, 12-bit PWM Fm+ I2C-bus LED controller*, Product data sheet PCA9685_2, Rev. 02, 16.07.2009 (`doku/datenblatt/PCA96_datasheet.pdf`).
16. **Waveshare (2018) (`@waveshare2018hat`)** – *Servo Driver HAT. User Manual*, 13 Seiten, 04.09.2018 (`doku/datenblatt/Servo_Driver_HAT_User_Manual_EN.pdf`).
17. **Waveshare (2019) (`@waveshare2019arm`)** – *Robot Arm Assembly*, Aufbauanleitung zum Arm-Bausatz, 17.04.2019 (Datum aus den PDF-Metadaten) (`doku/datenblatt/Robot_arm_kit_assembly_en.pdf`).
18. **Waveshare (2022) (`@waveshare2022schematic`)** – *Servo Driver HAT Schematic*, Schaltplan, 18.07.2022 (`doku/datenblatt/Servo_Driver_HAT_Schematic_.pdf`).

### 3.1 Lehrmaterial der Vorlesung (lokal gelesen)

19. **Loviscach, J. (2025) (`@loviscach2025einfuehrung`)** – *Lehrtext*: *Einführung in cyber-physische Systeme*, Vorlesung Cyber-physische Systeme, Wintersemester 2025/26, Version 2025-10-13; laut Kopfzeile von Claude Sonnet 4.5 aus der Stichwortsammlung des Autors erzeugt. Abgrenzung CPS gegen Mechatronik (Vernetzung über Systemgrenzen) für die Einordnung im Bericht. Lokale Kopie `Cyber-physische_Systeme/Material/Einfuehrung.docx` (Dokument 19, Quellen: Loviscach 2025/2026a).

---

## 4. Schnellzuordnung zu Messreihen (M1–M6) und Anforderungen (ANF-AUF-01 bis -06)

| Projektpunkt | Primäre 0-€-Quellen (BibTeX-Keys) | Optionale Kauf-Kapitel |
| :--- | :--- | :--- |
| **M1** (Kraft/Drehmoment) & **ANF-AUF-02** | `@lynch2017modern`, `@jcgm2008gum`, `@ihk_din461` | `@scheinman2016mechanism` |
| **M2** (Elastizität/Nachschwingen) | `@szeliski2022vision`, `@jcgm2008gum`, `@ihk_din461` | `@scheinman2016mechanism` |
| **M3** (Wiederholgenauigkeit/Umkehrspiel) | `@dagalakis1998standards`, `@jcgm2008gum`, `@ihk_din461` | `@scheinman2016mechanism`, `@hollerbach2016identification` |
| **M4** (Latenz Bus & Kamera) | `@chaumette2016visual`, `@firoozi2023foundation`, `@ihk_din461` | – |
| **M5** (Erkennung L1–L3) & **ANF-AUF-03** | `@szeliski2022vision`, `@powers2020evaluation`, `@yang2023som` | `@corke2023robotics` |
| **M6** (Bilanz, Bedientest) | `@dguv2017_fbhm080` | `@scheinman2016mechanism` |
| **ANF-AUF-01** (Kit-Auswahl) | `@dguv2015_209_074`, `@lynch2017modern`, `@waveshare2019arm` | `@scheinman2016mechanism` |
| **ANF-AUF-04** (Sortieren & Sicherheit) | `@liu2024moka`, `@leveson2018stpa` | – |
| **ANF-AUF-05** (KI erklären) | `@firoozi2023foundation`, `@yang2023som`, `@liu2024moka` | – |
| **ANF-AUF-06** („Spielzeug oder mehr?“) | `@dguv2015_209_074`, `@dguv2017_fbhm080`, `@zimmermann2023sicherheit`, `@dagalakis1998standards` | `@haegele2016industrial` |
