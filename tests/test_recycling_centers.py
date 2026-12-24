from pathlib import Path
import importlib.util

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "custom_components" / "cbbo_waste_collection" / "recycling_centers.py"

spec = importlib.util.spec_from_file_location("recycling_centers", MODULE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def test_all_supported_municipalities_have_center_data():
    assert len(mod.RECYCLING_CENTERS) == 18


def test_centers_have_required_fields_and_week_schedule():
    for key, center in mod.RECYCLING_CENTERS.items():
        assert center["address"], key
        assert center["official_url"].startswith("https://www.cbbo.it/"), key
        assert center["periods"], key
        for period in center["periods"]:
            assert set(period["schedule"]) == {str(i) for i in range(7)}


def test_seasonal_centers_remain_supported():
    assert len(mod.RECYCLING_CENTERS["mazzano"]["periods"]) == 2
    assert len(mod.RECYCLING_CENTERS["barbariga"]["periods"]) == 2


def test_official_christmas_closures_all_municipalities():
    assert set(mod.CENTER_CLOSURES) == set(mod.RECYCLING_CENTERS)
    for municipality, dates in mod.CENTER_CLOSURES.items():
        assert {"2026-12-25", "2026-12-26", "2027-01-01", "2027-01-06"} <= set(dates), municipality
        assert dates == sorted(set(dates))


def test_reopened_acquafredda_and_visano_2027():
    a = mod.RECYCLING_CENTERS["acquafredda"]
    assert a["address"].startswith("Via delle Mandrie 8")
    assert a["periods"][0]["schedule"]["2"] == ["13:00-16:00"]
    assert a["periods"][0]["schedule"]["5"] == ["09:00-12:00", "14:00-17:00"]
    v = mod.RECYCLING_CENTERS["visano"]["periods"]
    assert v[0]["effective_until"] == "2026-12-31"
    assert v[1]["effective_from"] == "2027-01-01"
    assert v[1]["schedule"]["1"] == []
    assert v[1]["schedule"]["3"] == ["09:00-13:00"]


def test_san_zeno_updated_hours():
    schedule = mod.RECYCLING_CENTERS["san-zeno-naviglio"]["periods"][0]["schedule"]
    assert schedule == {"0": ["07:30-13:00"], "1": [], "2": ["14:00-18:00"],
                        "3": ["07:30-13:00"], "4": [], "5": ["08:00-12:00", "14:00-18:00"], "6": []}
