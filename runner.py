"""Esecuzione singola (per GitHub Actions): legge le fonti, pubblica su Discord via API REST, salva lo stato."""
import asyncio, calendar, hashlib, html, json, logging, os, re, time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import aiohttp
import feedparser

import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("gdf")

TOKEN = os.environ["DISCORD_TOKEN"]
GUILD_ID = os.environ["GUILD_ID"].strip()
MAX_AGE_HOURS = int(os.getenv("MAX_AGE_HOURS", "48"))
PER_CHANNEL = 8        # massimo per canale a ogni esecuzione (il resto arriva alla successiva)
PER_RUN = 40           # massimo totale a ogni esecuzione
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state", "seen.json")
API = "https://discord.com/api/v10"
ROME = ZoneInfo("Europe/Rome")
UA = {"User-Agent": "Mozilla/5.0 (compatible; GdfNewsBot/1.0)"}


@dataclass
class Item:
    title: str
    link: str
    summary: str
    source: str
    published: datetime
    hint: str | None
    strict: bool
    force: bool
    educational: bool


def clean(t):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(t or ""))).strip()


def sha(s):
    return hashlib.sha1(s.encode()).hexdigest()


def norm_title(t):
    return "t" + sha(re.sub(r"[^a-z0-9]+", "", t.lower())[:90])


def classify(it: Item):
    text = f"{it.title} {it.summary}".lower()
    core = any(k in text for k in config.CORE)
    if it.educational:
        return "approfondimenti"
    if it.force and it.hint:
        return it.hint
    scores = {k: sum(kw in text for kw in m["keywords"]) for k, m in config.TOPICS.items()}
    if it.strict and not core:
        return None
    best = max(scores, key=scores.get)
    if it.hint and scores.get(it.hint, 0) >= scores[best]:
        return it.hint
    if scores[best] > 0:
        return best
    return it.hint if core else None


def is_flash(it: Item):
    text = f"{it.title} {it.summary}".lower()
    recent = datetime.now(timezone.utc) - it.published < timedelta(hours=6)
    return recent and any(k in text for k in config.BREAKING)


async def fetch_feed(session, src, sem):
    async with sem:
        try:
            async with session.get(src["url"]) as r:
                if r.status != 200:
                    raise RuntimeError(f"HTTP {r.status}")
                raw = await r.read()
            parsed = await asyncio.to_thread(feedparser.parse, raw)
            if not parsed.entries and parsed.bozo:
                raise RuntimeError("feed non valido")
        except Exception as e:
            log.warning("FONTE NON RAGGIUNGIBILE %s: %s", src["name"], e)
            return []
        await asyncio.sleep(0.5)
    out = []
    for e in parsed.entries:
        t = e.get("published_parsed") or e.get("updated_parsed")
        pub = datetime.fromtimestamp(calendar.timegm(t), tz=timezone.utc) if t else datetime.now(timezone.utc)
        title = clean(e.get("title", ""))
        source = (e.get("source") or {}).get("title") or src["name"]
        if title.endswith(f" - {source}"):
            title = title[: -len(source) - 3]
        summary = "" if "news.google.com" in src["url"] else clean(e.get("summary", ""))[:400]
        if title and e.get("link"):
            out.append(Item(title, e["link"], summary, source, pub, src["hint"], src["strict"],
                            src["force"], src["educational"]))
    return out


