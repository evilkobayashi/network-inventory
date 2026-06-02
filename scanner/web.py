from flask import Flask, jsonify, render_template_string
from scanner.db import get_all
import csv, io
from flask import Response

TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>Network Inventory</title>
<style>
body{background:#0d1117;color:#c9d1d9;font-family:monospace;padding:2rem}
h1{color:#39d353}
input{background:#161b22;border:1px solid #30363d;color:#c9d1d9;padding:6px 12px;border-radius:4px;width:300px}
table{width:100%;border-collapse:collapse;margin-top:1rem}
th{color:#8b949e;text-align:left;padding:8px;border-bottom:1px solid #21262d}
td{padding:8px;border-bottom:1px solid #161b22;font-size:13px}
.type{color:#58a6ff}
</style></head><body>
<h1>Network Inventory</h1>
<input id="q" placeholder="Search..." oninput="filter()">
<table id="tbl">
<tr><th>IP</th><th>Hostname</th><th>MAC</th><th>Vendor</th><th>Type</th><th>Ports</th><th>Last seen</th></tr>
{% for d in devices %}
<tr>
<td>{{d.ip}}</td><td>{{d.hostname}}</td><td>{{d.mac}}</td>
<td>{{d.vendor}}</td><td class="type">{{d.device_type}}</td>
<td>{{d.open_ports}}</td><td>{{d.last_seen}}</td>
</tr>{% endfor %}
</table>
<script>
function filter(){
  const q=document.getElementById("q").value.toLowerCase();
  document.querySelectorAll("#tbl tr:not(:first-child)").forEach(r=>{
    r.style.display=r.innerText.toLowerCase().includes(q)?"":"none";
  });
}
</script></body></html>"""

def create_app():
    app = Flask(__name__)

    @app.route("/")
    def index():
        return render_template_string(TEMPLATE, devices=get_all())

    @app.route("/api/devices")
    def api_devices():
        return jsonify(get_all())

    @app.route("/api/devices/export")
    def export():
        devices = get_all()
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=devices[0].keys() if devices else [])
        w.writeheader(); w.writerows(devices)
        return Response(buf.getvalue(), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=inventory.csv"})

    return app
