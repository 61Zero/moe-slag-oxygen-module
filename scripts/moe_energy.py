"""MOE energy balance for Fe2O3 -> Fe + O2 at 1550-1600 C (Status: CALC)."""

F = 96485.33212
M_FE = 55.845e-3

Q_PER_T_FE_AH = (3 * F / 3600.0) / M_FE * 1000.0
O2_PER_T_FE_KG = (3.0 / 4.0) * (32.0e-3 / M_FE) * 1000.0

SCENARIOS = {
    "lab": {"U": 2.8, "eta_F": 0.90},
    "base": {"U": 3.5, "eta_F": 0.85},
    "pess": {"U": 4.2, "eta_F": 0.80},
}
AUX_FRACTION = 0.08

def energy_kwh_per_t_fe(U: float, eta_F: float) -> float:
    return U * Q_PER_T_FE_AH / eta_F

def energy_with_aux(U: float, eta_F: float) -> float:
    return energy_kwh_per_t_fe(U, eta_F) * (1.0 + AUX_FRACTION)

if __name__ == "__main__":
    print(f"Q per tonne Fe: {Q_PER_T_FE_AH/1e6:.3f} MAh | O2: {O2_PER_T_FE_KG:.1f} kg")
    for name, s in SCENARIOS.items():
        print(name, round(energy_with_aux(s["U"], s["eta_F"]), 1), "kWh/t")
