import pytest

from cbm_chargeable_weight import (
    Mode,
    Package,
    calculate_shipment,
    cbm,
    chargeable_weight,
    volumetric_weight,
)


def test_cbm_cm():
    # 100x100x100 cm = 1 CBM each; 3 pieces = 3 CBM.
    assert cbm(Package(100, 100, 100, quantity=3)) == pytest.approx(3.0)
    assert cbm(Package(120, 80, 60, quantity=10)) == pytest.approx(5.76)


def test_cbm_inches():
    # 39.3701 in is 100 cm, so this cube is ~1 CBM.
    assert cbm(Package(39.3701, 39.3701, 39.3701, unit="in")) == pytest.approx(1.0, abs=1e-3)


def test_volumetric_by_mode():
    pkg = Package(100, 100, 100)  # 1 CBM
    assert volumetric_weight(pkg, mode=Mode.AIR) == pytest.approx(166.6667, abs=1e-3)
    assert volumetric_weight(pkg, mode=Mode.COURIER) == pytest.approx(200.0)
    # Sea LCL: 1 CBM charged as 1000 kg.
    assert volumetric_weight(pkg, mode=Mode.SEA_LCL) == pytest.approx(1000.0)
    assert volumetric_weight(pkg, divisor=4000) == pytest.approx(250.0)


def test_chargeable_is_max():
    light = Package(120, 80, 60, quantity=10, gross_weight_kg=25)
    # Volumetric (air): 5.76 CBM * 166.67 = 960 kg > gross 250 kg.
    assert chargeable_weight(light, mode="air") == pytest.approx(960.0)
    heavy = Package(50, 50, 50, quantity=2, gross_weight_kg=80)
    # Gross 160 kg > volumetric 41.67 kg.
    assert chargeable_weight(heavy, mode="air") == pytest.approx(160.0)


def test_shipment_totals_multiple_packages():
    result = calculate_shipment(
        [
            Package(120, 80, 60, quantity=10, gross_weight_kg=25),
            Package(50, 50, 50, quantity=2, gross_weight_kg=80),
        ],
        mode="air",
    )
    assert result.total_cbm == pytest.approx(6.01)
    assert result.total_gross_weight_kg == pytest.approx(410.0)
    assert result.total_volumetric_weight_kg == pytest.approx(1001.6667, abs=1e-3)
    # Per-type chargeable: 960 + 160.
    assert result.total_chargeable_weight_kg == pytest.approx(1120.0)


def test_validation():
    with pytest.raises(ValueError):
        Package(0, 10, 10)
    with pytest.raises(ValueError):
        Package(10, 10, 10, quantity=0)
    with pytest.raises(ValueError):
        Package(10, 10, 10, unit="mm")
    with pytest.raises(ValueError):
        calculate_shipment([])
