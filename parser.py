import html
import json
import re
import ssl
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

# Самое раннее (максимальное) время в РФ — Камчатский край / Чукотка (UTC+12)
KAMCHATKA_TZ = timezone(timedelta(hours=12))

RSS_FEEDS = [
    ("Крипто и финансы", "https://forklog.com"),
    ("Технологии и ИИ", "https://habr.com"),
    ("Экономика", "https://rbc.ru"),
    ("Игры", "https://igromania.ru"),
]


def clean_text(raw_text):
    if not raw_text:
        return ""
    text = html.unescape(raw_text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 190:
        text = text[:187].rsplit(" ", 1)[0] + "..."
    return text


def fetch_rss(category, url, now_iso, limit=3):
    items = []
    ctx = ssl._create_unverified_context()
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15, context=ctx) as resp:
            xml_data = resp.read()
        root = ET.fromstring(xml_data)
        for item in root.findall(".//item")[:limit]:
            title = clean_text(item.findtext("title"))
            link = (item.findtext("link") or "").strip()
            desc = clean_text(item.findtext("description"))
            if title and link:
                items.append(
                    {
                        "category": category,
                        "title": title,
                        "summary": desc or "Подробности читайте в полном материале по ссылке.",
                        "link": link,
                        "time": now_iso,
                    }
                )
    except Exception as e:
        print(f"Ошибка загрузки {category}: {e}")
    return items


def main():
    now_kamchatka = datetime.now(KAMCHATKA_TZ)
    now_iso = now_kamchatka.isoformat(timespec="seconds")

    all_items = []
    for category, feed_url in RSS_FEEDS:
        all_items.extend(fetch_rss(category, feed_url, now_iso, limit=3))

    output = {
        "meta": {
            "updated_at": now_iso,
            "source": "https://forklog.com",
            "timezone": "UTC+12 (Камчатка)",
        },
        "items": all_items,
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Готово! Записано новостей: {len(all_items)}. Время (UTC+12): {now_iso}")


if __name__ == "__main__":
    main()
