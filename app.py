import argparse, os
from dotenv import load_dotenv
from scanner.nmap_scan import scan_subnet
from scanner.db import init_db
from scanner.web import create_app

load_dotenv()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scan", metavar="SUBNET", help="Scan subnet and start web UI")
    parser.add_argument("--scan-only", metavar="SUBNET", help="Scan only, no web UI")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()

    init_db()

    subnet = args.scan or args.scan_only or os.getenv("SUBNET", "192.168.1.0/24")
    if args.scan or args.scan_only:
        print(f"[+] Scanning {subnet}...")
        count = scan_subnet(subnet)
        print(f"[+] Found {count} devices")

    if not args.scan_only:
        app = create_app()
        print(f"[+] Dashboard at http://localhost:{args.port}")
        app.run(host="0.0.0.0", port=args.port)

if __name__ == "__main__":
    main()
