"""DIN-461/1313- und Tufte-konforme Matplotlib-Vorlage für Projekt 2 (RC-Servo-Roboterarm).

Umgesetzte Vorgaben aus Jörn Loviscachs Lehrmaterial (Diagramme.docx, Praktikum_6.pdf)
sowie den Evaluationsmethoden aus Kramp (2024), Ruiz Holtgrefe (2025) und Axmann (2025):
  - Normgerechte Einheiten: "Größe in Einheit" (DIN 461 / DIN 1313), KEINE eckigen Klammern.
  - Deutsche Dezimalkommas auf allen Achsen und Colorbars.
  - Farbenblinden-taugliche Okabe-Ito-Palette + perzeptuell uniforme Farbskalen (cividis/viridis).
  - Reduzierter Rahmen (Data-to-Ink-Ratio nach Tufte), konsistente Schriftgrößen.
  - Explizite Deklaration des Fehlerbalken-Typs (SD, SE oder Größtfehler).
  - Geteilte x-Achse in zwei gestapelten Subplots statt unübersichtlicher Doppel-y-Achsen.
  - Vektorgrafik-Export als PDF und SVG (verlustfrei für LaTeX/Word).
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


# Farbenblinden-sichere Okabe-Ito-Palette (ca. 8 % Rot-Grün-Schwäche bei Männern berücksichtigt)
OKABE_ITO = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "bluish_green": "#009E73",
    "vermillion": "#D55E00",
    "reddish_purple": "#CC79A7",
    "sky_blue": "#56B4E9",
    "black": "#1A1A1A",
    "grey": "#7F7F7F",
}


def german_decimal_formatter(decimals: int = 1) -> FuncFormatter:
    """Formatiert Achsenwerte mit deutschem Dezimalkomma und echtem Minuszeichen."""
    def _fmt(val: float, _pos: int | None = None) -> str:
        if abs(val) < 1e-12:
            val = 0.0
        txt = f"{val:.{decimals}f}".replace(".", ",").replace("-", "−")
        return txt
    return FuncFormatter(_fmt)


def apply_din_tufte_style(font_size: int = 10) -> None:
    """Setzt konsistente, drucktaugliche Standardwerte für alle Diagramme der Arbeit."""
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": font_size,
        "axes.titlesize": font_size + 1,
        "axes.labelsize": font_size,
        "xtick.labelsize": font_size - 1,
        "ytick.labelsize": font_size - 1,
        "legend.fontsize": font_size - 1,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linestyle": "--",
        "grid.linewidth": 0.6,
        "savefig.bbox": "tight",
        "pdf.fonttype": 42,   # TrueType-Schriften einbetten (sauberer Text in PDF)
        "svg.fonttype": "none",
    })


def save_vector(fig: plt.Figure, out_stem: str | Path) -> tuple[Path, Path]:
    """Speichert eine Matplotlib-Figur reproduzierbar als PDF- und SVG-Vektorgrafik."""
    stem = Path(out_stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    pdf_path = stem.with_suffix(".pdf")
    svg_path = stem.with_suffix(".svg")
    fig.savefig(pdf_path)
    fig.savefig(svg_path)
    return pdf_path, svg_path


def plot_workspace_comparison(
    x_mm: np.ndarray,
    y_mm: np.ndarray,
    err_4dof_mm: np.ndarray,
    err_so101_mm: np.ndarray,
    dx_4dof_mm: np.ndarray | None = None,
    dy_4dof_mm: np.ndarray | None = None,
    dx_so101_mm: np.ndarray | None = None,
    dy_so101_mm: np.ndarray | None = None,
    vmax_mm: float = 10.0,
    out_stem: str | Path = "fig_workspace_vergleich",
) -> tuple[Path, Path]:
    """Erstellt zwei identisch skalierte 2D-Fehlerkarten (AK-02: Stufe 0 vs. Stufe 1)."""
    apply_din_tufte_style()
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.6), sharex=True, sharey=True)

    datasets = [
        (axes[0], "Stufe 0: Waveshare 4-DOF", err_4dof_mm, dx_4dof_mm, dy_4dof_mm),
        (axes[1], "Stufe 1: SO(101) Follower (6-DOF)", err_so101_mm, dx_so101_mm, dy_so101_mm),
    ]

    last_sc = None
    for ax, title, errs, dx, dy in datasets:
        last_sc = ax.scatter(
            x_mm, y_mm, c=errs, cmap="cividis_r",
            vmin=0.0, vmax=vmax_mm, s=85,
            edgecolors=OKABE_ITO["black"], linewidths=0.45, alpha=0.92,
        )
        if dx is not None and dy is not None:
            ax.quiver(
                x_mm, y_mm, dx, dy,
                angles="xy", scale_units="xy", scale=0.5,
                color=OKABE_ITO["vermillion"], width=0.0045,
                label="Fehlervektor (2× vergrößert)",
            )
            ax.legend(frameon=False, loc="upper right")
        ax.set_title(title)
        ax.set_xlabel("x in mm")
        ax.set_aspect("equal", adjustable="box")
        ax.xaxis.set_major_formatter(german_decimal_formatter(0))
        ax.yaxis.set_major_formatter(german_decimal_formatter(0))

    axes[0].set_ylabel("y in mm")

    cbar = fig.colorbar(last_sc, ax=axes, shrink=0.88, pad=0.03)
    cbar.set_label("Euklidischer Positionsfehler in mm")
    cbar.ax.yaxis.set_major_formatter(german_decimal_formatter(1))

    paths = save_vector(fig, out_stem)
    plt.close(fig)
    return paths


def plot_elasticity_regression(
    forces_n: np.ndarray,
    dz_4dof_mean_mm: np.ndarray,
    dz_4dof_sd_mm: np.ndarray,
    dz_so101_mean_mm: np.ndarray,
    dz_so101_sd_mm: np.ndarray,
    n_repeats: int = 5,
    out_stem: str | Path = "fig_elastizitaet_tcp",
) -> tuple[Path, Path]:
    """Plottet die statische Nachgiebigkeit am TCP mit Regressionsgerade und SD-Fehlerbalken."""
    apply_din_tufte_style()
    fig, ax = plt.subplots(figsize=(6.8, 4.4))

    series = [
        ("Stufe 0: 4-DOF-Arm", dz_4dof_mean_mm, dz_4dof_sd_mm, OKABE_ITO["vermillion"], "o", "-"),
        ("Stufe 1: SO(101) (PLA+)", dz_so101_mean_mm, dz_so101_sd_mm, OKABE_ITO["blue"], "s", "--"),
    ]

    f_grid = np.linspace(0.0, float(np.max(forces_n)) * 1.05, 100)
    for label, mean_dz, sd_dz, color, marker, ls in series:
        slope, intercept = np.polyfit(forces_n, mean_dz, 1)
        ax.errorbar(
            forces_n, mean_dz, yerr=sd_dz,
            fmt=marker, color=color, capsize=3.5, elinewidth=1.0,
            alpha=0.9, label=f"{label} (c = {slope:.2f}".replace(".", ",") + " mm/N)",
        )
        ax.plot(f_grid, slope * f_grid + intercept, linestyle=ls, color=color, linewidth=1.2, alpha=0.85)

    ax.set_xlim(left=0.0)
    ax.set_ylim(bottom=0.0)
    ax.set_xlabel("Vertikale Prüfkraft F in N")
    ax.set_ylabel("Vertikale Auslenkung Δz am TCP in mm")
    ax.set_title(f"Statische TCP-Nachgiebigkeit (Fehlerbalken: Standardabweichung, n = {n_repeats})")
    ax.xaxis.set_major_formatter(german_decimal_formatter(2))
    ax.yaxis.set_major_formatter(german_decimal_formatter(1))
    ax.legend(frameon=False, loc="upper left")

    paths = save_vector(fig, out_stem)
    plt.close(fig)
    return paths


def plot_stacked_telemetry(
    t_s: np.ndarray,
    angle_deg: np.ndarray,
    load_pct: np.ndarray,
    temp_c: np.ndarray,
    out_stem: str | Path = "fig_telemetrie_so101",
) -> tuple[Path, Path]:
    """Drei gestapelte Zeitreihen mit geteilter x-Achse (vermeidet unleserliche Doppel-y-Achsen)."""
    apply_din_tufte_style()
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(7.6, 6.2), sharex=True)

    ax1.plot(t_s, angle_deg, color=OKABE_ITO["blue"], linewidth=1.3)
    ax1.set_ylabel("Gelenkwinkel in °")
    ax1.yaxis.set_major_formatter(german_decimal_formatter(0))

    ax2.plot(t_s, load_pct, color=OKABE_ITO["vermillion"], linewidth=1.3)
    ax2.axhline(80.0, color=OKABE_ITO["grey"], linestyle=":", linewidth=1.0, label="Soft-Limit (80 %)")
    ax2.set_ylabel("Motorlast in %")
    ax2.set_ylim(0.0, 100.0)
    ax2.yaxis.set_major_formatter(german_decimal_formatter(0))
    ax2.legend(frameon=False, loc="upper right")

    ax3.step(t_s, temp_c, where="post", color=OKABE_ITO["bluish_green"], linewidth=1.3)
    ax3.set_ylabel("Temperatur in °C")
    ax3.set_xlabel("Zeit t in s")
    ax3.xaxis.set_major_formatter(german_decimal_formatter(1))
    ax3.yaxis.set_major_formatter(german_decimal_formatter(1))

    fig.suptitle("SO(101) Telemetrie-Log (Winkel & Last pro Zyklus, Temperatur im Peephole-Takt)", y=0.98)
    fig.tight_layout()
    paths = save_vector(fig, out_stem)
    plt.close(fig)
    return paths


def plot_latency_histogram(
    latencies_ms: np.ndarray,
    out_stem: str | Path = "fig_bus_latenz_histogramm",
) -> tuple[Path, Path]:
    """Histogramm der Bus-Zykluszeit inkl. Median und 99.-Perzentil (nach Kramp 2024)."""
    apply_din_tufte_style()
    fig, ax = plt.subplots(figsize=(6.8, 4.0))

    ax.hist(latencies_ms, bins=30, color=OKABE_ITO["blue"], alpha=0.75, edgecolor=OKABE_ITO["black"], linewidth=0.5)
    med = float(np.median(latencies_ms))
    p99 = float(np.percentile(latencies_ms, 99))
    w_max = float(np.max(latencies_ms))

    ax.axvline(med, color=OKABE_ITO["black"], linestyle="-", linewidth=1.3,
               label=f"Median: {med:.2f} ms".replace(".", ","))
    ax.axvline(p99, color=OKABE_ITO["orange"], linestyle="--", linewidth=1.3,
               label=f"99.-Perzentil: {p99:.2f} ms".replace(".", ","))
    ax.axvline(w_max, color=OKABE_ITO["vermillion"], linestyle=":", linewidth=1.3,
               label=f"Maximum: {w_max:.2f} ms".replace(".", ","))

    ax.set_xlabel("Zykluszeit pro Schreib-Lese-Durchlauf in ms")
    ax.set_ylabel("Häufigkeit")
    ax.set_title(f"Verteilung der Bus-Kommunikationslatenz (n = {len(latencies_ms)})")
    ax.xaxis.set_major_formatter(german_decimal_formatter(2))
    ax.legend(frameon=False, loc="upper right")

    paths = save_vector(fig, out_stem)
    plt.close(fig)
    return paths


def plot_confusion_matrix(
    cm: np.ndarray,
    class_names: list[str],
    title: str = "Konfusionsmatrix: 6-Farben-Kegelerkennung",
    out_stem: str | Path = "fig_konfusionsmatrix",
) -> tuple[Path, Path]:
    """Zeigt die Konfusionsmatrix für OpenCV oder multimodales LLM (nach Praktikum 3)."""
    apply_din_tufte_style()
    fig, ax = plt.subplots(figsize=(5.8, 5.0))
    im = ax.imshow(cm, cmap="cividis", vmin=0, vmax=max(1, int(np.max(cm))))

    ax.set_xticks(range(len(class_names)))
    ax.set_yticks(range(len(class_names)))
    ax.set_xticklabels(class_names, rotation=30, ha="right")
    ax.set_yticklabels(class_names)
    ax.set_xlabel("Vorhergesagte Klasse")
    ax.set_ylabel("Wahre Klasse (Ground Truth)")
    ax.set_title(title)
    ax.grid(False)

    thresh = float(np.max(cm)) * 0.55
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            val = int(cm[i, j])
            txt_color = "black" if val > thresh else "white"
            ax.text(j, i, str(val), ha="center", va="center", color=txt_color, fontsize=9)

    cbar = fig.colorbar(im, ax=ax, shrink=0.82)
    cbar.set_label("Anzahl Klassifikationen")

    paths = save_vector(fig, out_stem)
    plt.close(fig)
    return paths


if __name__ == "__main__":
    # Selbsttest mit synthetischen Beispieldaten (erzeugt Beispiel-Vektorgrafiken in ./demo_plots)
    rng = np.random.default_rng(42)
    gx, gy = np.meshgrid(np.linspace(-90, 90, 7), np.linspace(80, 200, 5))
    x_flat, y_flat = gx.ravel(), gy.ravel()

    out_dir = Path("demo_plots")
    plot_workspace_comparison(
        x_flat, y_flat,
        err_4dof_mm=rng.uniform(2.0, 8.5, size=x_flat.size),
        err_so101_mm=rng.uniform(0.6, 2.8, size=x_flat.size),
        dx_4dof_mm=rng.normal(1.2, 1.5, size=x_flat.size),
        dy_4dof_mm=rng.normal(-0.8, 1.5, size=x_flat.size),
        dx_so101_mm=rng.normal(0.2, 0.5, size=x_flat.size),
        dy_so101_mm=rng.normal(-0.1, 0.5, size=x_flat.size),
        out_stem=out_dir / "demo_workspace_vergleich",
    )
    plot_elasticity_regression(
        forces_n=np.array([0.0, 0.5, 1.0, 1.5, 2.0]),
        dz_4dof_mean_mm=np.array([0.0, 2.1, 4.4, 6.8, 9.5]),
        dz_4dof_sd_mm=np.array([0.1, 0.3, 0.4, 0.5, 0.6]),
        dz_so101_mean_mm=np.array([0.0, 0.5, 1.1, 1.6, 2.2]),
        dz_so101_sd_mm=np.array([0.05, 0.1, 0.12, 0.15, 0.18]),
        out_stem=out_dir / "demo_elastizitaet",
    )
    t = np.linspace(0.0, 10.0, 200)
    plot_stacked_telemetry(
        t_s=t,
        angle_deg=45.0 + 30.0 * np.sin(0.8 * t),
        load_pct=25.0 + 18.0 * np.abs(np.cos(0.8 * t)),
        temp_c=28.0 + 0.5 * np.floor(t / 2.0),
        out_stem=out_dir / "demo_telemetrie",
    )
    plot_latency_histogram(
        latencies_ms=np.concatenate([rng.normal(2.4, 0.25, 490), rng.uniform(4.0, 6.5, 10)]),
        out_stem=out_dir / "demo_latenz",
    )
    classes = ["Blau", "Rot", "Grün", "Gelb", "Schwarz", "Lila"]
    cm_demo = np.diag([19, 18, 20, 19, 17, 18])
    cm_demo[4, 0] = 2
    cm_demo[5, 1] = 2
    plot_confusion_matrix(cm_demo, classes, out_stem=out_dir / "demo_konfusionsmatrix")
    print("Alle 5 DIN-konformen Demo-Vektorgrafiken erfolgreich erzeugt.")
