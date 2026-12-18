---
title: "Workspace-Heatmap auf dem 4-DOF-Arm: Anleitung & Python-Skript"
frage_nr: 16
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Messtechnik & Code"
frage: "ich mach den phasenplan zu ende beginne Workspace-Heatmap auf deinem aktuellen 4-DOF-Arm ausmessen und projekt danach Einzelarm SO(101) (~170 €) mit option Leader + Follower (~330 €)"
anhaenge: []
tags:
  - roboterarm
  - heatmap
  - python
  - parallaxe
  - aruco
  - so101
---

# Workspace-Heatmap auf dem 4-DOF-Arm: Anleitung & Python-Skript

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Ich mache den Phasenplan zu Ende, beginne die Workspace-Heatmap auf dem aktuellen 4-DOF-Arm auszumessen – und das Projekt danach wird der Einzelarm SO(101) ($\approx 170\,\text{€}$) mit Option Leader + Follower ($\approx 330\,\text{€}$).

> [!note] Stand 13.12.2026
>
> Umgesetzt ist das Gerüst in `experiments/workspace_heatmap.py` gegen `RobotArmBase` (Greifer-Marker ID 10, CSV nach `templates/messprotokoll_vorlage.csv`, Befehle in `messungen/befehle.md`). Die Greifhöhe ist heute $16\text{ mm}$ statt `Z_GREIF = 15.0` (`z_greif_mm` in `config/waveshare_4dof.yaml`). In Greifhöhe erreicht der Arm nur den Ring $R \approx 154{,}5\text{–}176\text{ mm}$ um die Drehachse; ein Raster über das ganze DIN-A4-Blatt trifft daher meist unerreichbare Punkte. Die Messfahrt für M3 ist auf Stufe 0 deshalb das Polarraster `experiments/kreisscheibe.py`. Offen: `std_mm` (hier und in `experiments/workspace_heatmap.py`) ist die Streuung der Abstände zum Mittelpunkt, nicht die Wiederholgenauigkeit $s_r$ nach Dokument 20, Abschnitt 2.3 (M3).

## 1. Vorab einmalig mit dem Lineal ausmessen

Da der Greifer-ArUco-Marker auf Höhe $h_{\text{marker}} > 0$ und leicht hinter den Greifbacken sitzt, werden vier geometrische Größen (alle in $\text{mm}$) benötigt:

* **Kamerahöhe $H_{\text{cam}}$:** Senkrechter Abstand von der Linse der Logitech C270 HD bis zur Oberfläche des DIN-A4-Blatts.
* **Kamera-Lotpunkt $(x_{\text{cam}}, y_{\text{cam}})$:** Punkt auf dem DIN-A4-Blatt exakt senkrecht unter der Kameralinse.
* **Markerhöhe $h_{\text{marker}}$:** Abstand vom DIN-A4-Blatt bis zur Oberseite des Greifer-ArUco-Markers bei Greifhöhe $z = z_{\text{greif}}$.
* **TCP-Offset $d_{\text{tip}}$:** Horizontaler Abstand in Greifrichtung von der Mitte des Greifer-Markers bis zur Mitte zwischen den Greifbacken (geschätzt $35\text{--}45\text{ mm}$).

### Mathematische Umrechnung auf den echten TCP

1. **Parallaxenkorrektur** der über die Homographie bestimmten Marker-Mitte $(x_{\text{proj}}, y_{\text{proj}})$:
   $$x_{\text{marker}} = x_{\text{cam}} + (x_{\text{proj}} - x_{\text{cam}}) \cdot \left(1 - \frac{h_{\text{marker}}}{H_{\text{cam}}}\right)$$
   $$y_{\text{marker}} = y_{\text{cam}} + (y_{\text{proj}} - y_{\text{cam}}) \cdot \left(1 - \frac{h_{\text{marker}}}{H_{\text{cam}}}\right)$$
2. **Versatz zur Greiferspitze (TCP)** mit dem aus den 4 Marker-Ecken bestimmten normierten Vorwärtsvektor $\vec{u}_{\text{fwd}}$:
   $$\vec{p}_{\text{TCP}} = \vec{p}_{\text{marker}} + d_{\text{tip}} \cdot \vec{u}_{\text{fwd}}$$
