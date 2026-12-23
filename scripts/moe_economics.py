"""Scenario economics for MOE retrofit module (Status: HYPOTHESIS)."""

FE_TONS_PER_YEAR = 1650.0
FERROTITANIUM_TONS_PER_YEAR = 550.0
O2_KG_PER_T_FE = 428.6
O2_TONS_PER_YEAR = FE_TONS_PER_YEAR * O2_KG_PER_T_FE / 1000.0
WASTE_TONS_PER_YEAR = 6600.0

ENERGY_SCENARIOS = {"optimistic": 4.8, "base": 6.4, "pessimistic": 8.2}
PYROLYSIS_ENERGY_PLAN_A = 1600.0
PYROLYSIS_ENERGY_PLAN_B = 600.0

PRICES = {
    "electricity_rub_per_kwh": (4.5, 6.5, 9.0),
    "oxygen_rub_per_t": (15000, 25000, 40000),
    "iron_rub_per_t": (15000, 25000, 35000),
    "ferrotitanium_rub_per_t": (250000, 400000, 600000),
    "graphite_rub_per_t": (50000, 100000, 150000),
    "gate_fee_rub_per_t": (1000, 3000, 5000),
    "saved_disposal_rub_per_t": (500, 1500, 3000),
}

CAPEX_RUB = 350e6
OPEX_FIXED_RUB_PER_YEAR = 25e6

def opex_energy(energy_mwh_per_t, tariff_rub_per_kwh, metal_eq_tons=FE_TONS_PER_YEAR):
    return energy_mwh_per_t * 1000.0 * metal_eq_tons * tariff_rub_per_kwh

def opex_pyrolysis(kwh_per_t, tariff_rub_per_kwh, waste_tons=WASTE_TONS_PER_YEAR):
    return kwh_per_t * waste_tons * tariff_rub_per_kwh

def revenue(oxygen_price, alloy_price, graphite_price, gate_fee, saved_disposal,
            o2_tons=O2_TONS_PER_YEAR, alloy_tons=FERROTITANIUM_TONS_PER_YEAR,
            graphite_tons=0.0, waste_tons=WASTE_TONS_PER_YEAR):
    return (
        o2_tons * oxygen_price
        + alloy_tons * alloy_price
        + graphite_tons * graphite_price
        + waste_tons * (gate_fee + saved_disposal)
    )

def scenario(energy_mwh_per_t, tariff, oxygen_price, alloy_price,
             graphite_price, gate_fee, saved_disposal, capex=CAPEX_RUB,
             alloy_tons=FERROTITANIUM_TONS_PER_YEAR, graphite_tons=0.0,
             pyrolysis_kwh_per_t=0.0):
    opex_e = opex_energy(energy_mwh_per_t, tariff)
    opex_pyro = opex_pyrolysis(pyrolysis_kwh_per_t, tariff)
    opex = opex_e + opex_pyro + OPEX_FIXED_RUB_PER_YEAR
    rev = revenue(oxygen_price, alloy_price, graphite_price, gate_fee, saved_disposal,
                  alloy_tons=alloy_tons, graphite_tons=graphite_tons)
    profit = rev - opex
    payback_years = capex / profit if profit > 0 else float("inf")
    return {
        "energy_mwh_per_t": energy_mwh_per_t,
        "opex_energy_rub": opex_e,
        "opex_pyrolysis_rub": opex_pyro,
        "opex_total_rub": opex,
        "revenue_rub": rev,
        "profit_rub": profit,
        "payback_years": payback_years,
    }

def table():
    rows = []
    for name, e in ENERGY_SCENARIOS.items():
        brackets = [
            scenario(
                e,
                PRICES["electricity_rub_per_kwh"][i],
                PRICES["oxygen_rub_per_t"][i],
                PRICES["ferrotitanium_rub_per_t"][i],
                0.0,
                PRICES["gate_fee_rub_per_t"][i],
                PRICES["saved_disposal_rub_per_t"][i],
            )
            for i in range(3)
        ]
        rows.append((name, brackets[0], brackets[1], brackets[2]))
    return rows

def alt_scenarios():
    results = []
    for name, e in ENERGY_SCENARIOS.items():
        r_iron = scenario(
            e, PRICES["electricity_rub_per_kwh"][1], PRICES["oxygen_rub_per_t"][1],
            PRICES["iron_rub_per_t"][1], 0.0, PRICES["gate_fee_rub_per_t"][1],
            PRICES["saved_disposal_rub_per_t"][1], alloy_tons=FE_TONS_PER_YEAR
        )
        results.append((f"iron_only_base/{name}", r_iron))

        r_full = scenario(
            e, PRICES["electricity_rub_per_kwh"][1], PRICES["oxygen_rub_per_t"][1],
            PRICES["iron_rub_per_t"][1], PRICES["graphite_rub_per_t"][1],
            PRICES["gate_fee_rub_per_t"][1], PRICES["saved_disposal_rub_per_t"][1],
            alloy_tons=FE_TONS_PER_YEAR, graphite_tons=2310.0,
            pyrolysis_kwh_per_t=PYROLYSIS_ENERGY_PLAN_B
        )
        results.append((f"full_complex_plan_b/{name}", r_full))
    return results

if __name__ == "__main__":
    for name, low, base, high in table():
        print(f"{name}: low={low['payback_years']:.1f}y | base={base['payback_years']:.1f}y | high={high['payback_years']:.1f}y")
