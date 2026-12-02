"""Tests for the physical model, closed-loop with a Python copy of the PLC logic."""

from physics import TANK_HEIGHT_CM, ProcessState


def plc_logic(level, pump, valve, sp_high=800, sp_low=200, sp_hh=950):
    """Mirror of plc/pump_station.st, used to test the closed loop."""
    if level >= sp_high:
        pump = True
    elif level <= sp_low:
        pump = False
    if level >= sp_hh:
        valve = False
    elif level < sp_high:
        valve = True
    return pump, valve


def run_loop(seconds, dt=0.5, **setpoints):
    state = ProcessState()
    pump, valve = False, False
    levels, pump_states = [], []
    for _ in range(int(seconds / dt)):
        level = state.as_registers()[0]
        pump, valve = plc_logic(level, pump, valve, **setpoints)
        state.step(dt, pump_on=pump, inlet_open=valve, noise=False)
        levels.append(state.level_cm)
        pump_states.append(pump)
    return levels, pump_states


def test_level_stays_in_tank_bounds():
    state = ProcessState(level_cm=995)
    state.step(10, pump_on=False, inlet_open=True, noise=False)
    assert state.level_cm == TANK_HEIGHT_CM
    state = ProcessState(level_cm=3)
    state.step(10, pump_on=True, inlet_open=False, noise=False)
    assert state.level_cm == 0


def test_pump_produces_flow_and_pressure():
    state = ProcessState(level_cm=500)
    state.step(0.5, pump_on=True, inlet_open=False, noise=False)
    level, pressure, flow = state.as_registers()
    assert flow == 250
    assert pressure > 250


def test_normal_operation_cycles_between_setpoints():
    levels, pump_states = run_loop(seconds=1200)
    steady = levels[200:]
    assert min(steady) >= 195
    assert max(steady) <= 805
    assert True in pump_states and False in pump_states


def test_tampered_overfill_setpoint_lets_tank_overflow():
    # Phase 3 preview: raising sp_hh and sp_high above the tank height
    # disables both the pump and the overfill protection.
    levels, _ = run_loop(seconds=600, sp_high=2000, sp_hh=2000)
    assert max(levels) == TANK_HEIGHT_CM
