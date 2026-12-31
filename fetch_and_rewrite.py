import os, json, hashlib, time
import feedparser, requests

FEEDS = {
    "TRT Haber": "https://www.trthaber.com/sondakika_articles.rss",
    "BBC Türkçe": "https://feeds.bbci.co.uk/turkce/rss.xml",
    "AA": "https://www.aa.com.tr/tr/rss/default?cat=guncel",
}
PER_FEED = 5
MAX_ITEMS = 120
API_KEY = os.environ["LLM_API_KEY"]
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")

PROMPT = (
    "Aşağıdaki haber başlığı ve özetine dayanarak, bilgi eklemeden 2 cümlelik özgün, "
    "tarafsız ve analitik bir Türkçe yorum yaz. Kaynakta olmayan hiçbir iddiada bulunma. "
    "Ayrıca 3 etiket öner. Yanıtı yalnızca JSON olarak ver: "
    '{"yorum": "...", "etiketler": ["a","b","c"]}'
)

def rewrite(title, summary):
    r = requests.post(
        f"{BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": f"Başlık: {title}\nÖzet: {summary}"},
            ],
            "temperature": 0.4,
        },
        timeout=60,
    )
    r.raise_for_status()
    txt = r.json()["choices"][0]["message"]["content"].strip()
    txt = txt.replace("```json", "").replace("```", "").strip()
    return json.loads(txt)

def main():
    try:
        old = json.load(open("news.json", encoding="utf-8"))
    except Exception:
        old = []
    seen = {i["id"] for i in old}
    new = []
    for source, url in FEEDS.items():
        for e in feedparser.parse(url).entries[:PER_FEED]:
            link = e.get("link", "")
            _id = hashlib.md5(link.encode()).hexdigest()
            if _id in seen:
                continue
            title = e.get("title", "")
            summary = e.get("summary", "")[:600]
            try:
                ai = rewrite(title, summary)
            except Exception as ex:
                print("hata:", ex)
                continue
            new.append({
                "id": _id, "baslik": title, "kaynak": source, "link": link,
                "tarih": e.get("published", ""),
                "yorum": ai.get("yorum", ""), "etiketler": ai.get("etiketler", []),
                "eklendi": int(time.time()),
            })
            time.sleep(1)
    items = sorted(new + old, key=lambda x: x["eklendi"], reverse=True)[:MAX_ITEMS]
    json.dump(items, open("news.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(new), "yeni haber")

main()
