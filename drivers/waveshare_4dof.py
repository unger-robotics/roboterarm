"""Stufe-0-Treiber für den Waveshare 17257 4-DOF RC-Servo-Roboterarm über XIAO ESP32-S3.

Implementiert `drivers.base.RobotArmBase` (ANF-SW-01 bis ANF-SW-06, AK-01) gegen die
Firmware in `firmware/` (Etappe 1, Stand 2026-12-11; Protokoll in `drivers/rc_servo_protokoll.py`
und `firmware/README.md`):

  - Kinematik aus Messungen statt Servo-Nennwinkeln (`drivers/kinematik_4dof.py`):
    Stützstellentabellen je Achse, Kopplungskorrektur, Drehachse im Feld des A4-Kalibrierblatts.
  - Die Firmware fährt genau eine Achse zur Zeit als Rampe (`PULS <achse> <us> <us/s>`) und hält
    eine Fahrt nach 500 ms ohne Zeile an (ANF-FW-07). Der Treiber fragt deshalb in jeder Fahrt alle
    0,1 s `ZUSTAND` und wartet auf `HALT ZIEL`.
  - Bewegungsreihenfolge je Zielstellung: Achse 1 (Unterarm) zuerst, wenn sie hebt, und dann
    von oben (50 µs Überschwingen; von unten brummte der MG90S, doku/messungen/
    rc-servo-messblatt-arm.md, „Was schon gemessen ist“); Achse 2 vor Achse 0, wenn der
    Oberarm einzieht; Achse 1 zuletzt, wenn sie senkt; der Greifer am Schluss. Achse 2 kommt
    immer von unten (steigender Puls) an ihr Ziel, wie ihre Tabelle gemessen ist: Ein kleineres
    Ziel fährt sie erst 50 µs darunter an (Umkehrspanne 3,5°). Achse 0 ebenso, 40 µs darunter
    (Umkehrspanne 1,1°, seit 2026-12-13). Vor dem Fahren
    werden alle Zwischenstellungen gegen die Tischgrenze `z_min_mm` geprüft.
  - Endanschläge gelten aus der Firmware (`HILFE`, ANF-FW-03); die Werte in der YAML dienen nur der
    Planung ohne Verbindung.
  - Open-Loop nach ANF-SW-05: `has_feedback == False`, `ArmState` mit kommandierten Werten,
    `joint_loads=None`, `temperatures_c=None`.
  - `SimulatedESP32Transport` bildet die Firmware samt Rampe, Funkstille, Endanschlägen und
    Zustandsautomat über eine virtuelle Uhr nach (SIL ohne Hardware).
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from pathlib import Path
import time
from typing import Any, Optional, Protocol, Sequence

from drivers.base import ArmState, RobotArmBase
from drivers.kinematik_4dof import Kinematik4DOF, Kinematik4DOFConfig, Gelenke, KinematikFehler, Ort, Pulse
from drivers.rc_servo_protokoll import (
    ANZAHL_ACHSEN,
    BEREIT,
    FAHRT,
    GESPERRT,
    Grenzen,
    Zustandszeile,
    erstes_wort,
    ist_antwort,
    nennwinkel_aus_puls,
    puls_aus_nennwinkel,
    zerlege_hilfe,
    zerlege_zustand,
)

ACHSE_DREH, ACHSE_LINKS, ACHSE_RECHTS, ACHSE_GREIFER = 0, 1, 2, 3  # doku/21: Kanäle: Blick vom XIAO zum Greifer


# ---------------------------------------------------------------------------
# 1. Konfigurations-Datenklassen (passend zu config/waveshare_4dof.yaml)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class AchsenConfig:
    """Eine Achse am HAT: Kanal = Achse, Endanschläge und Ruhestellung in µs."""

    achse: int
    name: str
    model: str = "MG90S"
    pwm_min_us: float = 500.0
    pwm_max_us: float = 2500.0
    home_us: float = 1500.0


@dataclass(frozen=True)
class SerialConfig:
    port: str = "/dev/cu.usbmodem101"  # [gemessen 2026-12-10] Port an der jetzigen Buchse
    baudrate: int = 115200
    timeout_s: float = 0.25  # [ANF-FW-15] Antwortwartezeit; Antworten kamen nach höchstens 49 ms
    boot_delay_s: float = 0.0  # natives USB des ESP32-S3: Öffnen startet den XIAO nicht neu
    protocol: str = "rc_servo_xiao"
    simulated_serial: bool = False


@dataclass(frozen=True)
class FirmwareConfig:
    """Ablauf gegenüber der Firmware (Fahrt abwarten, Freigabe, Trennen)."""

    zustand_abfrage_s: float = 0.1  # wie die Konsole; die Firmware hält nach 0,5 s Funkstille (ANF-FW-07)
    fahrt_reserve_s: float = 2.0  # [gewählt] so viel länger als gerechnet darf eine Rampe dauern
    anlauf_timeout_s: float = 6.0  # [gewählt] FREIGABE schaltet 4 Achsen im Abstand von 1 s (doku/21: 5-V-Regler)
    freigabe_beim_verbinden: bool = True
    sperren_beim_trennen: bool = True


@dataclass(frozen=True)
class Safety4DOFConfig:
    z_min_mm: float = 5.0  # harte Tischgrenze (Greifpunkt über dem Blatt)
    z_max_mm: float = 165.0
    x_min_mm: float = -205.0  # [gewählt 2026-12-12] 3 bis 9 Uhr
    x_max_mm: float = 205.0
    y_min_mm: float = -45.0
    y_max_mm: float = 210.0
    tempo_min_us_je_s: float = 10.0  # [gewählt] Firmware erlaubt 1..200 µs/s
    tempo_max_us_je_s: float = 200.0  # Firmware-Grenze; speed 0,5 -> 100 µs/s (am Arm erprobt)
    default_speed: float = 0.5
    ueberschwingen_links_us: float = 50.0  # [gemessen 2026-12-10] 1450 -> 1400: 0,032 A statt 0,111 A
    # [gewählt] Umkehrspanne Achse 2 3,5° ≈ 34 µs [gemessen 2026-12-10]; Ziel immer von unten
    ueberschwingen_rechts_us: float = 50.0
    # [gewählt 2026-12-13] Umkehrspanne Achse 0 1,1°, höchstens 1,7° ≈ 19 µs [gemessen 2026-12-13,
    # experiments/drehachse_messen.py]; Ziel immer von unten
    ueberschwingen_dreh_us: float = 40.0


DEFAULT_ACHSEN: tuple[AchsenConfig, ...] = (
    AchsenConfig(0, "drehachse", "MG996R", 575.0, 2500.0, 1500.0),
    AchsenConfig(1, "armgelenk_links_unterarm", "MG996R", 600.0, 1450.0, 1400.0),  # seit 2026-12-13
    AchsenConfig(2, "armgelenk_rechts_oberarm", "MG90S", 950.0, 2325.0, 1500.0),
    AchsenConfig(3, "greifer", "MG90S", 1200.0, 1800.0, 1500.0),
)


@dataclass(frozen=True)
class Waveshare4DOFConfig:
    arm_name: str = "Waveshare_17257_4DOF"
    serial: SerialConfig = field(default_factory=SerialConfig)
    firmware: FirmwareConfig = field(default_factory=FirmwareConfig)
    kinematics: Kinematik4DOFConfig = field(default_factory=Kinematik4DOFConfig)
    safety: Safety4DOFConfig = field(default_factory=Safety4DOFConfig)
    gripper_closed_us: float = 1235.0  # [gewählt 2026-12-11, doku/21: Greifer] hält den Kegel, 10 von 10 Umsetzungen
    gripper_open_us: float = 1450.0  # [gemessen 2026-12-11] 28 mm Spitze, 6..8 mm Spiel am Kegel (doku/21: Greifer)
    achsen: tuple[AchsenConfig, ...] = DEFAULT_ACHSEN

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> "Waveshare4DOFConfig":
        """Lädt `config/waveshare_4dof.yaml` (benötigt `pyyaml`: `pip install pyyaml`)."""
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "PyYAML ist nicht installiert. Bitte `pip install pyyaml` ausführen."
            ) from exc

        data: dict[str, Any] = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8")) or {}
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Waveshare4DOFConfig":
        arm_sec = data.get("arm", {})
        ser_sec = data.get("serial", {})
        fw_sec = data.get("firmware", {})
        kin_sec = data.get("kinematics", {})
        saf_sec = data.get("safety", {})
        grp_sec = data.get("gripper", {})
        srv_raw = data.get("servos", [])

        def _pick(dc: type, sec: dict[str, Any]) -> dict[str, Any]:
            return {k: sec[k] for k in dc.__dataclass_fields__ if k in sec}

        achsen = tuple(
            AchsenConfig(
                achse=int(s.get("channel", s.get("id"))),
                name=str(s.get("name", f"achse_{s.get('id')}")),
                model=str(s.get("model", "MG90S")),
                pwm_min_us=float(s.get("pwm_min_us", 500.0)),
                pwm_max_us=float(s.get("pwm_max_us", 2500.0)),
                home_us=float(s.get("home_us", 1500.0)),
            )
            for s in srv_raw
        ) or DEFAULT_ACHSEN

        return cls(
            arm_name=str(arm_sec.get("name", "Waveshare_17257_4DOF")),
            serial=SerialConfig(**_pick(SerialConfig, ser_sec)),
            firmware=FirmwareConfig(**_pick(FirmwareConfig, fw_sec)),
            kinematics=Kinematik4DOFConfig.from_dict(kin_sec),
            safety=Safety4DOFConfig(**_pick(Safety4DOFConfig, saf_sec)),
            gripper_closed_us=float(grp_sec.get("closed_us", 1235.0)),
            gripper_open_us=float(grp_sec.get("open_us", 1450.0)),
            achsen=achsen,
        )


# ---------------------------------------------------------------------------
# 2. Zeilentransport zum XIAO (pyserial + nachgebildete Firmware)
# ---------------------------------------------------------------------------
class ESP32LineTransport(Protocol):
    """Zeilenschnittstelle zwischen PC (Python) und XIAO ESP32-S3."""

    def open(self) -> None: ...
    def close(self) -> None: ...
    def send_command(self, line: str, extra_timeout_s: float = 0.0) -> str: ...
    def sleep(self, seconds: float) -> None: ...


class ESP32SerialTransport:
    """Echte USB-Verbindung zum XIAO über `pyserial` (lazy import).

    Je Befehl genau eine Antwortzeile (ANF-FW-01). Zeilen ohne Antwortwort (Startmeldungen des
    ESP32) werden übersprungen. Nach einer Zeitüberschreitung (ANF-FW-15) merkt sich der
    Transport das Befehlswort: Eine verspätete Antwort wird dem älteren Befehl zugeordnet
    (Zustandszeile nur zu ZUSTAND) und nicht als Antwort auf den nächsten genommen.
    """

    LESE_WARTEZEIT_S = 0.02  # einzelnes Lesen, kurz wegen der Abfrage alle 0,1 s

    def __init__(self, port: str, baudrate: int = 115200, timeout_s: float = 0.25, boot_delay_s: float = 0.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout_s = timeout_s
        self.boot_delay_s = boot_delay_s
        self._ser: Any = None
        self._rest = ""
        self._zeilen: list[str] = []
        self._ausstehend: list[str] = []

    def open(self) -> None:
        try:
            import serial  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "pyserial ist nicht installiert. Bitte `pip install pyserial` ausführen."
            ) from exc
        try:
            self._ser = serial.Serial(self.port, self.baudrate, timeout=self.LESE_WARTEZEIT_S, exclusive=True)
        except (serial.SerialException, OSError) as exc:
            raise ConnectionError(
                f"Port {self.port} nicht da oder belegt (Konsole oder `pio device monitor` noch offen?)."
            ) from exc
        if self.boot_delay_s > 0:
            time.sleep(self.boot_delay_s)
        self._ser.reset_input_buffer()

    def close(self) -> None:
        if self._ser is not None and self._ser.is_open:
            self._ser.close()
        self._ser = None

    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)

    def _lies(self) -> None:
        daten = self._ser.read(256)
        text = self._rest + daten.decode("ascii", errors="replace")
        vorne, ende, self._rest = text.rpartition("\n")
        if ende:
            self._zeilen.extend(z.removesuffix("\r") for z in vorne.split("\n"))

    def _ist_verspaetet(self, antwort: str) -> bool:
        ist_zustand = erstes_wort(antwort) == "ZUSTAND"
        while self._ausstehend:
            aelter = self._ausstehend.pop(0)
            if (aelter == "ZUSTAND") == ist_zustand:
                return True
        return False

    def send_command(self, line: str, extra_timeout_s: float = 0.0) -> str:
        """Sendet eine Zeile und liefert genau ihre Antwortzeile; TimeoutError nach ANF-FW-15."""
        if self._ser is None:
            raise RuntimeError("Serielle Verbindung ist nicht geöffnet.")
        wort = erstes_wort(line)
        self._ser.write((line.strip() + "\n").encode("ascii"))
        frist = time.monotonic() + self.timeout_s + max(0.0, extra_timeout_s)
        while True:
            while self._zeilen:
                zeile = self._zeilen.pop(0)
                if ist_antwort(zeile) and not self._ist_verspaetet(zeile):
                    return zeile
            if time.monotonic() >= frist:
                self._ausstehend.append(wort)
                raise TimeoutError(f"Keine Antwort vom XIAO auf {line.strip()!r} (ANF-FW-15).")
            self._lies()


class SimulatedESP32Transport:
    """Nachgebildete Firmware (Etappe 1) für Unit- und SIL-Tests ohne Hardware.

    Bildet Befehlsformat, Fehlertexte, Zustandsautomat (GESPERRT, BEREIT, FAHRT), Endanschläge
    je Achse (ANF-FW-03), Rampe in µs über eine virtuelle Uhr, Funkstille nach 0,5 s (ANF-FW-07), Anlauf nach
    FREIGABE und einen fehlenden PCA9685 nach. `sleep()` stellt nur die virtuelle Uhr vor.
    Die Endanschläge sind eine Kopie von `firmware/lib/achsen/achsen.cpp`; im Betrieb gilt `HILFE`.
    """

    PULS_GRENZEN_US: Grenzen = ((575.0, 2500.0), (600.0, 1450.0), (950.0, 2325.0), (1200.0, 1800.0))
    HART_US = (500.0, 2500.0)  # [Waveshare 2018, S. 13]
    TEMPO_GRAD = (1.0, 60.0)
    TEMPO_US = (1.0, 200.0)
    START_GRAD = (90.0, 85.5, 90.0, 90.0)  # Startstellung nach FREIGABE
    FUNKSTILLE_S = 0.5  # ANF-FW-07
    MAX_ZEICHEN = 63  # C21
    HILFE_ANFANG = (
        "HILFE FREIGABE SPERREN STOPP ZUSTAND HILFE FAHRE <achse> <grad> <grad/s> "
        "PULS <achse> <us> <us/s> GRENZEN"
    )

    def __init__(self, anlauf_s: float = 0.0, grenzen_us: Optional[Grenzen] = None) -> None:
        self.is_open = False
        self.pca_ok = True
        self.anlauf_s = anlauf_s  # Abstand der Achsen beim Anlauf (Firmware: 1 s)
        self.grenzen_us: Grenzen = grenzen_us or self.PULS_GRENZEN_US
        self.zustand = GESPERRT
        self.fehler = "KEINER"
        self.halt = "KEINER"
        self.puls_us: list[Optional[float]] = [None] * ANZAHL_ACHSEN
        self.uhr_s = 0.0
        self.command_history: list[str] = []
        self._letzte_zeile_s = 0.0
        self._freigabe_s = 0.0
        self._fahrt: Optional[tuple[int, float, float, float, float]] = None  # achse, start, ziel, tempo, t0

    # -- Uhr und Rampe ---------------------------------------------------------
    def open(self) -> None:
        self.is_open = True

    def close(self) -> None:
        self.is_open = False

    def sleep(self, seconds: float) -> None:
        self.uhr_s += max(0.0, seconds)

    @property
    def estop(self) -> bool:
        """Kompatibel zu den alten Tests: gesperrt heißt Ausgänge aus."""
        return self.zustand == GESPERRT

    def _puls_zur_zeit(self, t: float) -> tuple[float, bool]:
        assert self._fahrt is not None
        _achse, start, ziel, tempo, t0 = self._fahrt
        weg = tempo * max(0.0, t - t0)
        if weg >= abs(ziel - start):
            return ziel, True
        return start + math.copysign(weg, ziel - start), False

    def _nachfuehren(self) -> None:
        if self._fahrt is None:
            return
        achse = self._fahrt[0]
        if self.uhr_s - self._letzte_zeile_s > self.FUNKSTILLE_S:
            us, fertig = self._puls_zur_zeit(self._letzte_zeile_s + self.FUNKSTILLE_S)
            self.puls_us[achse] = us
            self._fahrt = None
            self.zustand = BEREIT
            self.halt = "ZIEL" if fertig else "FUNKSTILLE"
            return
        us, fertig = self._puls_zur_zeit(self.uhr_s)
        self.puls_us[achse] = us
        if fertig:
            self._fahrt = None
            self.zustand = BEREIT
            self.halt = "ZIEL"

    def _im_anlauf(self) -> bool:
        return self.zustand == BEREIT and self.uhr_s < self._freigabe_s + 3 * self.anlauf_s

    def _sichtbare_pulse(self) -> list[Optional[float]]:
        if self.zustand == GESPERRT:
            return [None] * ANZAHL_ACHSEN
        eingeschaltet = ANZAHL_ACHSEN
        if self.anlauf_s > 0:
            eingeschaltet = min(ANZAHL_ACHSEN, int((self.uhr_s - self._freigabe_s) / self.anlauf_s) + 1)
        return [p if i < eingeschaltet else None for i, p in enumerate(self.puls_us)]

    # -- Antworten ---------------------------------------------------------------
    def _zustandszeile(self) -> str:
        pulse = self._sichtbare_pulse()
        w = " ".join("-" if p is None else f"{nennwinkel_aus_puls(p):.1f}" for p in pulse)
        p = " ".join("-" if x is None else f"{x:.1f}" for x in pulse)
        return f"ZUSTAND {self.zustand} W {w} P {p} FEHLER {self.fehler} HALT {self.halt}"

    def _hilfe(self) -> str:
        grad = " ".join(f"{nennwinkel_aus_puls(u):.1f} {nennwinkel_aus_puls(o):.1f}" for u, o in self.grenzen_us)
        us = " ".join(f"{u:.0f} {o:.0f}" for u, o in self.grenzen_us)
        return f"{self.HILFE_ANFANG} {grad} PULS {us}"

    def send_command(self, line: str, extra_timeout_s: float = 0.0) -> str:
        if not self.is_open:
            raise RuntimeError("Simulierte serielle Verbindung ist nicht geöffnet.")
        cmd = line.strip()
        self.command_history.append(cmd)
        self._nachfuehren()
        self._letzte_zeile_s = self.uhr_s
        if len(cmd) > self.MAX_ZEICHEN:
            return "FEHLER ZU_LANG"
        teile = cmd.upper().split()
        if not teile:
            return "FEHLER UNBEKANNT"
        verb, args = teile[0], teile[1:]
        erwartet = {"FREIGABE": 0, "SPERREN": 0, "STOPP": 0, "ZUSTAND": 0, "HILFE": 0, "FAHRE": 3, "PULS": 3}
        if verb not in erwartet:
            return "FEHLER UNBEKANNT"
        if len(args) != erwartet[verb]:
            return "FEHLER ARGUMENTE"
        try:
            zahlen = [float(a) for a in args]
        except ValueError:
            return "FEHLER ZAHL"
        if any(not math.isfinite(z) for z in zahlen):
            return "FEHLER ZAHL"

        if verb == "ZUSTAND":
            if not self.pca_ok and self.zustand != GESPERRT:
                self._sperren("PCA_ANTWORTET_NICHT", "PCA")
            elif not self.pca_ok:
                self.fehler = "PCA_ANTWORTET_NICHT"
            return self._zustandszeile()
        if verb == "HILFE":
            return self._hilfe()
        if verb == "STOPP":
            if self.zustand == FAHRT:
                self._fahrt = None
                self.zustand = BEREIT
                self.halt = "STOPP"
            return "OK"
        if verb == "SPERREN":
            if not self.pca_ok:
                self._sperren("PCA_ANTWORTET_NICHT", "PCA")
                return "FEHLER PCA_ANTWORTET_NICHT"
            self._sperren(self.fehler, "SPERREN" if self.zustand == FAHRT else self.halt)
            return "OK"
        if verb == "FREIGABE":
            if self.zustand == FAHRT:
                return "FEHLER IN_FAHRT"
            if self.zustand == BEREIT:
                return "FEHLER SCHON_BEREIT"
            if not self.pca_ok:
                self.fehler = "PCA_ANTWORTET_NICHT"
                return "FEHLER PCA_ANTWORTET_NICHT"
            self.fehler = "KEINER"
            self.zustand = BEREIT
            self.puls_us = [puls_aus_nennwinkel(g) for g in self.START_GRAD]
            self._freigabe_s = self.uhr_s
            return "OK"

        # FAHRE / PULS
        if not self.pca_ok:
            self._sperren("PCA_ANTWORTET_NICHT", "PCA")
        if self.zustand == GESPERRT:
            return f"FEHLER GESPERRT {self.fehler}"
        if self.zustand == FAHRT:
            return "FEHLER IN_FAHRT"
        if self._im_anlauf():
            return "FEHLER ANLAUF"
        achse_f, ziel, tempo = zahlen
        achse = int(achse_f)
        if achse_f != achse or not 0 <= achse < ANZAHL_ACHSEN:
            return f"FEHLER ACHSE {args[0]}"
        unten, oben = self.grenzen_us[achse]
        if verb == "FAHRE":
            g_unten, g_oben = nennwinkel_aus_puls(unten), nennwinkel_aus_puls(oben)
            if not g_unten <= ziel <= g_oben:
                return f"FEHLER WINKEL_AUSSERHALB {achse} {g_unten:.1f} {g_oben:.1f}"
            if not self.TEMPO_GRAD[0] <= tempo <= self.TEMPO_GRAD[1]:
                return "FEHLER TEMPO_AUSSERHALB"
            ziel_us, tempo_us = puls_aus_nennwinkel(ziel), tempo * (2000.0 / 180.0)
        else:
            if not (self.HART_US[0] <= ziel <= self.HART_US[1] and unten <= ziel <= oben):
                return f"FEHLER PULS_AUSSERHALB {achse} {unten:.0f} {oben:.0f}"
            if not self.TEMPO_US[0] <= tempo <= self.TEMPO_US[1]:
                return "FEHLER TEMPO_AUSSERHALB"
            ziel_us, tempo_us = ziel, tempo
        start = self.puls_us[achse]
        assert start is not None
        self._fahrt = (achse, start, ziel_us, tempo_us, self.uhr_s)
        self.zustand = FAHRT
        self.halt = "KEINER"
        return "OK"

    def _sperren(self, fehler: str, halt: str) -> None:
        self._fahrt = None
        self.zustand = GESPERRT
        self.fehler = fehler
        self.halt = halt
        self.puls_us = [None] * ANZAHL_ACHSEN


# ---------------------------------------------------------------------------
# 3. Hauptklasse: Waveshare4DOFArm(RobotArmBase)
# ---------------------------------------------------------------------------
class Waveshare4DOFArm(RobotArmBase):
    """Stufe-0-Treiber für den Waveshare 17257 4-DOF-Arm nach `RobotArmBase`.

    Gelenkwinkel (`move_joints`, `ArmState.joint_angles_deg`):
    (Drehwinkel im Feld, 0° = +x gegen die Uhr; Oberarm alpha; Unterarm beta;
    Greifer-Nennwinkel der Firmware (µs - 500) * 0,09), alle in Grad.
    """

    def __init__(self, config: Waveshare4DOFConfig, transport: Optional[ESP32LineTransport] = None):
        self.cfg = config
        self._achsen = tuple(sorted(self.cfg.achsen, key=lambda a: a.achse))
        if [a.achse for a in self._achsen] != list(range(ANZAHL_ACHSEN)):
            raise ValueError(f"Waveshare4DOFArm erwartet die Achsen 0..3, erhalten: {[a.achse for a in self._achsen]}")
        self.kin = Kinematik4DOF(self.cfg.kinematics)

        if transport is not None:
            self._transport: ESP32LineTransport = transport
        elif self.cfg.serial.simulated_serial:
            self._transport = SimulatedESP32Transport()
        else:
            self._transport = ESP32SerialTransport(
                port=self.cfg.serial.port,
                baudrate=self.cfg.serial.baudrate,
                timeout_s=self.cfg.serial.timeout_s,
                boot_delay_s=self.cfg.serial.boot_delay_s,
            )

        self._connected = False
        self._estop_active = False
        self._grenzen: Grenzen = tuple((a.pwm_min_us, a.pwm_max_us) for a in self._achsen)
        self._pulse: list[Optional[float]] = [None] * ANZAHL_ACHSEN
        self._rechts_von_unten = False  # Achse 2 zuletzt steigend am Ziel angekommen?
        self._dreh_von_unten = False  # Achse 0 ebenso
        self.letzter_fehler: str = ""

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> "Waveshare4DOFArm":
        """Factory-Methode für `experiments/workspace_heatmap.py` und `ai/llm_planner.py`."""
        return cls(Waveshare4DOFConfig.from_yaml(yaml_path))

    @property
    def name(self) -> str:
        return self.cfg.arm_name

    @property
    def has_feedback(self) -> bool:
        return False

    @property
    def endanschlaege_us(self) -> Grenzen:
        """Endanschläge je Achse in µs (nach `connect()` aus der Firmware)."""
        return self._grenzen

    # -----------------------------------------------------------------------
    # Firmware-Zugriff
    # -----------------------------------------------------------------------
    def _send(self, line: str) -> str:
        return self._transport.send_command(line)

    def _zustand(self) -> Zustandszeile:
        zeile = self._send("ZUSTAND")
        z = zerlege_zustand(zeile)
        if z is None:
            raise RuntimeError(f"Unerwartete Antwort auf ZUSTAND: {zeile!r}")
        self._pulse = list(z.puls_us)
        return z

    def _freigabe(self) -> None:
        """FREIGABE, Anlauf abwarten, Achse 1 von der Startstellung 1450 µs auf ihre Ruhe."""
        self._rechts_von_unten = False  # Anlauf: Richtung von Achse 2 unbekannt
        self._dreh_von_unten = False
        antwort = self._send("FREIGABE")
        if antwort.startswith("FEHLER PCA"):
            raise ConnectionError(
                f"{antwort}: PCA9685 (0x40) antwortet nicht. Servoversorgung 12,0 V / 1,4 A, "
                "XT60 und Taste „Output“ am Netzteil prüfen, Verdrahtung SDA D4/SCL D5 mit Pull-ups."
            )
        if antwort not in ("OK", "FEHLER SCHON_BEREIT"):
            raise ConnectionError(f"FREIGABE abgelehnt: {antwort}")
        frist = self.cfg.firmware.anlauf_timeout_s
        gewartet = 0.0
        while True:
            z = self._zustand()
            if z.zustand == BEREIT and all(p is not None for p in z.puls_us):
                break
            if gewartet >= frist:
                raise ConnectionError(f"Anlauf nach FREIGABE nicht fertig: {z}")
            self._transport.sleep(self.cfg.firmware.zustand_abfrage_s)
            gewartet += self.cfg.firmware.zustand_abfrage_s
        # Achse 1 steht nach FREIGABE auf 1450 µs (Startstellung); von oben auf die Ruhe. Der MG996R
        # brummt dort nicht (0,036 A [gemessen 2026-12-13]); die Ruhe von oben gilt, weil die Tabelle
        # von Achse 1 von oben gemessen ist.
        home_links = self._achsen[ACHSE_LINKS].home_us
        if not self._fahre_achse(ACHSE_LINKS, home_links, self._tempo(self.cfg.safety.default_speed)):
            raise ConnectionError(f"Achse 1 nach FREIGABE nicht in Ruhe: {self.letzter_fehler}")

    def connect(self) -> None:
        self._transport.open()
        self._connected = True
        self._estop_active = False
        try:
            hilfe = self._send("HILFE")
            grenzen = zerlege_hilfe(hilfe)
            if grenzen is None:
                raise ConnectionError(
                    "HILFE ohne Endanschläge je Achse in µs: Firmware ab Stand 2026-12-11 hochladen "
                    "(`pio run -d firmware -t upload`)."
                )
            self._grenzen = grenzen
            z = self._zustand()
            if z.zustand == FAHRT:
                self._send("STOPP")
                z = self._zustand()
            if z.zustand == GESPERRT and self.cfg.firmware.freigabe_beim_verbinden:
                self._freigabe()
        except Exception:
            self._transport.close()
            self._connected = False
            raise

    def disconnect(self) -> None:
        if not self._connected:
            return
        try:
            if self._zustand().zustand == FAHRT:
                self._send("STOPP")
            if self.cfg.firmware.sperren_beim_trennen:
                self._send("SPERREN")
        except Exception:
            pass
        finally:
            self._transport.close()
            self._connected = False

    def emergency_stop(self) -> None:
        """Fail-Safe-Halt (Stopp-Kategorie 0): SPERREN hält die Rampe an und schaltet alle Ausgänge
        ab. Der Arm wird kraftlos und kann absinken; Fahrbefehle lehnt die Firmware bis FREIGABE ab."""
        self._estop_active = True
        if not self._connected:
            return
        try:
            self._send("SPERREN")
        except Exception:
            pass
        self._pulse = [None] * ANZAHL_ACHSEN
        self._rechts_von_unten = False
        self._dreh_von_unten = False

    def reset_emergency_stop(self) -> None:
        """Hebt den E-Stop bewusst wieder auf: FREIGABE fährt die Startstellung an (Anlauf)."""
        if not self._connected:
            return
        if self._zustand().zustand == GESPERRT:
            self._freigabe()
        self._estop_active = False

    # -----------------------------------------------------------------------
    # Bewegung: Einzelachsen nacheinander, Zustand abfragen bis HALT ZIEL
    # -----------------------------------------------------------------------
    def _tempo(self, speed: float) -> float:
        s = self.cfg.safety
        tempo = max(0.05, min(1.0, float(speed))) * s.tempo_max_us_je_s
        return max(s.tempo_min_us_je_s, min(s.tempo_max_us_je_s, tempo))

    def _fahre_achse(self, achse: int, ziel_us: float, tempo: float) -> bool:
        """Eine PULS-Fahrt; True nur bei `HALT ZIEL`. Hält bei Zeitüberschreitung mit STOPP an."""
        start = self._pulse[achse]
        try:
            antwort = self._send(f"PULS {achse} {ziel_us:.0f} {tempo:.0f}")
            if antwort != "OK":
                self.letzter_fehler = f"PULS {achse} {ziel_us:.0f}: {antwort}"
                return False
            unten, oben = self._grenzen[achse]
            weg = abs(ziel_us - start) if start is not None else (oben - unten)
            frist = weg / tempo + self.cfg.firmware.fahrt_reserve_s
            gewartet = 0.0
            if achse == ACHSE_RECHTS:
                self._rechts_von_unten = False  # gilt erst wieder, wenn die Fahrt steigend am Ziel ist
            if achse == ACHSE_DREH:
                self._dreh_von_unten = False
            while True:
                self._transport.sleep(self.cfg.firmware.zustand_abfrage_s)
                gewartet += self.cfg.firmware.zustand_abfrage_s
                z = self._zustand()
                if z.zustand != FAHRT:
                    if z.halt == "ZIEL":
                        if achse == ACHSE_RECHTS:
                            self._rechts_von_unten = start is not None and ziel_us > start + 0.5
                        if achse == ACHSE_DREH:
                            self._dreh_von_unten = start is not None and ziel_us > start + 0.5
                        return True
                    self.letzter_fehler = f"PULS {achse} {ziel_us:.0f}: Fahrt endete mit HALT {z.halt} ({z.zustand})"
                    return False
                if gewartet > frist:
                    self._send("STOPP")
                    self._zustand()
                    self.letzter_fehler = f"PULS {achse} {ziel_us:.0f}: Fahrt länger als {frist:.1f} s, gestoppt"
                    return False
        except (TimeoutError, OSError, RuntimeError) as exc:
            self.letzter_fehler = f"PULS {achse} {ziel_us:.0f}: {exc}"
            try:
                self._send("STOPP")
            except Exception:
                pass
            return False

    def _plane(self, ziel: dict[int, float]) -> list[tuple[int, float]]:
        """Reihenfolge der Einzelfahrten (siehe Modulkopf); lässt Fahrten ohne Weg weg."""
        aktuell = list(self._pulse)
        schritte: list[tuple[int, float]] = []

        def _dazu(achse: int, us: float) -> None:
            if aktuell[achse] is None or abs(us - aktuell[achse]) >= 0.5:  # type: ignore[operator]
                schritte.append((achse, us))
                aktuell[achse] = us

        links_alt = aktuell[ACHSE_LINKS]
        hebt = ACHSE_LINKS in ziel and (links_alt is None or ziel[ACHSE_LINKS] > links_alt + 0.5)
        if hebt:
            z1 = ziel[ACHSE_LINKS]
            ueber = min(z1 + self.cfg.safety.ueberschwingen_links_us, self._grenzen[ACHSE_LINKS][1])
            if ueber > z1:
                _dazu(ACHSE_LINKS, ueber)
            _dazu(ACHSE_LINKS, z1)
        rechts_alt = aktuell[ACHSE_RECHTS]
        dreh_alt = aktuell[ACHSE_DREH]
        zieht_ein = ACHSE_RECHTS in ziel and rechts_alt is not None and ziel[ACHSE_RECHTS] < rechts_alt
        reihenfolge = (ACHSE_RECHTS, ACHSE_DREH) if zieht_ein else (ACHSE_DREH, ACHSE_RECHTS)
        for achse in reihenfolge:
            if achse not in ziel:
                continue
            if achse == ACHSE_RECHTS:
                # Achse 2 immer von unten: kleineres Ziel oder unbekannte Richtung -> erst darunter
                z2 = ziel[ACHSE_RECHTS]
                von_unten_noetig = (rechts_alt is None or z2 < rechts_alt - 0.5
                                    or (abs(z2 - rechts_alt) < 0.5 and not self._rechts_von_unten))
                if von_unten_noetig:
                    unter = max(z2 - self.cfg.safety.ueberschwingen_rechts_us, self._grenzen[ACHSE_RECHTS][0])
                    if unter < z2 - 0.5:
                        _dazu(ACHSE_RECHTS, unter)
            if achse == ACHSE_DREH:
                # Achse 0 ebenso von unten (Umkehrspanne 1,1°, seit 2026-12-13)
                z0 = ziel[ACHSE_DREH]
                von_unten_noetig = (dreh_alt is None or z0 < dreh_alt - 0.5
                                    or (abs(z0 - dreh_alt) < 0.5 and not self._dreh_von_unten))
                if von_unten_noetig:
                    unter = max(z0 - self.cfg.safety.ueberschwingen_dreh_us, self._grenzen[ACHSE_DREH][0])
                    if unter < z0 - 0.5:
                        _dazu(ACHSE_DREH, unter)
            _dazu(achse, ziel[achse])
        if ACHSE_LINKS in ziel and not hebt:
            _dazu(ACHSE_LINKS, ziel[ACHSE_LINKS])
        if ACHSE_GREIFER in ziel:
            _dazu(ACHSE_GREIFER, ziel[ACHSE_GREIFER])
        return schritte

    def _pruefe_plan(self, schritte: list[tuple[int, float]]) -> str:
        """Endanschläge je Fahrt (ANF-FW-03: ablehnen, nicht kürzen) und Tischgrenze für alle
        Zwischenstellungen der Armachsen; "" wenn alles passt."""
        aktuell = list(self._pulse)
        z_min = self.cfg.safety.z_min_mm
        for achse, us in schritte:
            unten, oben = self._grenzen[achse]
            if not unten <= us <= oben:
                return f"PULS {achse} {us:.0f} außerhalb {unten:.0f} bis {oben:.0f} µs"
            start = aktuell[achse]
            aktuell[achse] = us
            if achse == ACHSE_GREIFER or start is None or any(p is None for p in aktuell[:3]):
                continue
            for k in range(1, 6):
                probe = list(aktuell)
                probe[achse] = start + (us - start) * k / 5
                ort = self.kin.vorwaerts(Pulse(probe[0], probe[1], probe[2]))  # type: ignore[arg-type]
                if ort is not None and ort.z_mm < z_min - 1e-6:
                    return f"PULS {achse} {us:.0f}: Greifpunkt käme auf z = {ort.z_mm:.1f} mm < z_min {z_min:.1f} mm"
        return ""

    def _fahre_plan(self, ziel: dict[int, float], speed: float) -> bool:
        if not self._connected or self._estop_active:
            self.letzter_fehler = "nicht verbunden" if not self._connected else "E-Stop aktiv"
            return False
        schritte = self._plane(ziel)
        grund = self._pruefe_plan(schritte)
        if grund:
            self.letzter_fehler = grund
            return False
        tempo = self._tempo(speed)
        for achse, us in schritte:
            if not self._fahre_achse(achse, us, tempo):
                return False
        return True

    def move_pulses(
        self,
        dreh_us: Optional[float] = None,
        links_us: Optional[float] = None,
        rechts_us: Optional[float] = None,
        greifer_us: Optional[float] = None,
        speed: float = 0.5,
    ) -> bool:
        """Fährt angelernte Stellen direkt in µs an (z. B. G1 = 1545, 500, 2180)."""
        ziel = {a: float(u) for a, u in enumerate((dreh_us, links_us, rechts_us, greifer_us)) if u is not None}
        return self._fahre_plan(ziel, speed)

    # -----------------------------------------------------------------------
    # RobotArmBase-Methoden
    # -----------------------------------------------------------------------
    def inverse_kinematics_us(self, x: float, y: float, z: float) -> Optional[Pulse]:
        """Pulsbreiten der Achsen 0..2 für einen Greifpunkt; None, wenn nicht erreichbar."""
        fehler, pulse = self.kin.rueckwaerts(Ort(x, y, z))
        if fehler != KinematikFehler.OK or pulse is None:
            return None
        for achse, us in enumerate((pulse.dreh_us, pulse.links_us, pulse.rechts_us)):
            unten, oben = self._grenzen[achse]
            if not unten <= us <= oben:
                return None
        return pulse

    def forward_kinematics_mm(self, pulse: Pulse) -> Optional[tuple[float, float, float]]:
        ort = self.kin.vorwaerts(pulse)
        return None if ort is None else (ort.x_mm, ort.y_mm, ort.z_mm)

    def is_reachable(self, x: float, y: float, z: float) -> bool:
        saf = self.cfg.safety
        if not (
            saf.x_min_mm <= x <= saf.x_max_mm
            and saf.y_min_mm <= y <= saf.y_max_mm
            and saf.z_min_mm <= z <= saf.z_max_mm
        ):
            return False
        return self.inverse_kinematics_us(x, y, z) is not None

    def move_to(self, x: float, y: float, z: float, speed: float = 0.5) -> bool:
        if not self.is_reachable(x, y, z):
            self.letzter_fehler = f"({x:.1f} | {y:.1f} | {z:.1f}) mm nicht erreichbar"
            return False
        pulse = self.inverse_kinematics_us(x, y, z)
        assert pulse is not None
        return self.move_pulses(pulse.dreh_us, pulse.links_us, pulse.rechts_us, speed=speed)

    def move_joints(self, angles_deg: Sequence[float], speed: float = 0.5) -> bool:
        """Gelenkwinkel (dreh, alpha, beta[, Greifer-Nennwinkel]) in Grad anfahren."""
        if len(angles_deg) not in (3, 4):
            return False
        fehler, pulse = self.kin.pulse(Gelenke(float(angles_deg[0]), float(angles_deg[1]), float(angles_deg[2])))
        if fehler != KinematikFehler.OK or pulse is None:
            self.letzter_fehler = fehler.value
            return False
        greifer = puls_aus_nennwinkel(float(angles_deg[3])) if len(angles_deg) == 4 else None
        return self.move_pulses(pulse.dreh_us, pulse.links_us, pulse.rechts_us, greifer, speed=speed)

    def set_gripper(self, open_ratio: float) -> None:
        """open_ratio 0,0 = gegriffen (1235 µs) .. 1,0 = offen zum Anfahren (1450 µs), ANF-SW-04."""
        if not self._connected or self._estop_active:
            return
        ratio = max(0.0, min(1.0, float(open_ratio)))
        us = self.cfg.gripper_closed_us + ratio * (self.cfg.gripper_open_us - self.cfg.gripper_closed_us)
        if not self._fahre_plan({ACHSE_GREIFER: us}, self.cfg.safety.default_speed):
            raise RuntimeError(f"Greifer nicht gefahren: {self.letzter_fehler}")

    def home(self) -> None:
        """Ruhestellung: Achse 0, 2 und 3 auf 1500 µs, Achse 1 von oben auf 1400 µs."""
        self._fahre_plan({a.achse: a.home_us for a in self._achsen}, self.cfg.safety.default_speed)

    def _greifer_ratio(self, us: Optional[float]) -> Optional[float]:
        if us is None:
            return None
        span = self.cfg.gripper_open_us - self.cfg.gripper_closed_us
        return max(0.0, min(1.0, (us - self.cfg.gripper_closed_us) / span)) if abs(span) > 1e-6 else 0.0

    def get_state(self) -> Optional[ArmState]:
        """Kommandierter Zustand (Open-Loop: Last & Temperatur sind None nach ANF-SW-05)."""
        if not self._connected:
            return None
        p = self._pulse
        winkel: tuple[float, ...] = (math.nan,) * ANZAHL_ACHSEN
        tcp: Optional[tuple[float, float, float]] = None
        if all(x is not None for x in p[:3]):
            pulse = Pulse(p[0], p[1], p[2])  # type: ignore[arg-type]
            g = self.kin.gelenke(pulse)
            if g is not None:
                greifer = nennwinkel_aus_puls(p[3]) if p[3] is not None else math.nan
                winkel = (g.dreh_grad, g.alpha_grad, g.beta_grad, greifer)
                tcp = self.forward_kinematics_mm(pulse)
        return ArmState(
            joint_angles_deg=winkel,
            tcp_xyz_mm=tcp,
            gripper_open_ratio=self._greifer_ratio(p[3]),
            joint_loads=None,
            temperatures_c=None,
        )
