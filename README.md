# PetroGuard — OT/ICS Security Lab for an Oil Pumping Station

> 🚧 **Work in progress** — this lab is being built step by step. See the roadmap below.

PetroGuard is a fully virtual industrial cybersecurity lab simulating a crude-oil pumping station.
It is used to study how OT networks are attacked, segmented and monitored — **in an isolated lab only**.

## Goals

- Simulate a small industrial process (storage tank, pump, valves) controlled by a PLC over **Modbus TCP**.
- Segment the network following the **Purdue model** (Levels 0–3 + DMZ) with a firewall between zones.
- Reproduce common OT attack scenarios and **detect each one** with network monitoring.
- Build a **process-aware detector** that tells a sensor fault apart from a spoofed value.
- Document the security architecture using **IEC 62443** concepts (zones, conduits, security levels).

## Architecture (target)

```
 Level 3  ─ Operations      : Engineering workstation, Historian
              │  (firewall / conduit)
 Level 2  ─ Supervisory     : HMI (FUXA)
              │  (firewall / conduit)
 Level 1  ─ Control         : PLC (OpenPLC)
              │
 Level 0  ─ Process         : Simulated sensors & actuators (Python)

 Monitoring : Suricata / Zeek on a SPAN port  →  alerts dashboard
```

## Tech stack

| Area | Tools |
|---|---|
| Virtualization | Proxmox, Docker |
| PLC & HMI | OpenPLC, FUXA |
| Industrial protocol | Modbus TCP |
| Segmentation | OPNsense |
| Detection | Suricata, Zeek |
| Process simulation & detector | Python |

## Roadmap

- [ ] **Phase 1 — Process**: simulated tank/pump process + OpenPLC program + FUXA HMI — *code ready, see [docs/phase1-process.md](docs/phase1-process.md)*
- [ ] **Phase 2 — Network**: Purdue zones and firewall rules in OPNsense
- [ ] **Phase 3 — Attacks**: unauthorized Modbus writes, setpoint tampering, OT network scanning, rogue HMI
- [ ] **Phase 4 — Detection**: Suricata/Zeek rules for each scenario
- [ ] **Phase 5 — Process-aware detector**: sensor fault vs spoofed value
- [ ] **Phase 6 — Documentation**: IEC 62443 zones & conduits, results, demo video

## Repository structure

```
petroguard/
├── docs/          Architecture, IEC 62443 notes, results
├── process/       Python process simulation
├── plc/           OpenPLC programs
├── hmi/           FUXA project
├── network/       OPNsense rules, topology
├── attacks/       Attack scenarios (lab only)
└── detection/     Suricata/Zeek rules, process-aware detector
```

## Safety & ethics

Everything runs in an **isolated virtual lab**. No real industrial equipment or third-party network is ever targeted.
