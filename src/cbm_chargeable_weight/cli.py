"""Command-line interface: ``cbm-calc``.

Package format: ``LxWxH:quantity:gross_kg_each`` e.g. ``120x80x60:10:25``
means 10 cartons of 120x80x60 (cm by default), 25 kg gross each.
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Optional, Sequence

from .core import Mode, Package, calculate_shipment


def parse_package(text: str, unit: str) -> Package:
    try:
        dims, quantity, gross = text.split(":")
        length, width, height = (float(part) for part in dims.lower().split("x"))
        return Package(
            length=length,
            width=width,
            height=height,
            quantity=int(quantity),
            gross_weight_kg=float(gross),
            unit=unit,
        )
    except (ValueError, AttributeError) as exc:
        raise ValueError(
            f"invalid --package {text!r}; expected LxWxH:quantity:gross_kg_each, "
            "e.g. 120x80x60:10:25"
        ) from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cbm-calc",
        description=(
            "Compute CBM, volumetric weight and chargeable weight. "
            "Divisors: air 6000, courier 5000, sea LCL 1000 (1 CBM = 1000 kg)."
        ),
    )
    parser.add_argument(
        "--package",
        action="append",
        required=True,
        metavar="LxWxH:QTY:KG",
        help="package dimensions, quantity and gross kg each; repeat for more types",
    )
    parser.add_argument("--unit", choices=["cm", "in"], default="cm")
    parser.add_argument(
        "--mode", choices=[m.value for m in Mode], default=Mode.AIR.value
    )
    parser.add_argument("--divisor", type=float, help="override the mode divisor")
    parser.add_argument("--json", action="store_true", help="output JSON")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        packages = [parse_package(text, args.unit) for text in args.package]
        result = calculate_shipment(packages, mode=args.mode, divisor=args.divisor)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        payload = {
            "mode": result.mode.value,
            "divisor": result.divisor,
            "total_cbm": round(result.total_cbm, 4),
            "total_gross_weight_kg": round(result.total_gross_weight_kg, 2),
            "total_volumetric_weight_kg": round(result.total_volumetric_weight_kg, 2),
            "total_chargeable_weight_kg": round(result.total_chargeable_weight_kg, 2),
            "packages": [
                {
                    "dimensions": [r.package.length, r.package.width, r.package.height],
                    "unit": r.package.unit,
                    "quantity": r.package.quantity,
                    "gross_kg_each": r.package.gross_weight_kg,
                    "cbm": round(r.cbm_total, 4),
                    "volumetric_kg": round(r.volumetric_weight_kg_total, 2),
                    "chargeable_kg": round(r.chargeable_weight_kg_total, 2),
                }
                for r in result.packages
            ],
        }
        print(json.dumps(payload, indent=2))
        return 0

    print(f"Mode: {result.mode.value} (divisor {result.divisor:g})")
    for r in result.packages:
        p = r.package
        print(
            f"{p.quantity} x {p.length:g}x{p.width:g}x{p.height:g} {p.unit}, "
            f"{p.gross_weight_kg:g} kg each: CBM {r.cbm_total:.4f}, "
            f"volumetric {r.volumetric_weight_kg_total:.2f} kg, "
            f"chargeable {r.chargeable_weight_kg_total:.2f} kg"
        )
    print(f"Total CBM: {result.total_cbm:.4f}")
    print(f"Total gross weight: {result.total_gross_weight_kg:.2f} kg")
    print(f"Total volumetric weight: {result.total_volumetric_weight_kg:.2f} kg")
    print(f"Total chargeable weight: {result.total_chargeable_weight_kg:.2f} kg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
