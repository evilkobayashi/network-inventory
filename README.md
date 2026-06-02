# network-inventory

Auto-discovery network inventory tool. Scans your LAN with nmap, identifies devices by MAC vendor, hostname, and open ports, stores results in SQLite, and presents a searchable web dashboard.

## Problem

Most IT departments manage their network inventory in spreadsheets that are always out of date. When a new device appears on the network or an old one goes away, nobody updates the sheet. network-inventory auto-discovers and tracks everything on the LAN continuously.

## Features

- Auto-scans subnets via nmap (host discovery + OS fingerprinting + port scan)
- Identifies device type by MAC OUI (router, printer, phone, PC, IoT, unknown)
- Stores hostname, IP, MAC, vendor, open ports, OS guess, first/last seen
- Web dashboard with search, filter by device type, export to CSV
- Tracks IP changes per device (same MAC, different IP)
- Scheduled rescan — runs daily or on-demand
- REST API for integration with other tools (CMDB, SIEM)

## Dashboard

```
Network Inventory — 192.168.1.0/24 — Last scan: 5 min ago — 47 devices

DEVICE              IP              MAC               VENDOR          TYPE     PORTS
router-main         192.168.1.1     A4:A2:22:xx:xx:xx  TP-Link         Router   80,443,22
NAS-backup          192.168.1.5     00:11:32:xx:xx:xx  Synology        NAS      5000,22,445
HP-LaserJet-M404    192.168.1.20    3C:D9:2B:xx:xx:xx  HP              Printer  9100,80
ESP32-sensor-01     192.168.1.101   CC:50:E3:xx:xx:xx  Espressif       IoT      1883
```

## Quick start

```bash
git clone https://github.com/evilkobayashi/network-inventory
cd network-inventory
pip install -r requirements.txt
# install nmap: sudo apt install nmap
cp .env.example .env
python app.py --scan 192.168.1.0/24   # first scan + start web UI
```

## Scheduled scan (cron)

```bash
# scan every 6 hours
0 */6 * * * cd /opt/network-inventory && python app.py --scan-only 192.168.1.0/24
```

## API

```
GET /api/devices           — all devices (JSON)
GET /api/devices?type=IoT  — filter by type
GET /api/devices/export    — CSV download
POST /api/scan             — trigger manual scan
```

## Real-world use cases

- **Schools**: track lab PCs, tablets, and projectors — detect unauthorized devices
- **Small offices**: always-current asset inventory without manual effort
- **Security**: spot unknown devices on the network immediately
- **ISPs**: quick scan of customer CPE networks during support calls

## Requirements

- Python 3.10+
- nmap installed (`apt install nmap` / `winget install nmap`)
- Root/sudo for OS fingerprinting (optional — host discovery works unprivileged)

## Stack

`Python` `nmap` `Flask` `SQLite` `MAC OUI lookup` `Docker`
