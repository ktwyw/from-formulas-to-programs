"""Pressure drop in a pipe: an example of a class.

Sign convention: volumetric flow rate Q >= 0 (forward flow along the pipe).
"""
import math
import warnings


class Pipe:
    """A straight circular pipe."""

    def __init__(self, length, diameter, roughness=4.5e-5):
        if length <= 0 or diameter <= 0 or roughness < 0:
            raise ValueError("length and diameter must be positive; roughness >= 0")
        self.length = length          # m
        self.diameter = diameter      # m
        self.roughness = roughness    # m (default: commercial steel)

    def area(self):
        return math.pi * self.diameter**2 / 4

    def reynolds(self, Q, rho=998.0, mu=1.0e-3):
        if Q < 0 or rho <= 0 or mu <= 0:
            raise ValueError("Q must be >= 0; rho and mu must be positive")
        v = Q / self.area()
        return rho * v * self.diameter / mu

    def _turbulent_friction(self, Re):
        eps_D = self.roughness / self.diameter
        return 0.25 / math.log10(eps_D / 3.7 + 5.74 / Re**0.9) ** 2

    def friction_factor(self, Re):
        """Darcy friction factor: laminar (Re < 2300), interpolated transition, or Swamee-Jain."""
        if Re <= 0:
            raise ValueError("Reynolds number must be positive")
        if Re < 2300:
            return 64.0 / Re
        if Re < 4000:
            warnings.warn(
                f"Re = {Re:.0f} is in the transitional regime (2300 <= Re < 4000); "
                "interpolating between laminar and turbulent friction factors",
                UserWarning,
                stacklevel=2,
            )
            f_lam = 64.0 / 2300.0
            f_turb = self._turbulent_friction(4000.0)
            w = (Re - 2300.0) / (4000.0 - 2300.0)
            return (1.0 - w) * f_lam + w * f_turb
        return self._turbulent_friction(Re)

    def pressure_drop(self, Q, rho=998.0, mu=1.0e-3):
        """Darcy-Weisbach pressure drop (Pa) for volumetric flow rate Q >= 0 (m^3/s)."""
        if Q < 0 or rho <= 0 or mu <= 0:
            raise ValueError("Q must be >= 0; rho and mu must be positive")
        if Q == 0:
            return 0.0
        v = Q / self.area()
        Re = self.reynolds(Q, rho, mu)
        fD = self.friction_factor(Re)
        return fD * (self.length / self.diameter) * rho * v**2 / 2

    def __repr__(self):
        return f"Pipe(L={self.length} m, D={self.diameter} m)"


if __name__ == "__main__":
    pipes = [Pipe(50.0, 0.05), Pipe(50.0, 0.08), Pipe(120.0, 0.10)]
    Q = 0.004   # m^3/s (4 litres per second, turbulent in all three pipes)
    for p in pipes:
        Re = p.reynolds(Q)
        dp = p.pressure_drop(Q)
        print(f"{p}: Re = {Re:9.0f}, dp = {dp/1000:8.2f} kPa")
    # Laminar check (water at 1% of the flow rate: Re < 2300, dp proportional to Q)
    p_lam = pipes[0]
    Q_lam = 4.0e-5
    print(f"{p_lam} (laminar): Re = {p_lam.reynolds(Q_lam):4.0f}, "
          f"dp = {p_lam.pressure_drop(Q_lam):6.2f} Pa")
