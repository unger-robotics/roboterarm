"""Verbindliche abstrakte Schnittstelle für alle Roboterarm-Treiber (ANF-SW-01)."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Sequence


@dataclass(frozen=True)
class ArmState:
    """Einheitliche Zustandsrückmeldung (bei PWM-Armen ggf. teilweise None)."""

    joint_angles_deg: tuple[float, ...]
    tcp_xyz_mm: Optional[tuple[float, float, float]] = None
    gripper_open_ratio: Optional[float] = None
    joint_loads: Optional[tuple[float, ...]] = None
    temperatures_c: Optional[tuple[float, ...]] = None


class RobotArmBase(ABC):
    """Gemeinsame Schnittstelle für Waveshare 4-DOF (Stufe 0) und SO(101) (Stufe 1)."""

    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def has_feedback(self) -> bool: ...

    @abstractmethod
    def connect(self) -> None: ...

    @abstractmethod
    def disconnect(self) -> None: ...

    @abstractmethod
    def is_reachable(self, x: float, y: float, z: float) -> bool: ...

    @abstractmethod
    def move_to(self, x: float, y: float, z: float, speed: float = 0.5) -> bool: ...

    @abstractmethod
    def move_joints(self, angles_deg: Sequence[float], speed: float = 0.5) -> bool: ...

    @abstractmethod
    def set_gripper(self, open_ratio: float) -> None: ...

    @abstractmethod
    def home(self) -> None: ...

    @abstractmethod
    def emergency_stop(self) -> None: ...

    def get_state(self) -> Optional[ArmState]:
        return None
