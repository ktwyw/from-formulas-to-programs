"""Unit tests for drag_lib.py -- run from code/python with: pytest"""
import math
from drag_lib import terminal_velocity


def test_terminal_velocity():
    assert math.isclose(terminal_velocity(80.0, 0.25), 56.0285641, rel_tol=1e-7)


def test_terminal_velocity_scales_with_sqrt_mass():
    v1 = terminal_velocity(80.0, 0.25)
    v4 = terminal_velocity(320.0, 0.25)
    assert math.isclose(v4, 2 * v1)
