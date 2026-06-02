import sqlite3, time

DB = "inventory.db"

def init_db():
    with sqlite3.connect(DB) as cx:
        cx.execute("""CREATE TABLE IF NOT EXISTS devices (
            mac TEXT PRIMARY KEY,
            ip TEXT, hostname TEXT, vendor TEXT,
            device_type TEXT, open_ports TEXT, os_guess TEXT,
            first_seen INTEGER, last_seen INTEGER
        )""")

def upsert(mac, ip, hostname, vendor, device_type, open_ports, os_guess):
    ts = int(time.time())
    with sqlite3.connect(DB) as cx:
        existing = cx.execute("SELECT first_seen FROM devices WHERE mac=?", (mac,)).fetchone()
        first = existing[0] if existing else ts
        cx.execute("""INSERT INTO devices VALUES(?,?,?,?,?,?,?,?,?)
            ON CONFLICT(mac) DO UPDATE SET ip=excluded.ip,hostname=excluded.hostname,
            vendor=excluded.vendor,device_type=excluded.device_type,
            open_ports=excluded.open_ports,os_guess=excluded.os_guess,last_seen=excluded.last_seen""",
            (mac, ip, hostname, vendor, device_type, open_ports, os_guess, first, ts))

def get_all():
    with sqlite3.connect(DB) as cx:
        cx.row_factory = sqlite3.Row
        return [dict(r) for r in cx.execute("SELECT * FROM devices ORDER BY ip").fetchall()]