class Discord:
    def __init__(self, session):
        self.s = session
        self.h = {"Authorization": f"Bot {TOKEN}",
                  "User-Agent": "DiscordBot (https://github.com/gdf-news-bot, 1.0)"}

    async def call(self, method, path, **kw):
        for _ in range(4):
            async with self.s.request(method, API + path, headers=self.h, **kw) as r:
                if r.status == 429:
                    wait = (await r.json()).get("retry_after", 2)
                    await asyncio.sleep(float(wait) + 0.5)
                    continue
                if r.status >= 400:
                    raise RuntimeError(f"Discord {r.status}: {(await r.text())[:200]}")
                return await r.json() if r.status != 204 else None
        raise RuntimeError("troppi 429")

    async def ensure_channels(self):
        chans = await self.call("GET", f"/guilds/{GUILD_ID}/channels")
        cat = next((c for c in chans if c["type"] == 4 and "polizia valutaria" in c["name"].casefold()), None)
        if not cat:
            cat = await self.call("POST", f"/guilds/{GUILD_ID}/channels", json={"name": config.CATEGORY, "type": 4})
        slug = lambda n: n.split("-", 1)[1] if "-" in n else n
        existing = {slug(c["name"]): c["id"] for c in chans if c["type"] == 0}
        out = {}
        for key, meta in config.TOPICS.items():
            s = slug(meta["channel"])
            if s not in existing:
                c = await self.call("POST", f"/guilds/{GUILD_ID}/channels", json={
                    "name": meta["channel"], "type": 0, "parent_id": cat["id"], "topic": meta["desc"][:1000]})
                existing[s] = c["id"]
                await asyncio.sleep(1)
            out[key] = existing[s]
        return out

    async def send(self, channel_id, it: Item, topic, flash=False, tag=None):
        meta = config.TOPICS[topic]
        emb = {"title": it.title[:250], "url": it.link, "color": 0xE74C3C if flash else meta["color"],
               "timestamp": it.published.isoformat(), "footer": {"text": it.source[:100]}}
        if it.summary:
            emb["description"] = it.summary[:3900]
        if tag:
            emb["author"] = {"name": f"Tema: {tag}"}
        await self.call("POST", f"/channels/{channel_id}/messages", json={"embeds": [emb]})
        await asyncio.sleep(1.2)


def load_state():
    try:
        with open(STATE) as f:
            return json.load(f)
    except Exception:
        return {"seen": {}, "heartbeat": ""}


def save_state(st):
    cutoff = time.time() - 45 * 86400
    st["seen"] = {k: v for k, v in st["seen"].items() if v > cutoff}
    st["heartbeat"] = datetime.now(ROME).strftime("%Y-%m-%d")   # almeno un commit al giorno
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w") as f:
        json.dump(st, f)


async def main():
    st = load_state()
    seen = st["seen"]
    async with aiohttp.ClientSession(headers=UA, timeout=aiohttp.ClientTimeout(total=25)) as session:
        d = Discord(session)
        channels = await d.ensure_channels()
        sem = asyncio.Semaphore(4)
        results = await asyncio.gather(*(fetch_feed(session, s, sem) for s in config.SOURCES))
        items = sorted((i for r in results for i in r), key=lambda i: i.published)
        now = datetime.now(timezone.utc)
        counts, total = {}, 0
        for it in items:
            k1, k2 = sha(it.link), norm_title(it.title)
            if k1 in seen or k2 in seen:
                continue
            max_age = timedelta(days=30) if it.educational else timedelta(hours=MAX_AGE_HOURS)
            topic = classify(it) if now - it.published <= max_age else None
            if not topic:
                seen[k1] = seen[k2] = time.time()
                continue
            if counts.get(topic, 0) >= PER_CHANNEL or total >= PER_RUN:
                continue   # resta "non visto": sara' pubblicato alla prossima esecuzione
            try:
                await d.send(channels[topic], it, topic)
                if is_flash(it) and topic != "ultime-ore":
                    await d.send(channels["ultime-ore"], it, topic, flash=True, tag=config.TOPICS[topic]["channel"])
            except Exception as e:
                log.error("Invio fallito (%s): %s", topic, e)
                continue
            seen[k1] = seen[k2] = time.time()
            counts[topic] = counts.get(topic, 0) + 1
            total += 1
        log.info("Pubblicate %d notizie: %s", total, counts)
    save_state(st)


asyncio.run(main())
