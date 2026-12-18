import json

from cbm_chargeable_weight.cli import main


def test_cli_table(capsys):
    assert main(["--package", "120x80x60:10:25", "--mode", "air"]) == 0
    out = capsys.readouterr().out
    assert "Total CBM: 5.7600" in out
    assert "Total chargeable weight: 960.00 kg" in out


def test_cli_json_multiple(capsys):
    args = [
        "--package", "120x80x60:10:25",
        "--package", "50x50x50:2:80",
        "--mode", "sea_lcl", "--json",
    ]
    assert main(args) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["mode"] == "sea_lcl"
    assert payload["divisor"] == 1000.0
    assert payload["total_cbm"] == 6.01
    assert payload["total_chargeable_weight_kg"] == 6010.0


def test_cli_invalid(capsys):
    assert main(["--package", "120x80:10"]) == 2
