import html, json, re
from datetime import datetime, timezone
from pathlib import Path

manifest = Path("events.json")
if not manifest.exists():
    raise SystemExit(0)
events = json.loads(manifest.read_text(encoding="utf-8"))
now = datetime.now(timezone.utc)
changed = False
for item in events:
    expiry = datetime.fromisoformat(item["expires_utc"].replace("Z", "+00:00"))
    target = Path("site") / item["slug"] / "index.html"
    if expiry <= now and item.get("status") not in {"expired", "removed"}:
        title = html.escape(item.get("title", "Event schedule"))
        target.parent.mkdir(parents=True, exist_ok=True)
        expired = "<!doctype html><html><head><meta charset='utf-8'><meta name='robots' content='noindex,nofollow,noarchive'><meta name='viewport' content='width=device-width,initial-scale=1'><title>Schedule expired</title><style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#071d36;color:white;font-family:Arial,sans-serif;text-align:center;text-transform:uppercase}main{padding:40px}h1{color:#14a8e0}</style></head><body><main><h1>Event schedule expired</h1><p>" + title + "</p><p>This link is no longer active.</p></main></body></html>"
        target.write_text(expired, encoding="utf-8")
        for view in ("live", "ics", "full", "documents", "images", "pdfs"):
            page = target.parent / view / "index.html"
            if page.is_file():
                page.write_text(expired, encoding="utf-8")
        attachments = target.parent / 'attachments'
        if attachments.is_dir() and not attachments.is_symlink():
            for path in attachments.iterdir():
                if re.fullmatch(r'[0-9a-f]{64}\.(?:png|jpg|webp|gif|pdf)', path.name) and path.is_file():
                    path.unlink()
        item["status"] = "expired"
        changed = True
if changed:
    manifest.write_text(json.dumps(events, indent=2), encoding="utf-8")
