"""Level 0 process simulator for PetroGuard.

Acts as the field I/O of the pumping station:
  * reads the actuator coils driven by the PLC (pump, inlet valve),
  * runs the physical model,
  * writes the sensor values back into the PLC memory over Modbus TCP.

See docs/modbus-map.md for the register map.
"""

from __future__ import annotations

import argparse
import logging
import time

from pymodbus.client import ModbusTcpClient

from physics import ProcessState

# OpenPLC Modbus mapping
COIL_PUMP = 0            # %QX0.0
COIL_INLET_VALVE = 1     # %QX0.1
HR_SENSORS = 1024        # %MW0 level, %MW1 pressure, %MW2 flow

log = logging.getLogger("simulator")


def run(host: str, port: int, unit: int, period: float, cycles: int | None) -> None:
    state = ProcessState()
    client = ModbusTcpClient(host, port=port)
    done = 0
    while cycles is None or done < cycles:
        if not client.connected and not client.connect():
            log.warning("PLC %s:%s unreachable, retrying in 2 s", host, port)
            time.sleep(2)
            continue

        coils = client.read_coils(COIL_PUMP, count=2, slave=unit)
        if coils.isError():
            log.warning("Coil read failed: %s", coils)
            client.close()
            time.sleep(period)
            continue
        pump_on, inlet_open = bool(coils.bits[0]), bool(coils.bits[1])

        state.step(period, pump_on=pump_on, inlet_open=inlet_open)
        regs = state.as_registers()
        result = client.write_registers(HR_SENSORS, regs, slave=unit)
        if result.isError():
            log.warning("Register write failed: %s", result)

        log.info("pump=%d valve=%d level=%dcm pressure=%.1fbar flow=%dm3/h",
                 pump_on, inlet_open, regs[0], regs[1] / 10, regs[2])
        done += 1
        time.sleep(period)
    client.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="openplc", help="PLC address")
    parser.add_argument("--port", type=int, default=502)
    parser.add_argument("--unit", type=int, default=1, help="Modbus unit id")
    parser.add_argument("--period", type=float, default=0.5, help="Seconds per cycle")
    parser.add_argument("--cycles", type=int, default=None, help="Stop after N cycles")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    run(args.host, args.port, args.unit, args.period, args.cycles)


if __name__ == "__main__":
    main()
