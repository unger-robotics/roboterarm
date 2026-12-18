"""Treiber-Grundgerüst für den 6-DOF SO(101) Follower-Arm (Feetech STS3215 / Waveshare ST3215).

Implementiert `drivers.base.RobotArmBase` (ANF-SW-01, ANF-SW-02, ANF-SW-05, ANF-SW-06)
und überträgt gezielt die Ergebnisse aus den ausgewerteten Abschlussarbeiten:
  1. **Schutzlimit vor Torque Enable (Kramp 2024):**
     Bei `connect()` werden zuerst `TORQUE_ENABLE = 0`, optional EEPROM-Parameter
     (`RETURN_DELAY_TIME = 0`, `RESPONSE_STATUS_LEVEL = 0`, `MAX_TEMP_LIMIT`),
     danach das Laufzeit-Drehmomentlimit (`TORQUE_LIMIT`, insb. niedrig am Greifer)
     und `ACCELERATION` gesetzt – erst ganz zum Schluss folgt `TORQUE_ENABLE = 1`
     sowie eine kurze Einschwingpause (`post_init_delay_s`).
  2. **Kompakter 6-Byte-Block-Read (Kramp 2024):**
     `get_state()` liest Position (56–57), Geschwindigkeit (58–59) und Last (60–61)
     in einem einzigen zusammenhängenden Lesezyklus (per Sync-Read oder Einzel-Block-Read).
  3. **Peephole-Temperaturabfrage (Thiele 2014):**
     Langsam veränderliche Größen (Spannung Addr 62, Temperatur Addr 63) werden nicht
     bei jedem Takt für alle 6 Servos gepollt, sondern reihum für genau **ein** Servo
     pro Zyklus (Round-Robin) gelesen und im Cache vorgehalten.
  4. **Fail-Safe & deterministische Schutzschicht (`Safety.docx` / FMEA F2–F4):**
     Prüfung aller kartesischen Ziele und Gelenkwinkel gegen Soft-Limits & z_min,
     automatischer `emergency_stop()` bei Übertemperatur oder dauerhafter Überlast,
     sowie lokales Telemetrie-Logging (`Deployment_und_Betrieb.docx`).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from datetime import datetime
import math
from pathlib import Path
import struct
import time
from typing import Any, Optional, Protocol, Sequence

from drivers.base import ArmState, RobotArmBase


# ---------------------------------------------------------------------------
# 1. Feetech STS3215 / Waveshare ST3215 Registerkarte & Protokollkonstanten
# ---------------------------------------------------------------------------
class STSReg:
    """Auszug der offiziellen Feetech-STS3215-Registeradressen (Little Endian)."""

    # EEPROM (nur schreibbar bei TORQUE_ENABLE = 0 und LOCK = 0)
    ID = 5                        # 1 Byte
    BAUD_RATE = 6                 # 1 Byte (0 = 1_000_000 Baud)
    RETURN_DELAY_TIME = 7         # 1 Byte (Einheit: 2 us; 0 = minimal)
    RESPONSE_STATUS_LEVEL = 8     # 1 Byte (0 = Antwort nur auf PING/READ; 1 = alle)
    MIN_ANGLE_LIMIT = 9           # 2 Byte (0..4095)
    MAX_ANGLE_LIMIT = 11          # 2 Byte (0..4095)
    MAX_TEMP_LIMIT = 13           # 1 Byte (°C)
    MAX_TORQUE_LIMIT = 16         # 2 Byte (0..1000 = 0..100,0 %)
    OPERATING_MODE = 33           # 1 Byte (0 = Position Servo Mode)

    # SRAM – Sollwerte & Schutzlimits (Laufzeit)
    TORQUE_ENABLE = 40            # 1 Byte (0 = aus, 1 = an)
    ACCELERATION = 41             # 1 Byte (0..254, Einheit: 100 Ticks/s^2)
    GOAL_POSITION = 42            # 2 Byte (0..4095)
    GOAL_TIME = 44                # 2 Byte (ms)
    GOAL_SPEED = 46               # 2 Byte (Ticks/s)
    TORQUE_LIMIT = 48             # 2 Byte (0..1000 = 0..100,0 %) -> VOR Torque Enable setzen!
    LOCK = 55                     # 1 Byte (0 = EEPROM offen, 1 = EEPROM gesperrt)

    # SRAM – Zusammenhängender Telemetrie-Block (ideal für 6-Byte-Block-Read!)
    PRESENT_POSITION = 56         # 2 Byte (0..4095)
    PRESENT_SPEED = 58            # 2 Byte (Sign-Magnitude, Bit 15 = Richtung)
    PRESENT_LOAD = 60             # 2 Byte (Sign-Magnitude, Bit 10 = Richtung, 0..1000)
    # Peephole-Feld (langsame Größen: Spannung + Temperatur = 2 Byte ab Addr 62)
    PRESENT_VOLTAGE = 62          # 1 Byte (Einheit: 0,1 V)
    PRESENT_TEMPERATURE = 63      # 1 Byte (Einheit: °C)
    MOVING = 66                   # 1 Byte


class STSInst:
    """Feetech-STS-Befehlscodes (kompatibel zu Dynamixel-1.0-Rahmenformat)."""

    PING = 0x01
    READ = 0x02
    WRITE = 0x03
    SYNC_READ = 0x82
    SYNC_WRITE = 0x83
    BROADCAST_ID = 0xFE


TICKS_PER_REV = 4096
DEG_PER_TICK = 360.0 / TICKS_PER_REV  # ~0,08789 °/Tick


# ---------------------------------------------------------------------------
# 2. Konfigurations-Datenklassen (aus config/so101_follower.yaml)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ServoConfig:
    servo_id: int
    name: str
    zero_tick: int = 2048
    direction: int = 1
    min_deg: float = -100.0
    max_deg: float = 100.0
    home_deg: float = 0.0
    torque_limit_pct: float = 60.0
    max_temp_c: int = 65
    acceleration: int = 25

    def deg_to_tick(self, angle_deg: float) -> int:
        clamped = max(self.min_deg, min(self.max_deg, angle_deg))
        tick = int(round(self.zero_tick + self.direction * (clamped / DEG_PER_TICK)))
        return max(0, min(TICKS_PER_REV - 1, tick))

    def tick_to_deg(self, tick: int) -> float:
        return self.direction * (tick - self.zero_tick) * DEG_PER_TICK


@dataclass(frozen=True)
class SO101KinematicsConfig:
    base_height_mm: float = 100.0
    shoulder_offset_r_mm: float = 30.0
    upper_arm_mm: float = 115.0
    forearm_mm: float = 135.0
    wrist_to_tcp_mm: float = 95.0
    default_pitch_deg: float = -90.0
    default_wrist_roll_deg: float = 0.0


@dataclass(frozen=True)
class SO101SafetyConfig:
    z_min_mm: float = 5.0
    z_max_mm: float = 280.0
    x_min_mm: float = -240.0
    x_max_mm: float = 240.0
    y_min_mm: float = 50.0
    y_max_mm: float = 320.0
    max_speed_ticks_s: int = 1200
    min_speed_ticks_s: int = 120
    default_speed: float = 0.5
    ramp_steps_per_move: int = 1
    watchdog_timeout_s: float = 1.5


@dataclass(frozen=True)
class SO101BusConfig:
    port: str = "/dev/cu.usbserial_SO101"
    baudrate: int = 1_000_000
    timeout_s: float = 0.02
    return_delay_time_2us: int = 0
    response_status_level: int = 0
    write_eeprom_on_connect: bool = False
    use_sync_write: bool = True
    use_sync_read: bool = True
    post_init_delay_s: float = 0.05
    simulated_bus: bool = False


@dataclass(frozen=True)
class SO101TelemetryConfig:
    block_read_start_addr: int = STSReg.PRESENT_POSITION
    block_read_length: int = 6
    peephole_enabled: bool = True
    peephole_period_cycles: int = 1
    overtemp_shutdown_c: float = 65.0
    overload_warning_pct: float = 80.0
    overload_shutdown_pct: float = 95.0
    log_csv_path: Optional[str] = None


@dataclass(frozen=True)
class SO101Config:
    arm_name: str = "SO101_Follower_6DOF"
    bus: SO101BusConfig = field(default_factory=SO101BusConfig)
    telemetry: SO101TelemetryConfig = field(default_factory=SO101TelemetryConfig)
    kinematics: SO101KinematicsConfig = field(default_factory=SO101KinematicsConfig)
    safety: SO101SafetyConfig = field(default_factory=SO101SafetyConfig)
    gripper_servo_id: int = 6
    gripper_closed_deg: float = 6.0
    gripper_open_deg: float = 72.0
    gripper_max_load_pct: float = 45.0
    servos: tuple[ServoConfig, ...] = (
        ServoConfig(1, "shoulder_pan", min_deg=-110.0, max_deg=110.0, home_deg=0.0, torque_limit_pct=60.0),
        ServoConfig(2, "shoulder_lift", min_deg=-95.0, max_deg=95.0, home_deg=15.0, torque_limit_pct=70.0),
        ServoConfig(3, "elbow_flex", min_deg=-15.0, max_deg=145.0, home_deg=95.0, torque_limit_pct=65.0),
        ServoConfig(4, "wrist_flex", min_deg=-110.0, max_deg=110.0, home_deg=-20.0, torque_limit_pct=55.0),
        ServoConfig(5, "wrist_roll", min_deg=-150.0, max_deg=150.0, home_deg=0.0, torque_limit_pct=50.0),
        ServoConfig(6, "gripper", min_deg=-10.0, max_deg=95.0, home_deg=65.0, torque_limit_pct=35.0, max_temp_c=60),
    )

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> "SO101Config":
        """Lädt `config/so101_follower.yaml` (benötigt `pyyaml`: `pip install pyyaml`)."""
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "PyYAML ist nicht installiert. Bitte `pip install pyyaml` ausführen."
            ) from exc

        data: dict[str, Any] = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8")) or {}
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SO101Config":
        arm_sec = data.get("arm", {})
        bus_sec = data.get("bus", {})
        tel_sec = data.get("telemetry", {})
        kin_sec = data.get("kinematics", {})
        saf_sec = data.get("safety", {})
        grp_sec = data.get("gripper", {})
        srv_raw = data.get("servos", [])

        servos = tuple(
            ServoConfig(
                servo_id=int(s["id"]),
                name=str(s["name"]),
                zero_tick=int(s.get("zero_tick", 2048)),
                direction=int(s.get("direction", 1)),
                min_deg=float(s.get("min_deg", -100.0)),
                max_deg=float(s.get("max_deg", 100.0)),
                home_deg=float(s.get("home_deg", 0.0)),
                torque_limit_pct=float(s.get("torque_limit_pct", 60.0)),
                max_temp_c=int(s.get("max_temp_c", 65)),
                acceleration=int(s.get("acceleration", 25)),
            )
            for s in srv_raw
        ) or cls.servos

        return cls(
            arm_name=str(arm_sec.get("name", "SO101_Follower_6DOF")),
            bus=SO101BusConfig(**{k: bus_sec[k] for k in SO101BusConfig.__dataclass_fields__ if k in bus_sec}),
            telemetry=SO101TelemetryConfig(
                **{k: tel_sec[k] for k in SO101TelemetryConfig.__dataclass_fields__ if k in tel_sec}
            ),
            kinematics=SO101KinematicsConfig(
                **{k: kin_sec[k] for k in SO101KinematicsConfig.__dataclass_fields__ if k in kin_sec}
            ),
            safety=SO101SafetyConfig(
                **{k: saf_sec[k] for k in SO101SafetyConfig.__dataclass_fields__ if k in saf_sec}
            ),
            gripper_servo_id=int(grp_sec.get("servo_id", 6)),
            gripper_closed_deg=float(grp_sec.get("closed_deg", 6.0)),
            gripper_open_deg=float(grp_sec.get("open_deg", 72.0)),
            gripper_max_load_pct=float(grp_sec.get("max_grip_load_pct", 45.0)),
            servos=servos,
        )


# ---------------------------------------------------------------------------
# 3. Halbduplex-Bus-Transport (echter pyserial-STS-Bus + SIL-Simulator)
# ---------------------------------------------------------------------------
class FeetechBusTransport(Protocol):
    """Abstrakter Bus-Transport (entkoppelt Protokoll-Logik von pyserial für SIL-Tests)."""

    def open(self) -> None: ...
    def close(self) -> None: ...
    def ping(self, servo_id: int) -> bool: ...
    def write_bytes(self, servo_id: int, start_addr: int, data: bytes) -> None: ...
    def read_bytes(self, servo_id: int, start_addr: int, length: int) -> bytes: ...
    def sync_write(self, start_addr: int, payload_per_id: dict[int, bytes]) -> None: ...
    def sync_read(self, servo_ids: Sequence[int], start_addr: int, length: int) -> dict[int, bytes]: ...


def sts_checksum(body: bytes) -> int:
    """Feetech-STS-Prüfsumme: ~(ID + LEN + INST + PARAMS) & 0xFF."""
    return (~sum(body)) & 0xFF


def build_sts_packet(servo_id: int, instruction: int, params: bytes = b"") -> bytes:
    """Erstellt ein vollständiges STS-Instruktionspaket (0xFF 0xFF ID LEN INST ... CHK)."""
    length = len(params) + 2
    body = bytes([servo_id, length, instruction]) + params
    return bytes([0xFF, 0xFF]) + body + bytes([sts_checksum(body)])


class SerialST3215Bus:
    """Direkter, leicht nachvollziehbarer Feetech-STS3215-Treiber über `pyserial`.

    Bewusst ohne schwere Fremd-Frameworks implementiert, sodass jede Zeile des
    Bus-Protokolls für das Kolloquium (Praktikum 1) erklärbar bleibt.
    """

    def __init__(self, port: str, baudrate: int = 1_000_000, timeout_s: float = 0.02):
        self.port = port
        self.baudrate = baudrate
        self.timeout_s = timeout_s
        self._ser: Any = None

    def open(self) -> None:
        try:
            import serial  # type: ignore[import-untyped]
        except ImportError as exc:
            raise ImportError(
                "pyserial ist nicht installiert. Bitte `pip install pyserial` ausführen."
            ) from exc

        self._ser = serial.Serial(
            port=self.port,
            baudrate=self.baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=self.timeout_s,
        )
        self._ser.reset_input_buffer()
        self._ser.reset_output_buffer()

    def close(self) -> None:
        if self._ser is not None and self._ser.is_open:
            self._ser.close()
        self._ser = None

    def _read_status_packet(self, expected_id: int) -> bytes:
        """Liest genau ein Status-Paket und prüft Header, ID und Checksumme."""
        assert self._ser is not None, "Serielle Verbindung ist nicht geöffnet."
        header = self._ser.read(4)
        if len(header) < 4 or header[0] != 0xFF or header[1] != 0xFF:
            raise TimeoutError(f"Kein gültiger STS-Header von Servo ID {expected_id}: {header!r}")
        rx_id, length = header[2], header[3]
        rest = self._ser.read(length)
        if len(rest) < length:
            raise TimeoutError(f"Unvollständige STS-Antwort von Servo ID {expected_id}.")
        error_byte = rest[0]
        params = rest[1:-1]
        chk = rest[-1]
        calc_chk = sts_checksum(bytes([rx_id, length, error_byte]) + params)
        if chk != calc_chk:
            raise ValueError(f"Checksum-Fehler bei Servo ID {rx_id}: erwartet {calc_chk:#x}, erhalten {chk:#x}")
        if rx_id != expected_id:
            raise ValueError(f"Unerwartete Servo-ID in Antwort: erwartet {expected_id}, erhalten {rx_id}")
        if error_byte != 0:
            raise RuntimeError(f"Servo ID {rx_id} meldet Hardware-Fehlerbyte {error_byte:#04x}")
        return params

    def ping(self, servo_id: int) -> bool:
        assert self._ser is not None
        self._ser.reset_input_buffer()
        self._ser.write(build_sts_packet(servo_id, STSInst.PING))
        try:
            self._read_status_packet(servo_id)
            return True
        except (TimeoutError, ValueError, RuntimeError):
            return False

    def write_bytes(self, servo_id: int, start_addr: int, data: bytes) -> None:
        assert self._ser is not None
        pkt = build_sts_packet(servo_id, STSInst.WRITE, bytes([start_addr]) + data)
        self._ser.write(pkt)
        # Bei RESPONSE_STATUS_LEVEL == 0 sendet das Servo bewusst kein ACK -> kein Warten nötig!

    def read_bytes(self, servo_id: int, start_addr: int, length: int) -> bytes:
        assert self._ser is not None
        self._ser.reset_input_buffer()
        pkt = build_sts_packet(servo_id, STSInst.READ, bytes([start_addr, length]))
        self._ser.write(pkt)
        params = self._read_status_packet(servo_id)
        if len(params) != length:
            raise ValueError(f"Erwartet {length} Byte von ID {servo_id}, erhalten {len(params)}")
        return params

    def sync_write(self, start_addr: int, payload_per_id: dict[int, bytes]) -> None:
        """Schreibt identisch lange Datenblöcke in einem einzigen Broadcast-Paket an alle Servos."""
        assert self._ser is not None
        if not payload_per_id:
            return
        data_len = len(next(iter(payload_per_id.values())))
        buf = bytearray([start_addr, data_len])
        for sid, payload in payload_per_id.items():
            if len(payload) != data_len:
                raise ValueError("Alle Payloads bei sync_write müssen identisch lang sein.")
            buf.append(sid)
            buf.extend(payload)
        pkt = build_sts_packet(STSInst.BROADCAST_ID, STSInst.SYNC_WRITE, bytes(buf))
        self._ser.write(pkt)

    def sync_read(self, servo_ids: Sequence[int], start_addr: int, length: int) -> dict[int, bytes]:
        """Liest einen zusammenhängenden Registerblock über alle Servos per SYNC_READ (0x82)."""
        assert self._ser is not None
        self._ser.reset_input_buffer()
        params = bytes([start_addr, length]) + bytes(servo_ids)
        pkt = build_sts_packet(STSInst.BROADCAST_ID, STSInst.SYNC_READ, params)
        self._ser.write(pkt)
        result: dict[int, bytes] = {}
        for sid in servo_ids:
            data = self._read_status_packet(sid)
            if len(data) != length:
                raise ValueError(f"Sync-Read Länge ungültig für ID {sid}: {len(data)} != {length}")
            result[sid] = data
        return result


class SimulatedST3215Bus:
    """In-Memory-Simulator eines 6-Servo-STS3215-Busses für Unit- und SIL-Tests.

    Protokolliert jede Register-Schreiboperation (`write_history`), sodass Unit-Tests
    formal prüfen können, dass `TORQUE_LIMIT` strikt VOR `TORQUE_ENABLE = 1` gesetzt wird
    und dass Peephole-Abfragen tatsächlich nur 1 Servo pro Zyklus adressieren.
    """

    def __init__(self, servo_ids: Sequence[int] = (1, 2, 3, 4, 5, 6)):
        self.is_open = False
        self.regs: dict[int, bytearray] = {sid: bytearray(80) for sid in servo_ids}
        self.write_history: list[tuple[int, int, bytes]] = []
        self.read_history: list[tuple[int, int, int]] = []
        for sid, mem in self.regs.items():
            mem[STSReg.ID] = sid
            mem[STSReg.LOCK] = 1
            mem[STSReg.MAX_TEMP_LIMIT] = 65
            mem[STSReg.PRESENT_VOLTAGE] = 120          # 12,0 V
            mem[STSReg.PRESENT_TEMPERATURE] = 28 + sid # 29..34 °C
            struct.pack_into("<H", mem, STSReg.PRESENT_POSITION, 2048)
            struct.pack_into("<H", mem, STSReg.TORQUE_LIMIT, 1000)

    def open(self) -> None:
        self.is_open = True

    def close(self) -> None:
        self.is_open = False

    def ping(self, servo_id: int) -> bool:
        return self.is_open and servo_id in self.regs

    def write_bytes(self, servo_id: int, start_addr: int, data: bytes) -> None:
        if not self.is_open:
            raise RuntimeError("Bus nicht geöffnet.")
        self.write_history.append((servo_id, start_addr, bytes(data)))
        target_ids = list(self.regs.keys()) if servo_id == STSInst.BROADCAST_ID else [servo_id]
        for sid in target_ids:
            mem = self.regs[sid]
            mem[start_addr : start_addr + len(data)] = data
            if start_addr <= STSReg.GOAL_POSITION < start_addr + len(data) and mem[STSReg.TORQUE_ENABLE] == 1:
                off = STSReg.GOAL_POSITION - start_addr
                if off + 2 <= len(data):
                    goal_tick = struct.unpack_from("<H", data, off)[0]
                    struct.pack_into("<H", mem, STSReg.PRESENT_POSITION, goal_tick)
                    load_raw = min(350, abs(goal_tick - 2048) // 4 + 40)
                    struct.pack_into("<H", mem, STSReg.PRESENT_LOAD, load_raw)

    def read_bytes(self, servo_id: int, start_addr: int, length: int) -> bytes:
        if not self.is_open:
            raise RuntimeError("Bus nicht geöffnet.")
        self.read_history.append((servo_id, start_addr, length))
        mem = self.regs[servo_id]
        return bytes(mem[start_addr : start_addr + length])

    def sync_write(self, start_addr: int, payload_per_id: dict[int, bytes]) -> None:
        for sid, payload in payload_per_id.items():
            self.write_bytes(sid, start_addr, payload)

    def sync_read(self, servo_ids: Sequence[int], start_addr: int, length: int) -> dict[int, bytes]:
        return {sid: self.read_bytes(sid, start_addr, length) for sid in servo_ids}


# ---------------------------------------------------------------------------
# 4. Dekodierung der STS3215 Sign-Magnitude-Telemetrie
# ---------------------------------------------------------------------------
def decode_sts_sign_magnitude(raw_u16: int, sign_bit: int) -> int:
    """Dekodiert Feetech Sign-Magnitude-Werte (Speed: Bit 15, Load: Bit 10)."""
    mask = (1 << sign_bit) - 1
    mag = raw_u16 & mask
    return -mag if (raw_u16 & (1 << sign_bit)) else mag


def unpack_fast_block(raw6: bytes) -> tuple[int, int, float]:
    """Entpackt den 6-Byte-Block ab Addr 56 -> `(pos_tick, speed_ticks_s, load_pct)`."""
    if len(raw6) != 6:
        raise ValueError(f"Block-Read erwartet exakt 6 Byte, erhalten: {len(raw6)}")
    pos_tick, speed_raw, load_raw = struct.unpack("<HHH", raw6)
    speed = decode_sts_sign_magnitude(speed_raw, sign_bit=15)
    load_signed = decode_sts_sign_magnitude(load_raw, sign_bit=10)
    load_pct = (load_signed / 1000.0) * 100.0
    return pos_tick, speed, load_pct


# ---------------------------------------------------------------------------
# 5. Hauptklasse: SO101FollowerArm(RobotArmBase)
# ---------------------------------------------------------------------------
class SO101FollowerArm(RobotArmBase):
    """Stufe-1-Treiber für den 6-DOF SO(101) Follower-Arm nach `RobotArmBase`."""

    def __init__(
        self,
        config: SO101Config,
        transport: Optional[FeetechBusTransport] = None,
    ):
        self.cfg = config
        self._servo_by_id = {s.servo_id: s for s in self.cfg.servos}
        self._servo_order = tuple(self.cfg.servos)

        if transport is not None:
            self._bus: FeetechBusTransport = transport
        elif self.cfg.bus.simulated_bus:
            self._bus = SimulatedST3215Bus([s.servo_id for s in self._servo_order])
        else:
            self._bus = SerialST3215Bus(
                port=self.cfg.bus.port,
                baudrate=self.cfg.bus.baudrate,
                timeout_s=self.cfg.bus.timeout_s,
            )

        self._connected = False
        self._estop_active = False
        self._last_angles_deg: list[float] = [s.home_deg for s in self._servo_order]
        self._last_gripper_ratio: float = 1.0

        # Peephole-Cache (Thiele 2014): speichert letzte Temperatur & Spannung pro Servo-ID
        self._peephole_cycle = 0
        self._peephole_servo_idx = 0
        self._temp_cache_c: dict[int, Optional[float]] = {s.servo_id: None for s in self._servo_order}
        self._voltage_cache_v: dict[int, Optional[float]] = {s.servo_id: None for s in self._servo_order}

        # Latenz-Statistik (Kramp 2024: Histogramm / M4)
        self.last_read_cycle_ms: float = 0.0
        self.read_latencies_ms: list[float] = []

    @classmethod
    def from_yaml(cls, yaml_path: str | Path) -> "SO101FollowerArm":
        """Factory-Methode für `experiments/workspace_heatmap.py`."""
        return cls(SO101Config.from_yaml(yaml_path))

    @property
    def name(self) -> str:
        return self.cfg.arm_name

    @property
    def has_feedback(self) -> bool:
        return True

    # -----------------------------------------------------------------------
    # Verbindung & Sichere Initialisierungsreihenfolge (Kramp 2024)
    # -----------------------------------------------------------------------
    def connect(self) -> None:
        """Öffnet den Bus und initialisiert alle 6 Servos in sicherer Reihenfolge:
        1. Ping-Check aller IDs
        2. TORQUE_ENABLE = 0 (sicherer Ruhezustand)
        3. Optional EEPROM-Optimierung (Return Delay = 0, Status Return Level = 0, Max Temp)
        4. Laufzeit-Schutzlimit TORQUE_LIMIT (Addr 48) + ACCELERATION (Addr 41) setzen
        5. Erst DANACH TORQUE_ENABLE = 1 aktivieren
        6. Einschwingpause (`post_init_delay_s`) + initiales Peephole-Befüllen
        """
        self._bus.open()
        self._connected = True
        self._estop_active = False

        missing = [s.servo_id for s in self._servo_order if not self._bus.ping(s.servo_id)]
        if missing:
            self._bus.close()
            self._connected = False
            raise ConnectionError(f"Folgende SO(101)-Servos antworten nicht auf PING: {missing}")

        # Schritt 2: Drehmoment garantiert deaktivieren vor jeglicher Konfiguration
        for s in self._servo_order:
            self._bus.write_bytes(s.servo_id, STSReg.TORQUE_ENABLE, bytes([0]))

        # Schritt 3 (optional bei Erstinbetriebnahme): EEPROM optimieren
        if self.cfg.bus.write_eeprom_on_connect:
            for s in self._servo_order:
                self._bus.write_bytes(s.servo_id, STSReg.LOCK, bytes([0]))
                self._bus.write_bytes(
                    s.servo_id,
                    STSReg.RETURN_DELAY_TIME,
                    bytes([self.cfg.bus.return_delay_time_2us, self.cfg.bus.response_status_level]),
                )
                self._bus.write_bytes(s.servo_id, STSReg.MAX_TEMP_LIMIT, bytes([s.max_temp_c]))
                self._bus.write_bytes(s.servo_id, STSReg.OPERATING_MODE, bytes([0]))
                max_t_raw = int(round((s.torque_limit_pct / 100.0) * 1000.0))
                self._bus.write_bytes(s.servo_id, STSReg.MAX_TORQUE_LIMIT, struct.pack("<H", max_t_raw))
                self._bus.write_bytes(s.servo_id, STSReg.LOCK, bytes([1]))

        # Schritt 4: Laufzeit-Schutzlimits & Beschleunigung VOR Torque Enable schreiben!
        for s in self._servo_order:
            limit_raw = max(0, min(1000, int(round((s.torque_limit_pct / 100.0) * 1000.0))))
            self._bus.write_bytes(s.servo_id, STSReg.TORQUE_LIMIT, struct.pack("<H", limit_raw))
            self._bus.write_bytes(s.servo_id, STSReg.ACCELERATION, bytes([max(0, min(254, s.acceleration))]))

        # Schritt 5: Erst jetzt Torque Enable aktivieren
        for s in self._servo_order:
            self._bus.write_bytes(s.servo_id, STSReg.TORQUE_ENABLE, bytes([1]))

        # Schritt 6: Kurze Einschwingpause (Kramp 2024) + einmaliger Peephole-Initial-Read
        if self.cfg.bus.post_init_delay_s > 0:
            time.sleep(self.cfg.bus.post_init_delay_s)

        for s in self._servo_order:
            self._poll_peephole_for_servo(s.servo_id)

        state = self.get_state()
        if state is not None:
            self._last_angles_deg = list(state.joint_angles_deg)

    def disconnect(self) -> None:
        if not self._connected:
            return
        try:
            for s in self._servo_order:
                self._bus.write_bytes(s.servo_id, STSReg.TORQUE_ENABLE, bytes([0]))
        finally:
            self._bus.close()
            self._connected = False

    def emergency_stop(self) -> None:
        """Sofortige Fail-Safe-Abschaltung: setzt TORQUE_ENABLE = 0 per Broadcast & pro ID."""
        self._estop_active = True
        if not self._connected:
            return
        try:
            self._bus.write_bytes(STSInst.BROADCAST_ID, STSReg.TORQUE_ENABLE, bytes([0]))
        except Exception:
            pass
        for s in self._servo_order:
            try:
                self._bus.write_bytes(s.servo_id, STSReg.TORQUE_ENABLE, bytes([0]))
            except Exception:
                pass

    # -----------------------------------------------------------------------
    # Kinematik (White-/Grey-Box 6-DOF Top-Down-IK & FK für SO-ARM101)
    # -----------------------------------------------------------------------
    def _solve_ik_5dof(
        self,
        x_mm: float,
        y_mm: float,
        z_mm: float,
        pitch_deg: Optional[float] = None,
        wrist_roll_deg: Optional[float] = None,
    ) -> Optional[tuple[float, float, float, float, float]]:
        """Analytische 5-DOF-IK (IDs 1..5) für Top-Down-Greifen der Holzspielkegel."""
        k = self.cfg.kinematics
        pitch_rad = math.radians(k.default_pitch_deg if pitch_deg is None else pitch_deg)
        roll_deg = k.default_wrist_roll_deg if wrist_roll_deg is None else wrist_roll_deg

        # 1. Basisdrehung (y zeigt nach vorne, x nach rechts)
        q1_deg = math.degrees(math.atan2(x_mm, y_mm))
        r_tcp = math.hypot(x_mm, y_mm)

        # 2. Handgelenk-Zentrum (Wrist-Center) relativ zur Schulterachse (ID 2)
        r_wc = r_tcp - k.shoulder_offset_r_mm - k.wrist_to_tcp_mm * math.cos(pitch_rad)
        z_wc = (z_mm - k.base_height_mm) - k.wrist_to_tcp_mm * math.sin(pitch_rad)

        d_sq = r_wc * r_wc + z_wc * z_wc
        l1, l2 = k.upper_arm_mm, k.forearm_mm
        cos_q3 = (d_sq - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)
        if abs(cos_q3) > 1.0:
            return None

        # Elbow-Up-Konfiguration (für Greifen über dem Tisch ohne Tischkollision)
        q3_rad = math.acos(max(-1.0, min(1.0, cos_q3)))
        alpha = math.atan2(z_wc, r_wc)
        beta = math.atan2(l2 * math.sin(q3_rad), l1 + l2 * math.cos(q3_rad))
        theta1_rad = alpha + beta

        q2_deg = 90.0 - math.degrees(theta1_rad)
        q3_deg = math.degrees(q3_rad)
        q4_deg = math.degrees(theta1_rad - q3_rad - pitch_rad) - 90.0

        joints5 = (q1_deg, q2_deg, q3_deg, q4_deg, roll_deg)
        for s, q in zip(self._servo_order[:5], joints5):
            if not (s.min_deg <= q <= s.max_deg):
                return None
        return joints5

    def forward_kinematics_mm(self, angles_deg: Sequence[float]) -> tuple[float, float, float]:
        """Vorwärtskinematik (FK) aus den Gelenkwinkeln (IDs 1..5) -> `(x, y, z)` in mm."""
        q1_deg, q2_deg, q3_deg, q4_deg = angles_deg[0], angles_deg[1], angles_deg[2], angles_deg[3]
        k = self.cfg.kinematics

        theta1 = math.radians(90.0 - q2_deg)
        theta2 = theta1 - math.radians(q3_deg)
        pitch = theta2 - math.radians(q4_deg + 90.0)

        r = (
            k.shoulder_offset_r_mm
            + k.upper_arm_mm * math.cos(theta1)
            + k.forearm_mm * math.cos(theta2)
            + k.wrist_to_tcp_mm * math.cos(pitch)
        )
        z = (
            k.base_height_mm
            + k.upper_arm_mm * math.sin(theta1)
            + k.forearm_mm * math.sin(theta2)
            + k.wrist_to_tcp_mm * math.sin(pitch)
        )
        q1_rad = math.radians(q1_deg)
        x = r * math.sin(q1_rad)
        y = r * math.cos(q1_rad)
        return (x, y, z)

    # -----------------------------------------------------------------------
    # Bewegungs- & Greifersteuerung (mit Soft-Limits & Sync-Write)
    # -----------------------------------------------------------------------
    def is_reachable(self, x: float, y: float, z: float) -> bool:
        saf = self.cfg.safety
        if not (
            saf.x_min_mm <= x <= saf.x_max_mm
            and saf.y_min_mm <= y <= saf.y_max_mm
            and saf.z_min_mm <= z <= saf.z_max_mm
        ):
            return False
        return self._solve_ik_5dof(x, y, z) is not None

    def _speed_to_ticks_s(self, speed: float) -> int:
        clamped = max(0.05, min(1.0, float(speed)))
        saf = self.cfg.safety
        return int(round(saf.min_speed_ticks_s + clamped * (saf.max_speed_ticks_s - saf.min_speed_ticks_s)))

    def move_joints(self, angles_deg: Sequence[float], speed: float = 0.5) -> bool:
        if not self._connected or self._estop_active:
            return False
        if len(angles_deg) not in (5, 6):
            return False

        target = list(angles_deg)
        if len(target) == 5:
            target.append(self._last_angles_deg[5])

        for s, q in zip(self._servo_order, target):
            if not (s.min_deg <= q <= s.max_deg):
                return False

        speed_ticks = self._speed_to_ticks_s(speed)
        steps = max(1, self.cfg.safety.ramp_steps_per_move)
        start_angles = list(self._last_angles_deg)

        for step in range(1, steps + 1):
            alpha = step / steps
            interp = [s0 + alpha * (s1 - s0) for s0, s1 in zip(start_angles, target)]
            payloads: dict[int, bytes] = {}
            for s, q in zip(self._servo_order, interp):
                tick = s.deg_to_tick(q)
                payloads[s.servo_id] = struct.pack("<HHH", tick, 0, speed_ticks)

            if self.cfg.bus.use_sync_write:
                self._bus.sync_write(STSReg.GOAL_POSITION, payloads)
            else:
                for sid, pl in payloads.items():
                    self._bus.write_bytes(sid, STSReg.GOAL_POSITION, pl)

        self._last_angles_deg = target
        return True

    def move_to(self, x: float, y: float, z: float, speed: float = 0.5) -> bool:
        if not self.is_reachable(x, y, z):
            return False
        q5 = self._solve_ik_5dof(x, y, z)
        if q5 is None:
            return False
        return self.move_joints(q5, speed=speed)

    def set_gripper(self, open_ratio: float) -> None:
        if not self._connected or self._estop_active:
            return
        ratio = max(0.0, min(1.0, float(open_ratio)))
        deg = self.cfg.gripper_closed_deg + ratio * (self.cfg.gripper_open_deg - self.cfg.gripper_closed_deg)
        grp_servo = self._servo_by_id[self.cfg.gripper_servo_id]
        tick = grp_servo.deg_to_tick(deg)
        speed_ticks = self._speed_to_ticks_s(self.cfg.safety.default_speed)
        self._bus.write_bytes(
            grp_servo.servo_id,
            STSReg.GOAL_POSITION,
            struct.pack("<HHH", tick, 0, speed_ticks),
        )
        self._last_angles_deg[5] = deg
        self._last_gripper_ratio = ratio

    def home(self) -> None:
        home_angles = [s.home_deg for s in self._servo_order]
        self.move_joints(home_angles, speed=self.cfg.safety.default_speed)

    # -----------------------------------------------------------------------
    # Telemetrie: 6-Byte-Block-Read (Kramp) + Peephole-Temperatur (Thiele)
    # -----------------------------------------------------------------------
    def _poll_peephole_for_servo(self, servo_id: int) -> None:
        """Liest 2 Byte ab Addr 62 (Spannung + Temperatur) für genau ein Servo."""
        raw2 = self._bus.read_bytes(servo_id, STSReg.PRESENT_VOLTAGE, 2)
        self._voltage_cache_v[servo_id] = raw2[0] * 0.1
        self._temp_cache_c[servo_id] = float(raw2[1])

    def _append_telemetry_log(self, state: ArmState) -> None:
        log_path = self.cfg.telemetry.log_csv_path
        if not log_path:
            return
        p = Path(log_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        write_header = not p.exists()
        with p.open("a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            if write_header:
                writer.writerow([
                    "timestamp_iso",
                    "cycle_ms",
                    *[f"q{i}_deg" for i in range(1, 7)],
                    *[f"load{i}_pct" for i in range(1, 7)],
                    *[f"temp{i}_c" for i in range(1, 7)],
                ])
            temps = state.temperatures_c or (float("nan"),) * 6
            loads = state.joint_loads or (float("nan"),) * 6
            writer.writerow([
                datetime.now().isoformat(timespec="milliseconds"),
                f"{self.last_read_cycle_ms:.3f}",
                *[f"{a:.2f}" for a in state.joint_angles_deg],
                *[f"{l:.2f}" for l in loads],
                *[f"{t:.1f}" if t is not None else "" for t in temps],
            ])

    def get_state(self) -> Optional[ArmState]:
        """Liest Ist-Winkel & Last per 6-Byte-Block-Read und aktualisiert 1 Temperatur via Peephole."""
        if not self._connected:
            return None

        t0 = time.perf_counter()
        ids = [s.servo_id for s in self._servo_order]
        tel = self.cfg.telemetry

        # 1) Schneller Block-Read (Addr 56..61: Position, Speed, Load)
        if self.cfg.bus.use_sync_read:
            blocks = self._bus.sync_read(ids, tel.block_read_start_addr, tel.block_read_length)
        else:
            blocks = {
                sid: self._bus.read_bytes(sid, tel.block_read_start_addr, tel.block_read_length)
                for sid in ids
            }

        angles_deg: list[float] = []
        loads_pct: list[float] = []
        for s in self._servo_order:
            pos_tick, _speed, load_pct = unpack_fast_block(blocks[s.servo_id])
            angles_deg.append(s.tick_to_deg(pos_tick))
            loads_pct.append(load_pct)

        # 2) Peephole-Temperaturabfrage (Thiele 2014): maximal 1 Servo pro N Zyklen
        self._peephole_cycle += 1
        if tel.peephole_enabled and (self._peephole_cycle % max(1, tel.peephole_period_cycles) == 0):
            target_sid = ids[self._peephole_servo_idx % len(ids)]
            self._peephole_servo_idx += 1
            self._poll_peephole_for_servo(target_sid)

        self.last_read_cycle_ms = (time.perf_counter() - t0) * 1000.0
        self.read_latencies_ms.append(self.last_read_cycle_ms)

        # 3) Automatische Schutzabschaltung (Fail-Safe bei Übertemperatur oder Überlast)
        temps_tuple: Optional[tuple[float, ...]] = None
        if all(self._temp_cache_c[sid] is not None for sid in ids):
            temps_tuple = tuple(float(self._temp_cache_c[sid]) for sid in ids)  # type: ignore[arg-type]
            if max(temps_tuple) >= tel.overtemp_shutdown_c:
                self.emergency_stop()

        if any(abs(l) >= tel.overload_shutdown_pct for l in loads_pct):
            self.emergency_stop()

        tcp_xyz = self.forward_kinematics_mm(angles_deg)
        span = self.cfg.gripper_open_deg - self.cfg.gripper_closed_deg
        grip_ratio = (angles_deg[5] - self.cfg.gripper_closed_deg) / span if abs(span) > 1e-6 else 0.0
        grip_ratio = max(0.0, min(1.0, grip_ratio))

        state = ArmState(
            joint_angles_deg=tuple(angles_deg),
            tcp_xyz_mm=tcp_xyz,
            gripper_open_ratio=grip_ratio,
            joint_loads=tuple(loads_pct),
            temperatures_c=temps_tuple,
        )
        self._last_angles_deg = angles_deg
        self._last_gripper_ratio = grip_ratio
        self._append_telemetry_log(state)
        return state
