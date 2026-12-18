"""Cooling electricity of the PG25 direct-to-chip loop, from first principles.

Same equations and parameter names as the openLCA model (global parameters).
Running this file reproduces the 330,382.5 kWh/yr used in the LCA and the
engineering sensitivity cases.
"""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class PG25Loop:
    heat_load_kW: float = 1000.0                   # heat removed by the liquid loop (functional unit: 1 MW)
    heat_capture_fraction: float = 1.0             # FU counts liquid-loop heat only
    specific_heat_capacity_kJ_per_kg_K: float = 3.99   # 25 % PG at 50 °C (ASHRAE via CoolProp)
    fluid_density_kg_per_m3: float = 1009.0
    temperature_rise_K: float = 10.0               # supply-return difference (assumption)
    loop_pressure_drop_kPa: float = 350.0          # CDU data sheets (nVent CDU800, LiquidStack/Trane CDU-1MW)
    pump_efficiency: float = 0.65                  # wire-to-water
    pump_load_fraction: float = 1.0
    drycooler_fan_kW_at_full_heat: float = 20.24   # same heat-rejection chain as the immersion models
    secondary_pump_kW_at_full_heat: float = 3.60
    controls_kW: float = 0.5
    air_cooling_kW_per_kW_heat: float = 0.085      # only used when heat_capture_fraction < 1
    op_hours: float = 8760.0

    @property
    def captured_heat_kW(self):
        return self.heat_load_kW * self.heat_capture_fraction

    @property
    def mass_flow_kg_per_s(self):
        return self.captured_heat_kW / (self.specific_heat_capacity_kJ_per_kg_K * self.temperature_rise_K)

    @property
    def volume_flow_m3_per_s(self):
        return self.mass_flow_kg_per_s / self.fluid_density_kg_per_m3

    @property
    def pump_power_kW(self):
        # kPa x m3/s = kW
        return self.volume_flow_m3_per_s * self.loop_pressure_drop_kPa / self.pump_efficiency

    @property
    def residual_air_cooling_kW(self):
        return (1 - self.heat_capture_fraction) * self.heat_load_kW * self.air_cooling_kW_per_kW_heat

    @property
    def total_cooling_power_kW(self):
        return (self.pump_power_kW * self.pump_load_fraction
                + (self.drycooler_fan_kW_at_full_heat + self.secondary_pump_kW_at_full_heat) * self.heat_capture_fraction
                + self.controls_kW + self.residual_air_cooling_kW)

    @property
    def cooling_electricity_kWh(self):
        return self.total_cooling_power_kW * self.op_hours


if __name__ == "__main__":
    base = PG25Loop()
    print(f"mass flow        {base.mass_flow_kg_per_s:8.2f} kg/s")
    print(f"volume flow      {base.volume_flow_m3_per_s * 3600:8.1f} m3/h")
    print(f"coolant pump     {base.pump_power_kW:8.2f} kW")
    print(f"total cooling    {base.total_cooling_power_kW:8.2f} kW  (pPUE {1 + base.total_cooling_power_kW / 1000:.3f})")
    print(f"electricity      {base.cooling_electricity_kWh:,.1f} kWh/yr  ({base.cooling_electricity_kWh / 8760:.1f} kWh per MWh of heat)")
    print("\nsensitivity (electricity, change vs base)")
    cases = {
        "pressure drop 200 kPa": replace(base, loop_pressure_drop_kPa=200),
        "pressure drop 450 kPa": replace(base, loop_pressure_drop_kPa=450),
        "pump efficiency 0.75": replace(base, pump_efficiency=0.75),
        "pump efficiency 0.50": replace(base, pump_efficiency=0.50),
        "part load 0.7": replace(base, pump_load_fraction=0.7),
        "outside FU: 80 % capture + room air": replace(base, heat_capture_fraction=0.8),
    }
    for name, case in cases.items():
        e = case.cooling_electricity_kWh
        print(f"  {name:38s} {e:10,.0f} kWh  {100 * (e / base.cooling_electricity_kWh - 1):+6.1f} %")
