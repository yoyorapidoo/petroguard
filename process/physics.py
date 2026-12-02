"""Physical model of the PetroGuard pumping station (Level 0).

A crude-oil storage tank is filled continuously from an upstream line through an
inlet valve. A transfer pump empties the tank into the export pipeline.

Units (all values are integers on the Modbus side):
    level      cm      0 .. 1000   (tank is 10 m high)
    pressure   0.1 bar 0 .. 400    (pump discharge pressure)
    flow       m3/h    0 .. 300    (pump outlet flow)
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

TANK_HEIGHT_CM = 1000
INLET_RATE_CM_S = 2.0       # level rise per second with the inlet valve open
PUMP_RATE_CM_S = 5.0        # level drop per second with the pump running
NOMINAL_FLOW_M3H = 250
NOMINAL_PRESSURE = 250      # 25.0 bar
STATIC_HEAD_PER_CM = 0.02   # extra suction pressure from the liquid column


@dataclass
class ProcessState:
    level_cm: float = 500.0
    pressure: float = 0.0
    flow_m3h: float = 0.0
    rng: random.Random = field(default_factory=random.Random, repr=False)

    def step(self, dt: float, pump_on: bool, inlet_open: bool, noise: bool = True) -> None:
        """Advance the simulation by dt seconds given the actuator states."""
        if inlet_open:
            self.level_cm += INLET_RATE_CM_S * dt
        if pump_on and self.level_cm > 0:
            self.level_cm -= PUMP_RATE_CM_S * dt
        self.level_cm = min(max(self.level_cm, 0.0), float(TANK_HEIGHT_CM))

        jitter = (lambda s: self.rng.uniform(-s, s)) if noise else (lambda s: 0.0)
        if pump_on and self.level_cm > 0:
            self.flow_m3h = NOMINAL_FLOW_M3H + jitter(5)
            self.pressure = NOMINAL_PRESSURE + self.level_cm * STATIC_HEAD_PER_CM + jitter(3)
        else:
            self.flow_m3h = 0.0
            self.pressure = self.level_cm * STATIC_HEAD_PER_CM + jitter(1)
        self.pressure = max(self.pressure, 0.0)
        self.flow_m3h = max(self.flow_m3h, 0.0)

    def as_registers(self) -> list[int]:
        """Sensor values as Modbus register integers: [level, pressure, flow]."""
        return [round(self.level_cm), round(self.pressure), round(self.flow_m3h)]
