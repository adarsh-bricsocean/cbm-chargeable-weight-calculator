"""CBM and chargeable-weight calculator for air, sea LCL and courier freight."""
from .core import (
    DIVISORS,
    Mode,
    Package,
    PackageResult,
    ShipmentResult,
    calculate_package,
    calculate_shipment,
    cbm,
    chargeable_weight,
    volumetric_weight,
)

__version__ = "0.1.0"
__all__ = [
    "DIVISORS",
    "Mode",
    "Package",
    "PackageResult",
    "ShipmentResult",
    "calculate_package",
    "calculate_shipment",
    "cbm",
    "chargeable_weight",
    "volumetric_weight",
    "__version__",
]
