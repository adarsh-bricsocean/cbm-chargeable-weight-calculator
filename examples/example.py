"""Example: mixed cartons by air and by sea LCL."""
from cbm_chargeable_weight import Package, calculate_shipment

packages = [
    Package(120, 80, 60, quantity=10, gross_weight_kg=25),
    Package(50, 50, 50, quantity=2, gross_weight_kg=80),
]

for mode in ("air", "sea_lcl"):
    result = calculate_shipment(packages, mode=mode)
    print(
        f"{mode}: CBM {result.total_cbm:.2f}, gross {result.total_gross_weight_kg:.0f} kg, "
        f"volumetric {result.total_volumetric_weight_kg:.2f} kg, "
        f"chargeable {result.total_chargeable_weight_kg:.2f} kg"
    )
