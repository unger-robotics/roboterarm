"""Gemessene Kinematik des Waveshare 17257 (Stufe 0): Ort im Feld <-> Pulsbreiten.

Herkunft der Zahlen: `doku/messungen/rc-servo-messblatt-arm.md` (Teil A und C) und
`doku/messungen/2026-12-10_notizen-anschlaege.md`; sie stehen in `config/waveshare_4dof.yaml`
(Abschnitt `kinematics`) und als Vorgabewerte in `Kinematik4DOFConfig`.

Hinein:        Ort des Greifpunkts G im Feld des Kalibrierblatts (A4, Passmarken 0 bis 3),
               x und y in mm, z über dem Blatt in mm; oder Pulsbreiten der Achsen 0, 1, 2
Verarbeitung:  `vorwaerts()`: Pulsbreiten -> Gelenkwinkel über gemessene Stützstellen
               (Drehwinkel um die Drehachse, Oberarm alpha, Unterarm beta) -> Ort:
                   R = r0 + L1 cos(alpha) + L2 cos(beta) + d    waagerecht von der Drehachse
                   z = h0 + L1 sin(alpha) + L2 sin(beta) - e    über dem Blatt
               `rueckwaerts()`: umgekehrt; aus R und z folgen alpha und beta als
               gleichschenkliges Dreieck (L1 = L2, Ellbogen oben), dann die Pulsbreiten
               durch lineares Zwischenrechnen in denselben Stützstellen
Heraus:        Ort in mm oder Pulsbreiten in µs, dazu ein Fehlercode
Beispiel:      rueckwaerts(Ort(0, 120, 15)) ergibt etwa (1543, 500, 2180) µs, die
               angelernte Greifstelle G1 (1545, 500, 2180) µs

Kanalzuordnung nach Messblatt Teil B (2026-12-11): Achse 1 (Armgelenk links) kippt den
Unterarm (beta), Achse 2 (Armgelenk rechts) dreht den Oberarm (alpha). S, C, K und E
bilden ein Parallelogramm, die Achsen sind also entkoppelt; nur bei gestrecktem Oberarm
und tiefem Unterarm sinkt alpha um bis zu 11°. Das trägt die Kopplungskorrektur ein:
    alpha = alpha_tabelle(Achse 2) + kopplung * cos(alpha_tabelle) * (beta - beta_bezug)
Die Ursache ist nicht geklärt, vermutlich Spiel im Getriebe von Achse 2 [KI-Ergänzung].

Reines Modul: keine Datei, kein Port, keine Uhr.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import math
from typing import Any, Optional

Tabelle = tuple[tuple[float, float], ...]

# ---------------------------------------------------------------------------
# Vorgabewerte = Messwerte vom 2026-12-09 bis 2026-12-11 (doku/messungen/)
# ---------------------------------------------------------------------------
# Achse 0: Pulsbreite -> Winkel um die Drehachse im Feld, 0° = +x, gegen die Uhr
# [gemessen 2026-12-10, Drehung von Marker 10 minus 3,24°]
# 575–700 und 2450–2500 µs [gemessen 2026-12-12, Kamera, experiments/drehbereich.py]: Ausgleichsgerade
# je Seite, an die Tabelle angeschlossen; 575 µs = 3 Uhr; 2500 µs [gerechnet, Gerade durch 2400–2475]
ACHSE0_TABELLE: Tabelle = (
    (575.0, -0.6), (600.0, 1.8), (650.0, 6.5), (700.0, 11.2),
    (750.0, 15.6), (800.0, 20.3), (850.0, 24.5), (900.0, 29.4), (950.0, 33.9),
    (1000.0, 39.6), (1100.0, 50.7), (1200.0, 60.0), (1300.0, 69.2), (1400.0, 77.4),
    (1500.0, 85.9), (1600.0, 93.7), (1700.0, 102.8), (1800.0, 112.3), (1900.0, 121.6),
    (2000.0, 132.1), (2050.0, 136.4), (2100.0, 141.9), (2150.0, 146.1), (2200.0, 150.7),
    (2250.0, 156.0), (2300.0, 160.6), (2350.0, 164.7), (2400.0, 168.9),
    (2450.0, 173.3), (2475.0, 175.6), (2500.0, 177.8),
)  # fmt: skip
# Achse 1: Pulsbreite -> beta, Unterarm gegen die Waagerechte, nach unten negativ,
# von oben angefahren. Seit 2026-12-13 MG996R statt MG90S [gemessen 2026-12-13, Kamera,
# experiments/achse1_messen.py, Mittel aus Achse 2 = 1500 und 1700 µs; 600 µs nur bei 1500 µs,
# bei 1700 µs sah die Kamera Marker 10 nicht]. Unter 600 µs dreht der MG996R nicht weiter.
# Vorher (MG90S): 500 µs -79,4° ... 1450 µs 0,0° [gemessen 2026-12-11, Messblatt Teil C]
ACHSE1_TABELLE: Tabelle = (
    (600.0, -71.3), (800.0, -56.4), (1000.0, -38.5), (1100.0, -30.6),
    (1200.0, -22.0), (1300.0, -14.5), (1400.0, -7.9), (1450.0, -7.1),
)  # fmt: skip
# Achse 2: Pulsbreite -> alpha, Oberarm gegen die Waagerechte nach vorn, Unterarm etwa
# waagerecht (beta um beta_bezug) [gemessen 2026-12-11, Messblatt Teil C, Fotos]
# 2250–2325 µs [gemessen 2026-12-12, Kamera, experiments/achse2_bereich.py]: Ausgleichsgerade durch
# 2200 µs, 9,4 µs/°, Rest ±0,9°; bei 2350 µs bewegte sich die Spitze nicht mehr (Anschlag oder Hänger)
ACHSE2_TABELLE: Tabelle = (
    (950.0, 134.7), (1100.0, 124.8), (1300.0, 105.3), (1500.0, 87.3), (1700.0, 70.1),
    (1900.0, 52.2), (2100.0, 34.5), (2200.0, 26.4), (2250.0, 21.1), (2300.0, 15.8), (2325.0, 13.1),
)  # fmt: skip


class KinematikFehler(Enum):
    """Was beim Umrechnen schiefgehen kann."""

    OK = "ok"
    AUSSER_REICHWEITE = "Ort liegt außerhalb der Reichweite des Arms"
    AUSSER_ENDANSCHLAG = "Ort braucht eine Pulsbreite außerhalb der Stützstellen"


@dataclass(frozen=True)
class Ort:
    """Greifpunkt G im Feld: x und y wie das Kalibrierblatt, z über dem Blatt (mm)."""

    x_mm: float
    y_mm: float
    z_mm: float


@dataclass(frozen=True)
class Pulse:
    """Pulsbreiten der Achsen 0 (Drehachse), 1 (links, Unterarm), 2 (rechts, Oberarm) in µs."""

    dreh_us: float
    links_us: float
    rechts_us: float


@dataclass(frozen=True)
class Gelenke:
    """Gelenkwinkel in Grad: Drehwinkel im Feld, Oberarm alpha, Unterarm beta."""

    dreh_grad: float
    alpha_grad: float
    beta_grad: float


def zwischen(tabelle: Tabelle, x: float) -> Optional[float]:
    """Linear zwischen zwei Stützstellen (x aufsteigend); None außerhalb der Tabelle.

    Beispiel: zwischen(((0, 0), (10, 5)), 4) ergibt 2.0
    """
    for (x0, y0), (x1, y1) in zip(tabelle, tabelle[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return None


def umgekehrt(tabelle: Tabelle, y: float) -> Optional[float]:
    """Zu einem y das x, in einer Tabelle mit streng monotonem y; None außerhalb.

    Beispiel: umgekehrt(((0, 10), (10, 0)), 4) ergibt 6.0
    """
    for (x0, y0), (x1, y1) in zip(tabelle, tabelle[1:]):
        if min(y0, y1) <= y <= max(y0, y1):
            return x0 + (x1 - x0) * (y - y0) / (y1 - y0)
    return None


def _pruefe_tabelle(name: str, tabelle: Tabelle) -> None:
    """Stützstellen müssen in µs steigen und im Winkel streng monoton sein (sonst ist
    `umgekehrt()` nicht eindeutig)."""
    if len(tabelle) < 2:
        raise ValueError(f"{name}: mindestens zwei Stützstellen nötig")
    xs = [p[0] for p in tabelle]
    ys = [p[1] for p in tabelle]
    if any(b <= a for a, b in zip(xs, xs[1:])):
        raise ValueError(f"{name}: Pulsbreiten müssen streng steigen")
    steigend = all(b > a for a, b in zip(ys, ys[1:]))
    fallend = all(b < a for a, b in zip(ys, ys[1:]))
    if not (steigend or fallend):
        raise ValueError(f"{name}: Winkel müssen streng monoton sein")


def _als_tabelle(roh: Any) -> Tabelle:
    return tuple((float(p[0]), float(p[1])) for p in roh)


@dataclass(frozen=True)
class Kinematik4DOFConfig:
    """Armmaße und Stützstellen (Abschnitt `kinematics` in config/waveshare_4dof.yaml)."""

    # Armmaße [gemessen 2026-12-11, Messblatt Teil A, Messschieber und Geodreieck]
    # Tisch bis Schulterachse S, wirksam: gemessen 80,0 [Teil A]; der Greifer stand bei Soll 15 mm aber
    # 20 mm hoch [gemessen 2026-12-13, von Hand an G1], deshalb 5 mm höher gerechnet
    h0_mm: float = 85.0
    l1_mm: float = 80.0  # Oberarm S bis Ellbogen E
    l2_mm: float = 80.0  # Unterarm E bis Handgelenk H
    d_mm: float = 48.0  # H bis Greifpunkt G waagerecht
    e_mm: float = 10.0  # G liegt so viel tiefer als H
    # [gemessen 2026-12-13, Kreisscheibe z = 15 mm mit neuer Drehachse] Spitze im Mittel 5,2 mm zu weit
    # innen -> 6,2; dann 2 und noch 1,5 mm weniger, weil der Kegel beim Umsetzen zu weit vorn an der
    # Greiferspitze saß [gemessen 2026-12-13, von Hand]; vorher 11,4 [gerechnet, Messblatt Teil C]
    r0_mm: float = 2.7
    # Drehachse im Feld [gemessen 2026-12-13, Kreis durch die Orte von Marker 10,
    # experiments/drehachse_messen.py]; vorher (-3,1 | -30,6) [gemessen 2026-12-09]
    drehachse_mm: tuple[float, float] = (-2.6, -25.5)
    achse0_tabelle: Tabelle = ACHSE0_TABELLE
    # [gemessen 2026-12-13] Winkel um die neue Achse minus Tabelle im Mittel -2,2° -> -2,6; an G1 von Hand
    # nachgestellt (Achse 0 immer von unten): -2,6 -> Backen 3 mm links, -1,6 -> 2 mm rechts; vorher -0,4
    achse0_versatz_grad: float = -2.3
    achse1_tabelle: Tabelle = ACHSE1_TABELLE
    achse2_tabelle: Tabelle = ACHSE2_TABELLE
    beta_bezug_grad: float = -1.8  # [gemessen 2026-12-11] Mittel von beta in Teil C, Tabelle 2
    kopplung: float = 0.158  # [gerechnet, G1] (17,2 - 28,0) / (cos 28,0° * (-79,4 + 1,8))
    schritte_kopplung: int = 20  # [gewählt] Festpunktschleife, ab etwa 5 Schritten < 0,001°
    herkunft: str = field(default="doku/messungen/rc-servo-messblatt-arm.md, 2026-12-11", compare=False)

    def __post_init__(self) -> None:
        _pruefe_tabelle("achse0_tabelle", self.achse0_tabelle)
        _pruefe_tabelle("achse1_tabelle", self.achse1_tabelle)
        _pruefe_tabelle("achse2_tabelle", self.achse2_tabelle)
        if abs(self.l1_mm - self.l2_mm) > 1e-9:
            raise ValueError("Die Rückwärtsrechnung setzt L1 = L2 voraus (gleichschenkliges Dreieck).")

    @classmethod
    def from_dict(cls, sec: dict[str, Any]) -> "Kinematik4DOFConfig":
        """Liest den YAML-Abschnitt `kinematics`; fehlende Schlüssel behalten die Messwerte."""
        kwargs: dict[str, Any] = {}
        for name in ("h0_mm", "l1_mm", "l2_mm", "d_mm", "e_mm", "r0_mm",
                     "achse0_versatz_grad", "beta_bezug_grad", "kopplung"):
            if name in sec:
                kwargs[name] = float(sec[name])
        if "schritte_kopplung" in sec:
            kwargs["schritte_kopplung"] = int(sec["schritte_kopplung"])
        if "drehachse_mm" in sec:
            x, y = sec["drehachse_mm"]
            kwargs["drehachse_mm"] = (float(x), float(y))
        for name in ("achse0_tabelle", "achse1_tabelle", "achse2_tabelle"):
            if name in sec:
                kwargs[name] = _als_tabelle(sec[name])
        if "herkunft" in sec:
            kwargs["herkunft"] = str(sec["herkunft"])
        return cls(**kwargs)

    def puls_bereich(self, achse: int) -> tuple[float, float]:
        """Bereich der Stützstellen einer Achse 0..2 in µs (außerhalb rechnet nichts)."""
        tabelle = (self.achse0_tabelle, self.achse1_tabelle, self.achse2_tabelle)[achse]
        return tabelle[0][0], tabelle[-1][0]


class Kinematik4DOF:
    """Vorwärts- und Rückwärtsrechnung mit den gemessenen Stützstellen."""

    def __init__(self, cfg: Optional[Kinematik4DOFConfig] = None):
        self.cfg = cfg or Kinematik4DOFConfig()

    # -- Gelenke <-> Pulse ---------------------------------------------------
    def _alpha(self, alpha_tabelle_grad: float, beta_grad: float) -> float:
        """Oberarmwinkel mit Kopplungskorrektur (siehe Modulkopf)."""
        k = self.cfg
        korrektur = k.kopplung * math.cos(math.radians(alpha_tabelle_grad)) * (beta_grad - k.beta_bezug_grad)
        return alpha_tabelle_grad + korrektur

    def gelenke(self, pulse: Pulse) -> Optional[Gelenke]:
        """Gelenkwinkel zu den Pulsbreiten; None, wenn eine Pulsbreite außerhalb liegt.

        Beispiel: Pulse(1545, 500, 2180) ergibt etwa (89,0°, 17,2°, -79,4°)
        """
        k = self.cfg
        dreh = zwischen(k.achse0_tabelle, pulse.dreh_us)
        beta = zwischen(k.achse1_tabelle, pulse.links_us)
        alpha_tabelle = zwischen(k.achse2_tabelle, pulse.rechts_us)
        if dreh is None or beta is None or alpha_tabelle is None:
            return None
        return Gelenke(dreh + k.achse0_versatz_grad, self._alpha(alpha_tabelle, beta), beta)

    def alpha_tabelle(self, alpha_grad: float, beta_grad: float) -> float:
        """Oberarmwinkel ohne Kopplung (Wert der Tabelle von Achse 2), per Festpunktschleife."""
        alpha_t = alpha_grad
        for _ in range(self.cfg.schritte_kopplung):
            alpha_t = alpha_grad - (self._alpha(alpha_t, beta_grad) - alpha_t)
        return alpha_t

    def pulse(self, gelenke: Gelenke) -> tuple[KinematikFehler, Optional[Pulse]]:
        """Pulsbreiten zu Gelenkwinkeln; alpha wird per Festpunkt von der Kopplung befreit."""
        k = self.cfg
        alpha_tabelle = self.alpha_tabelle(gelenke.alpha_grad, gelenke.beta_grad)
        links_us = umgekehrt(k.achse1_tabelle, gelenke.beta_grad)
        rechts_us = umgekehrt(k.achse2_tabelle, alpha_tabelle)
        dreh_us = umgekehrt(k.achse0_tabelle, gelenke.dreh_grad - k.achse0_versatz_grad)
        if links_us is None or rechts_us is None or dreh_us is None:
            return KinematikFehler.AUSSER_ENDANSCHLAG, None
        return KinematikFehler.OK, Pulse(dreh_us, links_us, rechts_us)

    # -- Ort <-> Gelenke -------------------------------------------------------
    def ort_aus_gelenken(self, g: Gelenke) -> Ort:
        """Ort des Greifpunkts aus den Gelenkwinkeln (Gleichungen im Modulkopf)."""
        k = self.cfg
        a = math.radians(g.alpha_grad)
        b = math.radians(g.beta_grad)
        r_mm = k.r0_mm + k.l1_mm * math.cos(a) + k.l2_mm * math.cos(b) + k.d_mm
        z_mm = k.h0_mm + k.l1_mm * math.sin(a) + k.l2_mm * math.sin(b) - k.e_mm
        d = math.radians(g.dreh_grad)
        return Ort(k.drehachse_mm[0] + r_mm * math.cos(d), k.drehachse_mm[1] + r_mm * math.sin(d), z_mm)

    def gelenke_aus_ort(self, ort: Ort) -> Optional[Gelenke]:
        """Gelenkwinkel für einen Ort (Ellbogen oben); None außerhalb der Reichweite.

        Schritte: Drehwinkel und Abstand R von der Drehachse; Handgelenk relativ zu S:
        u = R - r0 - d, w = z + e - h0; Dreieck S-E-H mit c = hypot(u, w) <= L1 + L2;
        mu = atan2(w, u), h = acos(c / (2 L1)), alpha = mu + h, beta = mu - h.
        """
        k = self.cfg
        dx = ort.x_mm - k.drehachse_mm[0]
        dy = ort.y_mm - k.drehachse_mm[1]
        dreh_grad = math.degrees(math.atan2(dy, dx))
        u_mm = math.hypot(dx, dy) - k.r0_mm - k.d_mm
        w_mm = ort.z_mm + k.e_mm - k.h0_mm
        c_mm = math.hypot(u_mm, w_mm)
        if c_mm > k.l1_mm + k.l2_mm or c_mm == 0.0:
            return None
        mu_grad = math.degrees(math.atan2(w_mm, u_mm))
        h_grad = math.degrees(math.acos(c_mm / (2.0 * k.l1_mm)))
        return Gelenke(dreh_grad, mu_grad + h_grad, mu_grad - h_grad)

    # -- Ort <-> Pulse ---------------------------------------------------------
    def vorwaerts(self, pulse: Pulse) -> Optional[Ort]:
        """Ort des Greifpunkts zu den Pulsbreiten; None außerhalb der Tabellen.

        Beispiel: Pulse(1545, 500, 2180) ergibt etwa Ort(0,3, 120,0, 15,0)
        """
        g = self.gelenke(pulse)
        return None if g is None else self.ort_aus_gelenken(g)

    def rueckwaerts(self, ort: Ort) -> tuple[KinematikFehler, Optional[Pulse]]:
        """Pulsbreiten, mit denen der Greifpunkt an einen Ort kommt.

        Beispiel: Ort(0, 120, 15) ergibt etwa (OK, Pulse(1543, 500, 2180));
                  Ort(0, 60, 15) ergibt AUSSER_ENDANSCHLAG (Unterarm müsste tiefer als 500 µs)
        """
        g = self.gelenke_aus_ort(ort)
        if g is None:
            return KinematikFehler.AUSSER_REICHWEITE, None
        return self.pulse(g)
