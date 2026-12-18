"""Workspace-Heatmap, Wiederholgenauigkeit & Backlash-Scan (Messreihe M3).

Läuft unverändert gegen `drivers.base.RobotArmBase` für:
  - Stufe 0: Waveshare 4-DOF-Arm (`Waveshare4DOFArm`)
  - Stufe 1: SO(101) Follower-Arm (`SO101FollowerArm`)
  - SIL-Test: integrierter `MockRobotArm` (ohne Hardware ausführbar)

Erfüllt:
  - ANF-SW-01 / AK-01 / AK-02 (keine direkten Serial-/Bus-Aufrufe im Messskript)
  - Exaktes Rohdaten-Schema aus `templates/messprotokoll_vorlage.csv` (24 Spalten, Open Data)
  - Direkte Nutzung von `templates/din_plot_template.py` (DIN 461/1313, Tufte, PDF & SVG)
  - Peephole-Telemetrie-Abfrage (`temperatures_c` nur alle N Punkte) und Fail-Safe-Abbruch
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
import math
from pathlib import Path
import time
from typing import Callable, Iterable, Optional, Protocol, Sequence

import matplotlib.pyplot as plt
import numpy as np

from drivers.base import ArmState, RobotArmBase
from templates.din_plot_template import (
    OKABE_ITO,
    apply_din_tufte_style,
    german_decimal_formatter,
    plot_workspace_comparison,
    save_vector,
)

# Exaktes 24-Spalten-Schema aus templates/messprotokoll_vorlage.csv
MESSPROTOKOLL_HEADER: tuple[str, ...] = (
    "run_id",
    "datum",
    "stufe",
    "arm_name",
    "messreihe",
    "licht_szenario",
    "soll_x_mm",
    "soll_y_mm",
    "soll_z_mm",
    "ist_x_mm",
    "ist_y_mm",
    "ist_z_mm",
    "fehler_mm",
    "streuung_sd_mm",
    "kraft_n",
    "auslenkung_dz_mm",
    "zykluszeit_ms",
    "motorlast_pct",
    "temp_c",
    "erfolg_bool",
    "fehlerkategorie",
    "ausloeser",
    "ursache",
    "bemerkung",
)


@dataclass(frozen=True)
class ScanConfig:
    """Kalibrier- und Messparameter (typisch aus config/waveshare_4dof.yaml bzw. so101_follower.yaml)."""

    # Einmalig physisch mit Messschieber/Lineal vermessen (alle Längen in mm). Die Vorgaben sind nur
    # Platzhalter; wirksam sind die Werte aus workspace_scan der YAML je Stufe (Stufe 0: h_cam 498,8,
    # h_marker 53, d_tip 33, z_greif 16; Stufe 1: 450, 62, 38).
    h_cam_mm: float = 450.0
    x_cam_mm: float = 0.0
    y_cam_mm: float = 105.0
    h_marker_mm: float = 55.0
    d_tip_mm: float = 40.0

    # Höhen & Bewegungsprofil
    z_greif_mm: float = 15.0
    z_safe_mm: float = 55.0
    move_speed: float = 0.5
    safe_jump_threshold_mm: float = 45.0
    settle_time_s: float = 0.5

    # Kamera-Mittelung & Telemetrie
    n_frames: int = 8
    frame_interval_s: float = 0.03
    temp_peephole_every_n: int = 5  # Langsame Temperaturabfrage (Peephole-Prinzip)

    # Scan-Metadaten (Präregistrierung)
    stufe: str = "Stufe_0"
    messreihe: str = "M3_Workspace"
    licht_szenario: str = "L1_Deckenlicht"

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> "ScanConfig":
        """Lädt optionale Parameter aus einer YAML-Konfigurationsdatei (falls PyYAML installiert)."""
        import yaml  # type: ignore[import-untyped]

        raw = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8")) or {}
        sec = raw.get("workspace_scan", raw)
        valid_fields = {f: sec[f] for f in cls.__dataclass_fields__ if f in sec}
        return cls(**valid_fields)


class MarkerReader(Protocol):
    """Schnittstelle für `vision/calibration.py` zur Lieferung der 4 ArUco-Ecken in Blatt-mm."""

    def __call__(self) -> Optional[np.ndarray]:
        """Liefert Shape (4, 2) in mm: [top-left, top-right, bottom-right, bottom-left] oder None."""
        ...


# ---------------------------------------------------------------------------
# 1. Parallaxe- & TCP-Korrektur (analog Datei 16)
# ---------------------------------------------------------------------------
def measure_tcp_mm(
    read_marker_corners_mm: MarkerReader,
    cfg: ScanConfig,
) -> Optional[tuple[float, float, float]]:
    """Mittelt `cfg.n_frames` Einzelmessungen und liefert `(x_tcp, y_tcp, frame_std_mm)`."""
    samples: list[np.ndarray] = []
    scale = 1.0 - (cfg.h_marker_mm / cfg.h_cam_mm)

    for _ in range(cfg.n_frames):
        corners = read_marker_corners_mm()
        if corners is None:
            time.sleep(cfg.frame_interval_s)
            continue

        arr_c = np.asarray(corners, dtype=float)
        if arr_c.shape != (4, 2):
            continue

        center_proj = arr_c.mean(axis=0)
        cx = cfg.x_cam_mm + (center_proj[0] - cfg.x_cam_mm) * scale
        cy = cfg.y_cam_mm + (center_proj[1] - cfg.y_cam_mm) * scale

        back_mid = 0.5 * (arr_c[2] + arr_c[3])
        front_mid = 0.5 * (arr_c[0] + arr_c[1])
        fwd = front_mid - back_mid
        norm = float(np.linalg.norm(fwd))
        if norm < 1e-6:
            continue

        fwd_unit = fwd / norm
        tcp = np.array([cx, cy], dtype=float) + cfg.d_tip_mm * fwd_unit
        samples.append(tcp)
        time.sleep(cfg.frame_interval_s)

    if len(samples) < 3:
        return None

    arr = np.vstack(samples)
    mean_xy = arr.mean(axis=0)
    radial_dists = np.linalg.norm(arr - mean_xy, axis=1)
    std_mm = float(radial_dists.std(ddof=1)) if len(samples) > 1 else 0.0
    return float(mean_xy[0]), float(mean_xy[1]), std_mm


# ---------------------------------------------------------------------------
# 2. Hilfsfunktionen für CSV-Export & Telemetrie
# ---------------------------------------------------------------------------
def _fmt_opt(val: Optional[float], decimals: int = 3) -> str:
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return ""
    return f"{val:.{decimals}f}"


def _extract_telemetry(
    state: Optional[ArmState],
    include_temp: bool,
) -> tuple[Optional[float], Optional[float]]:
    """Extrahiert maximale Motorlast (%) und optional maximale Temperatur (°C) aus ArmState."""
    if state is None:
        return None, None
    max_load = max((abs(v) for v in state.joint_loads), default=None) if state.joint_loads else None
    max_temp = None
    if include_temp and state.temperatures_c:
        max_temp = max(state.temperatures_c)
    return max_load, max_temp


def _move_with_safe_transit(
    arm: RobotArmBase,
    target_xy: tuple[float, float],
    last_xy: Optional[tuple[float, float]],
    cfg: ScanConfig,
) -> tuple[bool, float]:
    """Fährt `target_xy` an; bei großen Sprüngen über `z_safe_mm`. Liefert `(ok, dauer_ms)`."""
    x, y = target_xy
    t0 = time.perf_counter()

    if last_xy is not None:
        dist = math.hypot(x - last_xy[0], y - last_xy[1])
        if dist > cfg.safe_jump_threshold_mm:
            if not arm.move_to(last_xy[0], last_xy[1], cfg.z_safe_mm, speed=cfg.move_speed):
                return False, (time.perf_counter() - t0) * 1000.0
            if not arm.move_to(x, y, cfg.z_safe_mm, speed=cfg.move_speed):
                return False, (time.perf_counter() - t0) * 1000.0

    ok = arm.move_to(x, y, cfg.z_greif_mm, speed=cfg.move_speed)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return ok, elapsed_ms


def _make_row(
    *,
    run_id: str,
    datum: str,
    cfg: ScanConfig,
    arm_name: str,
    soll_x: float,
    soll_y: float,
    soll_z: float,
    ist_x: Optional[float] = None,
    ist_y: Optional[float] = None,
    ist_z: Optional[float] = None,
    fehler_mm: Optional[float] = None,
    streuung_sd_mm: Optional[float] = None,
    zykluszeit_ms: Optional[float] = None,
    motorlast_pct: Optional[float] = None,
    temp_c: Optional[float] = None,
    erfolg: bool = False,
    fehlerkategorie: str = "",
    ausloeser: str = "",
    ursache: str = "",
    bemerkung: str = "",
) -> dict[str, str]:
    """Baut eine Zeile strikt nach `MESSPROTOKOLL_HEADER` (24 Spalten)."""
    return {
        "run_id": run_id,
        "datum": datum,
        "stufe": cfg.stufe,
        "arm_name": arm_name,
        "messreihe": cfg.messreihe,
        "licht_szenario": cfg.licht_szenario,
        "soll_x_mm": _fmt_opt(soll_x, 2),
        "soll_y_mm": _fmt_opt(soll_y, 2),
        "soll_z_mm": _fmt_opt(soll_z, 2),
        "ist_x_mm": _fmt_opt(ist_x, 3),
        "ist_y_mm": _fmt_opt(ist_y, 3),
        "ist_z_mm": _fmt_opt(ist_z, 3),
        "fehler_mm": _fmt_opt(fehler_mm, 3),
        "streuung_sd_mm": _fmt_opt(streuung_sd_mm, 3),
        "kraft_n": "",
        "auslenkung_dz_mm": "",
        "zykluszeit_ms": _fmt_opt(zykluszeit_ms, 2),
        "motorlast_pct": _fmt_opt(motorlast_pct, 2),
        "temp_c": _fmt_opt(temp_c, 2),
        "erfolg_bool": "True" if erfolg else "False",
        "fehlerkategorie": fehlerkategorie,
        "ausloeser": ausloeser,
        "ursache": ursache,
        "bemerkung": bemerkung,
    }


def save_messprotokoll_csv(rows: Sequence[dict[str, str]], csv_path: str | Path) -> Path:
    """Speichert Rohdaten exakt im Schema von `templates/messprotokoll_vorlage.csv` (UTF-8)."""
    out = Path(csv_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=MESSPROTOKOLL_HEADER)
        writer.writeheader()
        writer.writerows(rows)
    return out


# ---------------------------------------------------------------------------
# 3. Haupt-Messroutinen gegen RobotArmBase (Raster, Wiederholgenauigkeit, Backlash)
# ---------------------------------------------------------------------------
def run_workspace_scan(
    arm: RobotArmBase,
    read_marker_corners_mm: MarkerReader,
    xs_mm: Sequence[float],
    ys_mm: Sequence[float],
    cfg: ScanConfig,
    csv_path: str | Path = "data/workspace_scan.csv",
    n_repeats_per_point: int = 1,
    include_backlash_row: bool = True,
) -> list[dict[str, str]]:
    """Führt den kompletten M3-Scan über `RobotArmBase` aus (inkl. Fail-Safe-Shutdown).

    - `n_repeats_per_point = 1`: Schneller Flächen-Scan (streuung_sd_mm = Kamera-Frame-Streuung).
    - `n_repeats_per_point > 1`: Echte Wiederholgenauigkeit (fährt zwischen Wiederholungen
      über `z_safe_mm` weg und neu an; speichert `streuung_sd_mm` als echte Positions-SD $s_r$).
    - `include_backlash_row = True`: Fährt die mittlere y-Reihe zusätzlich vor- und rückwärts
      zur Quantifizierung des Umkehrspiels (Backlash).
    """
    rows: list[dict[str, str]] = []
    run_prefix = datetime.now().strftime("%Y%m%d_%H%M%S")
    datum_iso = datetime.now().strftime("%Y-%m-%d")
    step_counter = 0
    last_xy: Optional[tuple[float, float]] = None

    arm.connect()
    try:
        arm.home()
        arm.set_gripper(0.0)  # Greifer geschlossen für reproduzierbare Marker-Geometrie

        # 1) Serpentinen-Rasterscan über alle (x, y)-Punkte
        for row_idx, y in enumerate(ys_mm):
            x_seq = xs_mm if row_idx % 2 == 0 else list(reversed(xs_mm))
            for x in x_seq:
                step_counter += 1
                run_id = f"{run_prefix}_P{step_counter:03d}"

                if not arm.is_reachable(x, y, cfg.z_greif_mm):
                    rows.append(
                        _make_row(
                            run_id=run_id,
                            datum=datum_iso,
                            cfg=cfg,
                            arm_name=arm.name,
                            soll_x=x,
                            soll_y=y,
                            soll_z=cfg.z_greif_mm,
                            erfolg=False,
                            fehlerkategorie="IK_UNREACHABLE",
                            ausloeser="is_reachable=False",
                            ursache="Sollpunkt außerhalb des kinematischen Arbeitsraums",
                            bemerkung="Rasterpunkt übersprungen",
                        )
                    )
                    continue

                measured_pts: list[tuple[float, float, float]] = []
                move_times_ms: list[float] = []
                move_failed = False

                for rep in range(n_repeats_per_point):
                    if rep > 0:
                        # Zwischen Wiederholungen anheben & kurz versetzen für echte Reliabilität
                        arm.move_to(x, y, cfg.z_safe_mm, speed=cfg.move_speed)
                    ok, dur_ms = _move_with_safe_transit(arm, (x, y), last_xy if rep == 0 else None, cfg)
                    move_times_ms.append(dur_ms)
                    if not ok:
                        move_failed = True
                        break
                    last_xy = (x, y)
                    time.sleep(cfg.settle_time_s)
                    m = measure_tcp_mm(read_marker_corners_mm, cfg)
                    if m is not None:
                        measured_pts.append(m)

                include_temp = (step_counter % cfg.temp_peephole_every_n) == 0
                state = arm.get_state() if arm.has_feedback else None
                max_load, max_temp = _extract_telemetry(state, include_temp=include_temp)
                avg_cycle_ms = float(np.mean(move_times_ms)) if move_times_ms else None

                if move_failed:
                    rows.append(
                        _make_row(
                            run_id=run_id,
                            datum=datum_iso,
                            cfg=cfg,
                            arm_name=arm.name,
                            soll_x=x,
                            soll_y=y,
                            soll_z=cfg.z_greif_mm,
                            zykluszeit_ms=avg_cycle_ms,
                            motorlast_pct=max_load,
                            temp_c=max_temp,
                            erfolg=False,
                            fehlerkategorie="MOVE_FAILED",
                            ausloeser="move_to=False",
                            ursache="Soft-Limit oder Treiberabbruch",
                        )
                    )
                    continue

                if not measured_pts:
                    rows.append(
                        _make_row(
                            run_id=run_id,
                            datum=datum_iso,
                            cfg=cfg,
                            arm_name=arm.name,
                            soll_x=x,
                            soll_y=y,
                            soll_z=cfg.z_greif_mm,
                            zykluszeit_ms=avg_cycle_ms,
                            motorlast_pct=max_load,
                            temp_c=max_temp,
                            erfolg=False,
                            fehlerkategorie="VISION_NOT_DETECTED",
                            ausloeser="ArUco-Marker nicht erkannt",
                            ursache="Okklusion, Reflexion oder außerhalb Bildfeld (SOTIF)",
                        )
                    )
                    continue

                xy_arr = np.array([[p[0], p[1]] for p in measured_pts], dtype=float)
                mean_xy = xy_arr.mean(axis=0)
                err_mm = float(math.hypot(mean_xy[0] - x, mean_xy[1] - y))

                if len(measured_pts) > 1:
                    radial_dev = np.linalg.norm(xy_arr - mean_xy, axis=1)
                    sd_mm = float(radial_dev.std(ddof=1))
                    note = f"Wiederholgenauigkeit n={len(measured_pts)}"
                else:
                    sd_mm = measured_pts[0][2]
                    note = f"Einzelanfahrt (Frame-SD über N={cfg.n_frames})"

                rows.append(
                    _make_row(
                        run_id=run_id,
                        datum=datum_iso,
                        cfg=cfg,
                        arm_name=arm.name,
                        soll_x=x,
                        soll_y=y,
                        soll_z=cfg.z_greif_mm,
                        ist_x=float(mean_xy[0]),
                        ist_y=float(mean_xy[1]),
                        ist_z=cfg.z_greif_mm,
                        fehler_mm=err_mm,
                        streuung_sd_mm=sd_mm,
                        zykluszeit_ms=avg_cycle_ms,
                        motorlast_pct=max_load,
                        temp_c=max_temp,
                        erfolg=True,
                        bemerkung=note,
                    )
                )

        # 2) Optionaler Backlash-Scan (mittlere y-Reihe vorwärts + rückwärts)
        if include_backlash_row and len(ys_mm) > 0:
            y_mid = ys_mm[len(ys_mm) // 2]
            for direction_label, x_seq in (("Backlash_L2R", list(xs_mm)), ("Backlash_R2L", list(reversed(xs_mm)))):
                for x in x_seq:
                    if not arm.is_reachable(x, y_mid, cfg.z_greif_mm):
                        continue
                    step_counter += 1
                    run_id = f"{run_prefix}_B{step_counter:03d}"
                    ok, dur_ms = _move_with_safe_transit(arm, (x, y_mid), last_xy, cfg)
                    if not ok:
                        continue
                    last_xy = (x, y_mid)
                    time.sleep(cfg.settle_time_s)
                    m = measure_tcp_mm(read_marker_corners_mm, cfg)
                    if m is None:
                        continue
                    ix, iy, fsd = m
                    err_mm = float(math.hypot(ix - x, iy - y_mid))
                    state = arm.get_state() if arm.has_feedback else None
                    max_load, max_temp = _extract_telemetry(state, include_temp=False)
                    rows.append(
                        _make_row(
                            run_id=run_id,
                            datum=datum_iso,
                            cfg=cfg,
                            arm_name=arm.name,
                            soll_x=x,
                            soll_y=y_mid,
                            soll_z=cfg.z_greif_mm,
                            ist_x=ix,
                            ist_y=iy,
                            ist_z=cfg.z_greif_mm,
                            fehler_mm=err_mm,
                            streuung_sd_mm=fsd,
                            zykluszeit_ms=dur_ms,
                            motorlast_pct=max_load,
                            temp_c=max_temp,
                            erfolg=True,
                            bemerkung=direction_label,
                        )
                    )

        arm.home()
    except KeyboardInterrupt:
        arm.emergency_stop()
        raise
    except Exception:
        arm.emergency_stop()
        raise
    finally:
        arm.disconnect()

    save_messprotokoll_csv(rows, csv_path)
    return rows


# ---------------------------------------------------------------------------
# 4. CSV laden & DIN-461/1313-konforme Vektor-Plots über templates/din_plot_template.py
# ---------------------------------------------------------------------------
def load_scan_csv(
    csv_path: str | Path,
    exclude_backlash: bool = True,
) -> dict[str, np.ndarray]:
    """Liest ein Messprotokoll-CSV ein und extrahiert gültige und unerreichbare Punkte."""
    xs, ys, dxs, dys, errs, sds = [], [], [], [], [], []
    ux, uy = [], []

    with Path(csv_path).open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if exclude_backlash and row.get("bemerkung", "").startswith("Backlash_"):
                continue
            sx = float(row["soll_x_mm"])
            sy = float(row["soll_y_mm"])
            if row.get("fehlerkategorie") == "IK_UNREACHABLE":
                ux.append(sx)
                uy.append(sy)
                continue
            if row.get("erfolg_bool") != "True" or not row.get("fehler_mm"):
                continue
            ix = float(row["ist_x_mm"])
            iy = float(row["ist_y_mm"])
            xs.append(sx)
            ys.append(sy)
            dxs.append(ix - sx)
            dys.append(iy - sy)
            errs.append(float(row["fehler_mm"]))
            sds.append(float(row["streuung_sd_mm"]) if row.get("streuung_sd_mm") else np.nan)

    return {
        "x_mm": np.array(xs, dtype=float),
        "y_mm": np.array(ys, dtype=float),
        "dx_mm": np.array(dxs, dtype=float),
        "dy_mm": np.array(dys, dtype=float),
        "err_mm": np.array(errs, dtype=float),
        "sd_mm": np.array(sds, dtype=float),
        "unreach_x_mm": np.array(ux, dtype=float),
        "unreach_y_mm": np.array(uy, dtype=float),
    }


def plot_single_arm_din(
    csv_path: str | Path,
    title: str,
    vmax_mm: float = 10.0,
    out_stem: str | Path = "plots/workspace_heatmap_einzelarm",
) -> tuple[Path, Path]:
    """Erstellt eine DIN-461/1313-konforme Einzelarm-Fehlerkarte (PDF & SVG) via din_plot_template."""
    data = load_scan_csv(csv_path, exclude_backlash=True)
    apply_din_tufte_style()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), sharex=True, sharey=True)

    if len(data["unreach_x_mm"]) > 0:
        ax1.scatter(
            data["unreach_x_mm"],
            data["unreach_y_mm"],
            c=OKABE_ITO["grey"],
            marker="x",
            s=36,
            alpha=0.7,
            label="IK nicht erreichbar",
        )

    sc1 = ax1.scatter(
        data["x_mm"],
        data["y_mm"],
        c=data["err_mm"],
        cmap="cividis_r",
        vmin=0.0,
        vmax=vmax_mm,
        s=90,
        edgecolors=OKABE_ITO["black"],
        linewidths=0.45,
        alpha=0.92,
    )
    ax1.set_title(f"{title} – Positionsfehler")
    ax1.set_xlabel("x in mm")
    ax1.set_ylabel("y in mm")
    ax1.set_aspect("equal", adjustable="box")
    ax1.xaxis.set_major_formatter(german_decimal_formatter(0))
    ax1.yaxis.set_major_formatter(german_decimal_formatter(0))
    if len(data["unreach_x_mm"]) > 0:
        ax1.legend(frameon=False, loc="upper right")

    ax2.scatter(
        data["x_mm"],
        data["y_mm"],
        c=data["err_mm"],
        cmap="cividis_r",
        vmin=0.0,
        vmax=vmax_mm,
        s=75,
        edgecolors=OKABE_ITO["black"],
        linewidths=0.4,
        alpha=0.85,
    )
    ax2.quiver(
        data["x_mm"],
        data["y_mm"],
        data["dx_mm"],
        data["dy_mm"],
        angles="xy",
        scale_units="xy",
        scale=0.5,
        color=OKABE_ITO["vermillion"],
        width=0.0045,
        label="Fehlervektor (2× vergrößert)",
    )
    ax2.set_title(f"{title} – Systematischer Drift")
    ax2.set_xlabel("x in mm")
    ax2.set_aspect("equal", adjustable="box")
    ax2.xaxis.set_major_formatter(german_decimal_formatter(0))
    ax2.yaxis.set_major_formatter(german_decimal_formatter(0))
    ax2.legend(frameon=False, loc="upper right")

    cbar = fig.colorbar(sc1, ax=[ax1, ax2], shrink=0.88, pad=0.03)
    cbar.set_label("Euklidischer Positionsfehler in mm")
    cbar.ax.yaxis.set_major_formatter(german_decimal_formatter(1))

    paths = save_vector(fig, out_stem)
    plt.close(fig)
    return paths


def plot_stage0_vs_stage1_din(
    csv_4dof: str | Path,
    csv_so101: str | Path,
    vmax_mm: float = 10.0,
    out_stem: str | Path = "plots/workspace_vergleich_4dof_vs_so101",
) -> tuple[Path, Path]:
    """Vergleicht Stufe 0 und Stufe 1 über `templates.din_plot_template.plot_workspace_comparison` (AK-02).

    Schnittmenge der auf beiden Armen erfolgreich gemessenen (x, y)-Rasterpunkte garantiert
    exakte 1:1-Vergleichbarkeit auf derselben Farbskala.
    """
    d0 = load_scan_csv(csv_4dof, exclude_backlash=True)
    d1 = load_scan_csv(csv_so101, exclude_backlash=True)

    map0 = {(round(x, 2), round(y, 2)): i for i, (x, y) in enumerate(zip(d0["x_mm"], d0["y_mm"]))}
    map1 = {(round(x, 2), round(y, 2)): i for i, (x, y) in enumerate(zip(d1["x_mm"], d1["y_mm"]))}
    common_keys = sorted(set(map0.keys()) & set(map1.keys()))
    if not common_keys:
        raise ValueError("Keine gemeinsamen gültigen (x, y)-Messpunkte in beiden CSV-Dateien gefunden.")

    idx0 = [map0[k] for k in common_keys]
    idx1 = [map1[k] for k in common_keys]

    return plot_workspace_comparison(
        x_mm=d0["x_mm"][idx0],
        y_mm=d0["y_mm"][idx0],
        err_4dof_mm=d0["err_mm"][idx0],
        err_so101_mm=d1["err_mm"][idx1],
        dx_4dof_mm=d0["dx_mm"][idx0],
        dy_4dof_mm=d0["dy_mm"][idx0],
        dx_so101_mm=d1["dx_mm"][idx1],
        dy_so101_mm=d1["dy_mm"][idx1],
        vmax_mm=vmax_mm,
        out_stem=out_stem,
    )


# ---------------------------------------------------------------------------
# 5. SIL-Mock-Treiber & Mock-Vision (Software-in-the-Loop-Test ohne Hardware)
# ---------------------------------------------------------------------------
class MockRobotArm(RobotArmBase):
    """SIL-Dummy gegen `RobotArmBase` zum risikofreien Testen von Stufe 0 & Stufe 1."""

    def __init__(self, arm_name: str, has_feedback: bool, r_min_mm: float = 75.0, r_max_mm: float = 215.0):
        self._name = arm_name
        self._has_feedback = has_feedback
        self._r_min = r_min_mm
        self._r_max = r_max_mm
        self._tcp = (0.0, 120.0, 55.0)
        self._gripper = 1.0
        self._connected = False

    @property
    def name(self) -> str:
        return self._name

    @property
    def has_feedback(self) -> bool:
        return self._has_feedback

    def connect(self) -> None:
        self._connected = True

    def disconnect(self) -> None:
        self._connected = False

    def is_reachable(self, x: float, y: float, z: float) -> bool:
        r = math.hypot(x, y)
        return self._r_min <= r <= self._r_max and 0.0 <= z <= 180.0

    def move_to(self, x: float, y: float, z: float, speed: float = 0.5) -> bool:
        if not self._connected or not self.is_reachable(x, y, z):
            return False
        self._tcp = (x, y, z)
        return True

    def move_joints(self, angles_deg: Sequence[float], speed: float = 0.5) -> bool:
        return self._connected and len(angles_deg) > 0

    def set_gripper(self, open_ratio: float) -> None:
        self._gripper = max(0.0, min(1.0, open_ratio))

    def home(self) -> None:
        self._tcp = (0.0, 120.0, 55.0)

    def emergency_stop(self) -> None:
        pass

    def get_state(self) -> Optional[ArmState]:
        if not self._has_feedback:
            return None
        r = math.hypot(self._tcp[0], self._tcp[1])
        return ArmState(
            joint_angles_deg=(0.0, 35.0, -45.0, 10.0, 0.0, 15.0),
            tcp_xyz_mm=self._tcp,
            gripper_open_ratio=self._gripper,
            joint_loads=(12.0, round(15.0 + 0.15 * r, 2), 18.0, 8.0, 5.0, 10.0),
            temperatures_c=(29.0, 31.5, 30.0, 28.5, 28.0, 29.0),
        )


def make_mock_marker_reader(
    arm: MockRobotArm,
    cfg: ScanConfig,
    drift_xy_mm: tuple[float, float],
    noise_mm: float,
    seed: int = 42,
) -> MarkerReader:
    """Erzeugt synthetische ArUco-Ecken inkl. realistischer Parallaxe für den SIL-Test."""
    rng = np.random.default_rng(seed)
    scale = 1.0 - (cfg.h_marker_mm / cfg.h_cam_mm)

    def _read() -> Optional[np.ndarray]:
        tx, ty, _ = arm._tcp
        real_tcp = np.array([tx + drift_xy_mm[0], ty + drift_xy_mm[1]], dtype=float) + rng.normal(0.0, noise_mm, 2)
        fwd = np.array([0.0, 1.0])
        right = np.array([1.0, 0.0])
        marker_true = real_tcp - cfg.d_tip_mm * fwd
        # Inverse Parallaxe: vom wahren Marker auf die projizierte Blattebene
        marker_proj = np.array([
            cfg.x_cam_mm + (marker_true[0] - cfg.x_cam_mm) / scale,
            cfg.y_cam_mm + (marker_true[1] - cfg.y_cam_mm) / scale,
        ])
        half = 10.0
        # [top-left, top-right, bottom-right, bottom-left]
        return np.vstack([
            marker_proj + half * fwd - half * right,
            marker_proj + half * fwd + half * right,
            marker_proj - half * fwd + half * right,
            marker_proj - half * fwd - half * right,
        ])

    return _read


# ---------------------------------------------------------------------------
# 6. CLI-Einstiegspunkt (SIL-Demo oder realer Treiber via Factory)
# ---------------------------------------------------------------------------
def build_arm_driver(driver_key: str, config_path: Optional[str]) -> RobotArmBase:
    """Instanziiert den gewählten Treiber (Stufe 0, Stufe 1 oder SIL-Mock)."""
    if driver_key == "mock_4dof":
        return MockRobotArm("Waveshare_4DOF_SIL", has_feedback=False)
    if driver_key == "mock_so101":
        return MockRobotArm("SO101_Follower_SIL", has_feedback=True)
    if driver_key == "waveshare_4dof":
        from drivers.waveshare_4dof import Waveshare4DOFArm  # type: ignore[import-not-found]
        return Waveshare4DOFArm.from_yaml(config_path or "config/waveshare_4dof.yaml")
    if driver_key == "so101_follower":
        from drivers.so101_follower import SO101FollowerArm  # type: ignore[import-not-found]
        return SO101FollowerArm.from_yaml(config_path or "config/so101_follower.yaml")
    raise ValueError(f"Unbekannter Treiber: {driver_key}")


def resolve_compare_csv_pair(
    driver_key: str,
    out_csv: str | Path,
    compare_csv: str | Path,
) -> tuple[str | Path, str | Path]:
    """Ordnet `(csv_4dof, csv_so101)` unabhängig davon zu, welche Stufe gerade gemessen wurde."""
    if "so101" in driver_key.lower():
        return compare_csv, out_csv
    return out_csv, compare_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Messreihe M3: Workspace-Heatmap gegen RobotArmBase")
    parser.add_argument(
        "--driver",
        choices=["mock_4dof", "mock_so101", "waveshare_4dof", "so101_follower"],
        default="mock_4dof",
        help="Treiberklasse (Stufe 0, Stufe 1 oder SIL-Mock).",
    )
    parser.add_argument("--config", type=str, default=None, help="Pfad zur YAML-Konfiguration.")
    parser.add_argument("--out-csv", type=str, default="data/m3_workspace_scan.csv", help="Ausgabe-CSV.")
    parser.add_argument("--out-plot", type=str, default="plots/m3_workspace_heatmap", help="Plot-Dateistamm (PDF/SVG).")
    parser.add_argument("--compare-csv", type=str, default=None, help="Optionales 2. CSV für AK-02-Vergleichsplot.")
    parser.add_argument("--repeats", type=int, default=1, help="Wiederholungen pro Rasterpunkt (n=10 für Reliabilität).")
    args = parser.parse_args()

    cfg = ScanConfig.from_yaml(args.config) if args.config else ScanConfig(
        stufe="Stufe_1" if "so101" in args.driver else "Stufe_0",
        settle_time_s=0.0 if args.driver.startswith("mock_") else 0.5,
        frame_interval_s=0.0 if args.driver.startswith("mock_") else 0.03,
    )

    arm = build_arm_driver(args.driver, args.config)

    if isinstance(arm, MockRobotArm):
        drift = (2.8, -1.9) if "4DOF" in arm.name else (0.5, -0.3)
        noise = 1.4 if "4DOF" in arm.name else 0.35
        reader = make_mock_marker_reader(arm, cfg, drift_xy_mm=drift, noise_mm=noise)
    else:
        from vision.calibration import make_aruco_corner_reader  # type: ignore[import-not-found]
        reader = make_aruco_corner_reader(args.config)

    xs = np.arange(-90.0, 91.0, 30.0).tolist()
    ys = np.arange(80.0, 201.0, 30.0).tolist()

    try:
        rows = run_workspace_scan(
            arm=arm,
            read_marker_corners_mm=reader,
            xs_mm=xs,
            ys_mm=ys,
            cfg=cfg,
            csv_path=args.out_csv,
            n_repeats_per_point=args.repeats,
            include_backlash_row=True,
        )
    finally:
        if hasattr(reader, "close"):
            reader.close()  # type: ignore[attr-defined]

    ok_count = sum(1 for r in rows if r["erfolg_bool"] == "True")
    print(f"Scan abgeschlossen: {len(rows)} Zeilen ({ok_count} gültig) -> {args.out_csv}")

    pdf_p, svg_p = plot_single_arm_din(args.out_csv, title=arm.name, out_stem=args.out_plot)
    print(f"DIN-Vektorgrafiken erzeugt: {pdf_p}, {svg_p}")

    if args.compare_csv:
        csv_4dof, csv_so101 = resolve_compare_csv_pair(args.driver, args.out_csv, args.compare_csv)
        c_pdf, c_svg = plot_stage0_vs_stage1_din(
            csv_4dof=csv_4dof,
            csv_so101=csv_so101,
            out_stem=f"{args.out_plot}_vergleich",
        )
        print(f"AK-02-Vergleichsplot erzeugt: {c_pdf}, {c_svg}")


if __name__ == "__main__":
    main()
