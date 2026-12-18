# CBM & Chargeable Weight Calculator

A small, dependency-free Python library and CLI to compute CBM,
volumetric (dimensional) weight and chargeable weight for air freight,
sea LCL and courier shipments — the numbers you need before asking for
a rate or checking a carrier's invoice.

## Definitions

- **CBM** — volume in cubic metres.
- **Volumetric weight (kg)** = volume in cm³ ÷ divisor:
  - Air freight: divisor **6000** (1 CBM = 166.67 kg)
  - Courier / express: divisor **5000** (1 CBM = 200 kg)
  - Sea LCL: divisor **1000**, i.e. 1 CBM is charged as 1000 kg
    (the usual weight-or-measure basis of 1 tonne per CBM)
- **Chargeable weight** = max(gross weight, volumetric weight).

Carriers can use different divisors, so a custom divisor can be given.
Chargeable weight is summed per package type, matching how carriers
normally rate mixed cartons.

## Features

- Multiple package types with quantities and per-package gross weight.
- Centimetre or inch dimensions.
- Air, courier and sea LCL modes, plus custom divisor override.
- Per-package and shipment totals for CBM, gross, volumetric and
  chargeable weight.
- CLI with human-readable table and JSON output.
- No third-party runtime dependencies. Python 3.9+.

## Install

```bash
pip install cbm-chargeable-weight-calculator
```

From source:

```bash
git clone https://github.com/adarsh-bricsocean/cbm-chargeable-weight-calculator.git
cd cbm-chargeable-weight-calculator
pip install .
```

## CLI usage

Package format is `LxWxH:quantity:gross_kg_each`; repeat `--package`
for more carton types.

```bash
cbm-calc --package 120x80x60:10:25 --package 50x50x50:2:80 --mode air
```

Output:

```text
Mode: air (divisor 6000)
10 x 120x80x60 cm, 25 kg each: CBM 5.7600, volumetric 960.00 kg, chargeable 960.00 kg
2 x 50x50x50 cm, 80 kg each: CBM 0.2500, volumetric 41.67 kg, chargeable 160.00 kg
Total CBM: 6.0100
Total gross weight: 410.00 kg
Total volumetric weight: 1001.67 kg
Total chargeable weight: 1120.00 kg
```

Options: `--unit in` for inches, `--mode courier|sea_lcl`,
`--divisor N` to override, `--json` for machine-readable output.

## Library usage

```python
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
```

Output:

```text
air: CBM 6.01, gross 410 kg, volumetric 1001.67 kg, chargeable 1120.00 kg
sea_lcl: CBM 6.01, gross 410 kg, volumetric 6010.00 kg, chargeable 6010.00 kg
```

See `examples/example.py` for a runnable version.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Roadmap

- Pallet / stackability adjustments.
- Rounding rules per carrier (e.g. chargeable weight to nearest 0.5 kg).
- Container load planning helpers (how many cartons per 20'/40' box).
- CSV input for packing lists.

## Contributing

Issues and pull requests are welcome. Please add tests for any change
in calculation behaviour, and state the divisor basis for any new mode.

## Licence

MIT — see [LICENSE](LICENSE).
