# Phase 1 — Process, PLC and HMI

## The process

A crude-oil storage tank (10 m) at a pumping station:

- an **inlet valve** lets crude in from the upstream line (+2 cm/s),
- a **transfer pump** sends crude to the export pipeline (−5 cm/s, ~250 m³/h, ~25 bar),
- the **PLC** starts the pump above `sp_high` (800 cm) and stops it below `sp_low` (200 cm),
- an **overfill protection** closes the inlet valve at `sp_hh` (950 cm).

Normal operation is a steady cycle: the level rises to 800 cm, the pump starts, the level falls
to 200 cm, the pump stops, and so on.

## Components

| Purdue level | Component | Location in repo |
|---|---|---|
| 0 — Process | Python simulator (tank, pump, valve, sensors) | `process/` |
| 1 — Control | OpenPLC running `pump_station.st` | `plc/` |
| 2 — Supervisory | FUXA HMI | `hmi/` |

## Run it

Requirements: a Linux VM (e.g. on Proxmox) with Docker and Docker Compose.

```bash
git clone https://github.com/yoyorapidoo/petroguard.git
cd petroguard
docker compose up -d --build
```

The first build of OpenPLC takes several minutes.

### 1. Load the PLC program

1. Open `http://<vm-ip>:8080` and log in to OpenPLC (default `openplc` / `openplc`, **change it**).
2. **Programs → Upload Program** → select `plc/pump_station.st` → compile.
3. **Dashboard → Start PLC**.

### 2. Check the simulator

```bash
docker logs -f process-simulator
```

You should see the level moving and the pump switching on and off.

### 3. Build the HMI

1. Open `http://<vm-ip>:1881`.
2. **Connections → Add device**: type *Modbus TCP*, address `openplc`, port `502`, unit id `1`.
3. Add tags from [`modbus-map.md`](modbus-map.md) (coils 0–3, holding registers 1024–1026 and 1034–1036).
4. Draw the view: tank with level, pump and valve indicators, pressure and flow values,
   alarm lamps, and input fields for the three setpoints.
5. **Save the project** and export it to `hmi/petroguard-hmi.json` so it is versioned.

## Tests

The physical model and the control logic are tested without Docker:

```bash
pip install pytest
pytest process/
```
