import json, os, urllib.request, urllib.error
from datetime import datetime, timezone

OUT = "status.json"
now = datetime.now(timezone.utc).isoformat()
token = os.environ.get("ALERTS_API_TOKEN", "").strip()

def save(data):
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if not token:
    save({
        "connected": False,
        "checkedAt": now,
        "localStatus": "unknown",
        "oblastStatus": "unknown",
        "note": "Для автоматичного моніторингу адміністратор має додати ALERTS_API_TOKEN у GitHub Secrets."
    })
    raise SystemExit(0)

request = urllib.request.Request(
    "https://api.alerts.in.ua/v1/alerts/active.json",
    headers={"Authorization": f"Bearer {token}", "User-Agent": "KamyanetsCommunityAlertMonitor/1.0"}
)
try:
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    alerts = payload.get("alerts", []) if isinstance(payload, dict) else []
    local = []
    oblast = []
    for alert in alerts:
        title = str(alert.get("location_title", "")).lower().replace("’", "'").replace("ʼ", "'")
        kind = str(alert.get("location_type", "")).lower()
        if "кам'янець-подільськ" in title and kind in ("city", "hromada"):
            local.append(alert)
        if "хмельницьк" in title and kind == "oblast":
            oblast.append(alert)
    local_status = "active" if local else "clear"
    oblast_status = "active" if oblast else "clear"
    save({
        "connected": True,
        "checkedAt": now,
        "localStatus": local_status,
        "oblastStatus": oblast_status,
        "localAlerts": len(local),
        "oblastAlerts": len(oblast),
        "note": "Статус сформовано за активними записами API alerts.in.ua. Відсутність запису не гарантує відсутності небезпеки; керуйтеся офіційними сигналами та вказівками влади."
    })
except Exception as exc:
    save({
        "connected": False,
        "checkedAt": now,
        "localStatus": "unknown",
        "oblastStatus": "unknown",
        "note": "Не вдалося оновити дані API. Перевірте токен і доступність сервісу."
    })
    raise
