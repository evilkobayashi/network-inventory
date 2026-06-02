import nmap, os, requests
from scanner.db import upsert

OUI_CACHE: dict[str, str] = {}

def _vendor(mac: str) -> str:
    prefix = mac.upper().replace(":", "")[:6]
    if prefix in OUI_CACHE:
        return OUI_CACHE[prefix]
    try:
        r = requests.get(f"https://api.macvendors.com/{mac}", timeout=3)
        vendor = r.text.strip() if r.status_code == 200 else "Unknown"
    except Exception:
        vendor = "Unknown"
    OUI_CACHE[prefix] = vendor
    return vendor

def _classify(vendor: str, ports: list[int]) -> str:
    v = vendor.lower()
    if any(x in v for x in ["cisco", "ubiquiti", "tp-link", "netgear", "mikrotik"]):
        return "Router/Switch"
    if any(x in v for x in ["synology", "qnap", "western digital"]):
        return "NAS"
    if any(x in v for x in ["hp", "canon", "brother", "epson", "ricoh"]):
        return "Printer"
    if any(x in v for x in ["espressif", "arduino", "raspberry"]):
        return "IoT"
    if 1883 in ports:
        return "IoT"
    return "PC/Server"

def scan_subnet(subnet: str) -> int:
    ports = os.getenv("SCAN_PORTS", "22,80,443,8080,9000,1883")
    nm = nmap.PortScanner()
    nm.scan(hosts=subnet, arguments=f"-sn -PE --open -p {ports}")
    count = 0
    for host in nm.all_hosts():
        if nm[host].state() != "up":
            continue
        addrs = nm[host].get("addresses", {})
        ip  = addrs.get("ipv4", host)
        mac = addrs.get("mac", "").lower() or "unknown"
        hostname = nm[host].hostname() or ip
        open_ports = [p for p in nm[host].all_tcp() if nm[host].tcp(p)["state"] == "open"]
        vendor = _vendor(mac) if mac != "unknown" else "Unknown"
        dtype  = _classify(vendor, open_ports)
        os_guess = ""
        if "osmatch" in nm[host] and nm[host]["osmatch"]:
            os_guess = nm[host]["osmatch"][0].get("name", "")
        upsert(mac, ip, hostname, vendor, dtype, ",".join(str(p) for p in open_ports), os_guess)
        count += 1
    return count
