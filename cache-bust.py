
from pathlib import Path
import time
import re

# LOKRO Website
WEB_ROOT = Path("/var/www/lokro.dev")
ASSETS = [
    "/assets/site.css",
    "/assets/site.js"
]

# Neuer Cache-Buster
version = str(int(time.time()))

# HTML-Dateien durchsuchen
for html_file in WEB_ROOT.rglob("*.html"):
    content = html_file.read_text(encoding="utf-8")

    for asset in ASSETS:
        pattern = re.escape(asset) + r"(\?v=[^\"']*)?"
        content = re.sub(
            pattern,
            asset + "?v=" + version,
            content
        )

    html_file.write_text(content, encoding="utf-8")
    print(f"[UPDATED] {html_file}")

print(f"\nLOKRO Cache-Buster aktualisiert: {version}")

