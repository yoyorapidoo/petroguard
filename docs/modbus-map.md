# Modbus register map

OpenPLC exposes its memory over Modbus TCP (port 502, unit id 1).

| Tag | PLC address | Modbus object | Modbus address | Access | Unit | Written by |
|---|---|---|---|---|---|---|
| `pump` | `%QX0.0` | Coil | 0 | R/W | bool | PLC |
| `inlet_valve` | `%QX0.1` | Coil | 1 | R/W | bool | PLC |
| `alarm_high` | `%QX0.2` | Coil | 2 | R/W | bool | PLC |
| `alarm_low` | `%QX0.3` | Coil | 3 | R/W | bool | PLC |
| `level` | `%MW0` | Holding register | 1024 | R/W | cm (0–1000) | Simulator |
| `pressure` | `%MW1` | Holding register | 1025 | R/W | 0.1 bar | Simulator |
| `flow` | `%MW2` | Holding register | 1026 | R/W | m³/h | Simulator |
| `sp_high` | `%MW10` | Holding register | 1034 | R/W | cm (default 800) | HMI / operator |
| `sp_low` | `%MW11` | Holding register | 1035 | R/W | cm (default 200) | HMI / operator |
| `sp_hh` | `%MW12` | Holding register | 1036 | R/W | cm (default 950) | HMI / operator |

## Security note

Modbus TCP has **no authentication and no encryption**: any host that can reach port 502
can read every value and write every coil and setpoint. This is the weakness that the
attack scenarios of Phase 3 exploit and that the segmentation (Phase 2) and detection
(Phase 4) aim to contain.

## Lab simplification

In a real plant, sensors are wired to the PLC inputs (`%IW`). Here the simulator writes the
sensor values into PLC memory words over Modbus, which keeps the lab small while preserving a
realistic control loop.
