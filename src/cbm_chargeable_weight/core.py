"""Core calculations. No I/O, no third-party dependencies.

Definitions used here (state them to your carrier, they can differ):
- CBM = volume in cubic metres.
- Volumetric (dimensional) weight in kg = volume in cm^3 / divisor.
  - Air freight: divisor 6000 (1 CBM = 166.67 kg).
  - Courier/express: divisor 5000 (1 CBM = 200 kg).
  - Sea LCL: divisor 1000, i.e. 1 CBM is charged as 1000 kg
    (the usual weight-or-measure basis of 1 tonne per CBM).
- Chargeable weight = max(gross weight, volumetric weight).
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Optional

CM_PER_INCH = 2.54


class Mode(str, Enum):
    AIR = "air"
    COURIER = "courier"
    SEA_LCL = "sea_lcl"


DIVISORS: dict[Mode, float] = {
    Mode.AIR: 6000.0,
    Mode.COURIER: 5000.0,
    Mode.SEA_LCL: 1000.0,
}


def _positive(value: float, name: str) -> float:
    value = float(value)
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")
    return value


@dataclass(frozen=True)
class Package:
    """One package type. ``gross_weight_kg`` is the weight of ONE package."""

    length: float
    width: float
    height: float
    quantity: int = 1
    gross_weight_kg: float = 0.0
    unit: str = "cm"  # "cm" or "in"

    def __post_init__(self) -> None:
        for name in ("length", "width", "height"):
            object.__setattr__(self, name, _positive(getattr(self, name), name))
        if int(self.quantity) != self.quantity or self.quantity < 1:
            raise ValueError(f"quantity must be a positive integer, got {self.quantity}")
        if float(self.gross_weight_kg) < 0:
            raise ValueError("gross_weight_kg cannot be negative")
        unit = str(self.unit).lower()
        if unit not in ("cm", "in"):
            raise ValueError(f"unit must be 'cm' or 'in', got {self.unit!r}")
        object.__setattr__(self, "unit", unit)

    @property
    def dimensions_cm(self) -> tuple[float, float, float]:
        factor = CM_PER_INCH if self.unit == "in" else 1.0
        return (self.length * factor, self.width * factor, self.height * factor)

    @property
    def volume_cm3_each(self) -> float:
        length, width, height = self.dimensions_cm
        return length * width * height


@dataclass(frozen=True)
class PackageResult:
    package: Package
    cbm_total: float
    gross_weight_kg_total: float
    volumetric_weight_kg_total: float
    chargeable_weight_kg_total: float


@dataclass(frozen=True)
class ShipmentResult:
    mode: Mode
    divisor: float
    packages: tuple[PackageResult, ...]
    total_cbm: float
    total_gross_weight_kg: float
    total_volumetric_weight_kg: float
    total_chargeable_weight_kg: float


def _resolve_divisor(mode: Mode | str, divisor: Optional[float]) -> tuple[Mode, float]:
    mode = Mode(mode)
    if divisor is not None:
        return mode, _positive(divisor, "divisor")
    return mode, DIVISORS[mode]


def cbm(package: Package) -> float:
    """Total CBM for this package type (all pieces)."""
    return package.volume_cm3_each * package.quantity / 1_000_000.0


def volumetric_weight(
    package: Package, mode: Mode | str = Mode.AIR, divisor: Optional[float] = None
) -> float:
    """Total volumetric weight in kg for this package type (all pieces)."""
    _, div = _resolve_divisor(mode, divisor)
    return package.volume_cm3_each * package.quantity / div


def chargeable_weight(
    package: Package, mode: Mode | str = Mode.AIR, divisor: Optional[float] = None
) -> float:
    """Chargeable weight in kg: max(gross, volumetric), all pieces."""
    gross = float(package.gross_weight_kg) * package.quantity
    return max(gross, volumetric_weight(package, mode=mode, divisor=divisor))


def calculate_package(
    package: Package, mode: Mode | str = Mode.AIR, divisor: Optional[float] = None
) -> PackageResult:
    return PackageResult(
        package=package,
        cbm_total=cbm(package),
        gross_weight_kg_total=float(package.gross_weight_kg) * package.quantity,
        volumetric_weight_kg_total=volumetric_weight(package, mode=mode, divisor=divisor),
        chargeable_weight_kg_total=chargeable_weight(package, mode=mode, divisor=divisor),
    )


def calculate_shipment(
    packages: Iterable[Package],
    mode: Mode | str = Mode.AIR,
    divisor: Optional[float] = None,
) -> ShipmentResult:
    """Totals for a shipment of one or more package types.

    Chargeable weight is summed per package type (each type charged on
    max(gross, volumetric)), which matches how carriers normally rate
    mixed cartons. If your carrier rates on shipment totals instead,
    compare ``total_gross_weight_kg`` and
    ``total_volumetric_weight_kg`` yourself.
    """
    mode, div = _resolve_divisor(mode, divisor)
    results = tuple(calculate_package(p, mode=mode, divisor=div) for p in packages)
    if not results:
        raise ValueError("at least one package is required")
    return ShipmentResult(
        mode=mode,
        divisor=div,
        packages=results,
        total_cbm=sum(r.cbm_total for r in results),
        total_gross_weight_kg=sum(r.gross_weight_kg_total for r in results),
        total_volumetric_weight_kg=sum(r.volumetric_weight_kg_total for r in results),
        total_chargeable_weight_kg=sum(r.chargeable_weight_kg_total for r in results),
    )
