import sys
sys.path.insert(0, "scripts")

import moe_energy as m
import moe_economics as e

def test_energy_band():
    vals = [m.energy_with_aux(s["U"], s["eta_F"]) / 1000.0 for s in m.SCENARIOS.values()]
    assert 4800 < min(vals) < 4900
    assert 8100 < max(vals) < 8200

def test_ferrotitanium_baseline_profitable():
    for name, low, base, high in e.table():
        assert low["profit_rub"] > 50e6, name
        assert 1.5 < base["payback_years"] < 2.5, name

def test_iron_only_without_s4_unprofitable_at_base():
    alts = dict(e.alt_scenarios())
    assert alts["iron_only_base/base"]["profit_rub"] < 0
    assert alts["iron_only_base/pessimistic"]["profit_rub"] < 0