3. **Euklidischer Positionsfehler** am Sollpunkt $(x_{\text{soll}}, y_{\text{soll}})$:
   $$e(x, y) = \sqrt{(x_{\text{TCP}} - x_{\text{soll}})^2 + (y_{\text{TCP}} - y_{\text{soll}})^2}$$

## 2. Messprotokoll für den Scan
1. Gleichmäßiges Raster ($15\text{ mm}$ oder $20\text{ mm}$) über das DIN-A4-Blatt erzeugen und per IK vorfiltern.
2. Jeden Punkt auf $z_{\text{greif}}$ anfahren (bei weiten Sprüngen über $z_{\text{safe}}$ anheben).
3. Ausschwingzeit $t_{\text{settle}} = 0{,}5\text{ s}$ abwarten und über $N = 8\text{--}10$ Frames mitteln.
4. Optional für die Backlash-Messung: mittlere Reihe einmal von links nach rechts und einmal von rechts nach links abfahren.

## 3. Python-Grundgerüst

```python
import csv
import time
import numpy as np
import matplotlib.pyplot as plt

# === 1. DEINE MESSWERTE (einmalig mit Lineal bestimmen, alles in mm) ===
H_CAM = 450.0              # Höhe Kameralinse über DIN-A4-Blatt
X_CAM, Y_CAM = 0.0, 105.0  # Punkt senkrecht unter der Kamera im Blatt-Koordinatensystem
H_MARKER = 55.0            # Höhe des Greifer-Markers über dem Blatt bei z = Z_GREIF
D_TIP = 40.0               # Abstand Marker-Mitte -> Greifbacken-Mitte (in Blickrichtung)

Z_GREIF = 15.0             # Normale Greifhöhe
Z_SAFE = 55.0              # Sichere Transithöhe
SETTLE_TIME = 0.5          # Ausschwingzeit in Sekunden
N_FRAMES = 8               # Anzahl Kamerabilder pro Messpunkt zum Mitteln


# === 2. VORHANDENE FUNKTIONEN HIER EINHÄNGEN ===
def ik_is_reachable(x: float, y: float, z: float) -> bool:
    """Prüft mit der IK, ob (x, y, z) innerhalb der Servo-Limits liegt."""
    raise NotImplementedError


def move_arm_to(x: float, y: float, z: float) -> None:
    """Fährt den 4-DOF-Arm sanft zu (x, y, z)."""
    raise NotImplementedError


def read_gripper_marker_corners_mm() -> np.ndarray | None:
    """
    Liest 1 Kamerabild, findet den Greifer-ArUco-Marker und transformiert seine
    4 Ecken per Homographie in Blatt-Koordinaten: Shape (4, 2) in mm.
    Reihenfolge wie von cv2.aruco: [top-left, top-right, bottom-right, bottom-left].
    Gibt None zurück, wenn der Marker nicht erkannt wurde.
    """
    raise NotImplementedError


# === 3. PARALLAXE- & TCP-KORREKTUR ===
def measure_tcp_mm() -> tuple[float, float, float] | None:
    """Mittelt N_FRAMES Messungen und liefert (x_tcp, y_tcp, std_mm)."""
    samples = []
    scale = 1.0 - (H_MARKER / H_CAM)

    for _ in range(N_FRAMES):
        corners = read_gripper_marker_corners_mm()
        if corners is None:
            continue

        center_proj = corners.mean(axis=0)
        cx = X_CAM + (center_proj[0] - X_CAM) * scale
        cy = Y_CAM + (center_proj[1] - Y_CAM) * scale

        back_mid = 0.5 * (corners[2] + corners[3])
        front_mid = 0.5 * (corners[0] + corners[1])
        fwd = front_mid - back_mid
        norm = np.linalg.norm(fwd)
        if norm < 1e-6:
            continue
        fwd_unit = fwd / norm

        tcp = np.array([cx, cy]) + D_TIP * fwd_unit
        samples.append(tcp)
        time.sleep(0.03)

    if len(samples) < 3:
        return None

    arr = np.array(samples)
    mean_xy = arr.mean(axis=0)
    std_mm = float(np.linalg.norm(arr - mean_xy, axis=1).std())
    return float(mean_xy[0]), float(mean_xy[1]), std_mm


# === 4. RASTER-SCAN AUSFÜHREN ===
def run_workspace_scan(xs, ys, csv_path="workspace_scan.csv"):
    results = []

    for row_idx, y in enumerate(ys):
        x_iter = xs if row_idx % 2 == 0 else xs[::-1]
        for x in x_iter:
            if not ik_is_reachable(x, y, Z_GREIF):
                results.append([x, y, False, False, np.nan, np.nan, np.nan, np.nan])
                continue

            move_arm_to(x, y, Z_GREIF)
            time.sleep(SETTLE_TIME)

            meas = measure_tcp_mm()
            if meas is None:
                results.append([x, y, True, False, np.nan, np.nan, np.nan, np.nan])
                continue

            x_ist, y_ist, std_mm = meas
            err = float(np.hypot(x_ist - x, y_ist - y))
            results.append([x, y, True, True, x_ist, y_ist, err, std_mm])
            print(f"Soll ({x:6.1f}, {y:6.1f}) -> Ist ({x_ist:6.1f}, {y_ist:6.1f}) | Fehler: {err:4.2f} mm")

    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["x_soll", "y_soll", "reachable", "detected", "x_ist", "y_ist", "error_mm", "std_mm"])
        writer.writerows(results)

    return results


# === 5. HEATMAP & FEHLERVEKTOREN PLOTTEN ===
def plot_workspace_heatmap(results):
    valid = [r for r in results if r[2] and r[3]]
    unreach = [r for r in results if not r[2]]

    xs = np.array([r[0] for r in valid])
    ys = np.array([r[1] for r in valid])
    dx = np.array([r[4] - r[0] for r in valid])
    dy = np.array([r[5] - r[1] for r in valid])
    errs = np.array([r[6] for r in valid])

    colors = np.where(errs <= 3.0, "#2ecc71", np.where(errs <= 6.0, "#f1c40f", "#e74c3c"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

    if unreach:
        ax1.scatter([r[0] for r in unreach], [r[1] for r in unreach],
                    c="#dddddd", marker="x", s=35, label="IK nicht erreichbar")
    ax1.scatter(xs, ys, c=colors, s=110, edgecolors="k", linewidths=0.5)
    ax1.set_title("Realer Greif-Arbeitsraum (Grün ≤3 mm | Gelb ≤6 mm | Rot >6 mm)")
    ax1.set_xlabel("x [mm]"); ax1.set_ylabel("y [mm]")
    ax1.axis("equal"); ax1.grid(True, alpha=0.3)

    sc = ax2.scatter(xs, ys, c=errs, cmap="RdYlGn_r", vmin=0, vmax=8, s=90, edgecolors="k", linewidths=0.4)
    ax2.quiver(xs, ys, dx, dy, angles="xy", scale_units="xy", scale=0.5, color="navy", width=0.004)
    plt.colorbar(sc, ax=ax2, label="Positionsfehler [mm]")
    ax2.set_title("Fehlervektoren (2× vergrößert) – zeigt systematischen Drift")
    ax2.set_xlabel("x [mm]"); ax2.set_ylabel("y [mm]")
    ax2.axis("equal"); ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig("workspace_heatmap_4dof.png", dpi=200)
    plt.show()
```

