"""Reusable functions for the falling-skydiver example (Chapter 3)."""
import math


def terminal_velocity(m: float, c: float, g: float = 9.81) -> float:
    """Terminal velocity (m/s) of a falling body with quadratic drag.

    m : mass in kg (must be positive)
    c : drag coefficient in kg/m (must be positive)
    g : gravitational acceleration in m/s^2 (default 9.81, must be positive)
    """
    if m <= 0 or c <= 0 or g <= 0:
        raise ValueError("m, c and g must all be positive")
    return math.sqrt(m * g / c)


if __name__ == "__main__":
    print(terminal_velocity(80.0, 0.25))          # 56.02856414365801
    print(terminal_velocity(80.0, 0.25, g=1.62))  # on the Moon (if it had air)
