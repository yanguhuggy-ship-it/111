#!/usr/bin/env python3
"""Fetch public RSS headlines and regenerate the PCL2 Custom.xaml news cards."""
from datetime import datetime, timezone
from html import unescape
from xml.sax.saxutils import escape, quoteattr
import re
import feedparser

FLAG = {
    "cn": "https://flagcdn.com/w80/cn.png",
    "hk": "https://flagcdn.com/w80/hk.png",
    "mo": "https://flagcdn.com/w80/mo.png",
    "kmt": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1b/Kuomintang_logo.svg/80px-Kuomintang_logo.svg.png",
    "tw": "https://flagcdn.com/w80/tw.png",
}
SECTIONS = [
    {
        "key": "cn", "title": "中华人民共和国新闻 · MAINLAND CHINA",
        "hint": "中华人民共和国 · 综合新闻", "flag": FLAG["cn"],
        "feeds": [
            ("新华网·时政", "https://www.xinhuanet.com/politics/news_politics.xml"),
            ("新华网·台湾频道", "https://www.xinhuanet.com/tw/news_tw.xml"),
        ],
    },
    {
        "key": "hk", "title": "香港新闻 · HONG KONG",
        "hint": "香港特别行政区 · 本地新闻", "flag": FLAG["hk"],
        "feeds": [
            ("香港电台·本地", "https://rthk.hk/rthk/news/rss/c_expressnews_clocal.xml"),
            ("香港电台·大中华", "https://rthk.hk/rthk/news/rss/c_expressnews_greaterchina.xml"),
        ],
    },
    {
        "key": "mo", "title": "澳门新闻 · MACAO",
        "hint": "澳门特别行政区 · 新闻资讯", "flag": FLAG["mo"],
        "feeds": [
            ("澳门新闻局", "https://govinfohub.gcs.gov.mo/api/rss/n/zh-hant"),
        ],
    },
    {
        "key": "kmt", "title": "中国国民党新闻 · KUOMINTANG",
        "hint": "中国国民党 · 相关公开报道", "flag": FLAG["kmt"],
        "feeds": [
            ("国民党相关新闻", "https://news.google.com/rss/search?q=site%3Akmt.org.tw+%E4%B8%AD%E5%9C%8B%E5%9C%8B%E6%B0%91%E9%BB%A8&hl=zh-TW&gl=TW&ceid=TW%3Azh-Hant"),
        ],
    },
    {
        "key": "tw", "title": "TAIWAN NEWS · 台湾新闻",
        "hint": "台湾新闻 · 综合与社会资讯", "flag": FLAG["tw"],
        "feeds": [
            ("中央社·政治", "https://feeds.feedburner.com/rsscna/politics"),
            ("中央社·地方", "https://feeds.feedburner.com/rsscna/local"),
            ("Taiwan News", "https://www.taiwannews.com.tw/rss"),
        ],
    },
]
# The user requested that DPP not be a primary focus. This conservative title filter
# omits headlines explicitly centered on DPP, without filtering every story that merely
# mentions Taiwan politics in its body/summary.
DPP_TITLE_TERMS = ("民進黨", "民进党", "民主進步黨", "民主进步党", "DPP")

def clean(value, limit=160):
    value = unescape(re.sub(r"<[^>]+>", " ", value or ""))
    value = re.sub(r"\s+", " ", value).strip()
    return value[:limit] + ("…" if len(value) > limit else "")

def get_items(section):
    collected, seen = [], set()
    for source, url in section["feeds"]:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                title = clean(entry.get("title", ""), 100)
                link = entry.get("link", "").strip()
                if not title or not link or link in seen:
                    continue
                if section["key"] == "kmt":
                    # Keep only headlines that clearly concern KMT / Kuomintang.
                    haystack = title.lower()
                    if not any(term in haystack for term in ("國民黨", "国民党", "kuomintang", "kmt")):
                        continue
                if any(term.casefold() in title.casefold() for term in DPP_TITLE_TERMS):
                    continue
                seen.add(link)
                summary = clean(entry.get("summary", "") or entry.get("description", ""), 115)
                parsed = entry.get("published_parsed") or entry.get("updated_parsed")
                date_text = datetime(*parsed[:6]).strftime("%m-%d %H:%M") if parsed else ""
                info = " · ".join(x for x in (source, date_text, summary) if x)
                collected.append((title, link, info))
        except Exception as exc:
            print(f"[WARN] Feed failed: {source}: {exc}")
    return collected[:6]

def card(section):
    rows = get_items(section)
    body = [
        f'<local:MyCard Title={quoteattr(section["title"])} Margin="0,0,0,15" CanSwap="True" IsSwapped="False">',
        '    <StackPanel Margin="20,24,20,18">',
        f'        <local:MyHint Theme="Blue" Text={quoteattr(section["hint"])} />',
    ]
    if not rows:
        fallback = {
            "cn": "https://www.xinhuanet.com/",
            "hk": "https://news.rthk.hk/rthk/ch/",
            "mo": "https://www.gcs.gov.mo/",
            "kmt": "https://www.kmt.org.tw/",
            "tw": "https://www.taiwannews.com.tw/",
        }[section["key"]]
        body.append(
            f'        <local:MyListItem Margin="-5,5,-5,5" Logo={quoteattr(section["flag"])} '
            f'Title="暂时无法读取 RSS，请打开来源网站" Info="订阅源可能暂时不可用；下次定时任务会重试" '
            f'Type="Clickable" EventType="打开网页" EventData={quoteattr(fallback)} />'
        )
    else:
        for title, link, info in rows:
            body.append(
                f'        <local:MyListItem Margin="-5,3,-5,5" Logo={quoteattr(section["flag"])} '
                f'Title={quoteattr(title)} Info={quoteattr(info or "点击阅读原文")} '
                f'Type="Clickable" EventType="打开网页" EventData={quoteattr(link)} />'
            )
    body += ['    </StackPanel>', '</local:MyCard>']
    print(f'[OK] {section["key"]}: {len(rows)} headlines')
    return "\n".join(body)

def main():
    path = "Custom.xaml"
    text = open(path, encoding="utf-8").read()
    start = "<!-- NEWS_SECTIONS_START -->"
    end = "<!-- NEWS_SECTIONS_END -->"
    if start not in text or end not in text:
        raise SystemExit("News section markers not found in Custom.xaml")
    generated = "\n".join(card(s) for s in SECTIONS)
    text = text[:text.index(start)] + start + "\n" + generated + "\n" + text[text.index(end):]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("Updated Custom.xaml at", datetime.now(timezone.utc).isoformat())

if __name__ == "__main__":
    main()