## 4. Brücke zum Folgeprojekt (SO(101) $\rightarrow$ Leader + Follower)
* **Einheitliche Python-Schnittstelle:** 4-DOF-Arm in eine Klasse mit `move_to(x, y, z)`, `set_gripper(open_ratio)` und `is_reachable(x, y, z)` kapseln $\rightarrow$ beim Umstieg auf SO(101) wird nur die Treiberklasse getauscht.
* **Upgrade-sichere Einkaufslogik:** Zuerst $6\times 12\text{ V}$-ST3215/STS3215 ($1:345$) + $1\times$ Bus-Adapter für den Follower ($\approx 170\,\text{€}$); der spätere Leader nutzt eigene $7{,}4\text{ V}$-Servos mit geringerer Untersetzung und einen zweiten Adapter – keine Doppelkäufe.

---

> **Hinweis zur DIN-konformen Visualisierung (Überarbeitung):** Die obige Plot-Funktion nutzt noch eckige Einheitenklammern (`[mm]`), eine Rot-Grün-Farbskala (`RdYlGn_r`) und PNG-Export. Für den finalen Projektbericht siehe die normgerechte, farbenblinden-taugliche Vektorgrafik-Vorlage nach DIN 461 / DIN 1313 in [20_mess_sicherheits_und_evaluationskonzept.md](20_mess_sicherheits_und_evaluationskonzept.md) sowie `../templates/din_plot_template.py`.
