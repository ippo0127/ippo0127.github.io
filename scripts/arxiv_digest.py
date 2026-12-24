#!/usr/bin/env python3
"""arXiv digest の材料集めと書き出し（標準ライブラリだけで動く）。

  python3 scripts/arxiv_digest.py fetch
      arXiv の RSS から、その日に発表された新着（new と cross-list）を集めて
      .cache/arxiv-candidates.json に保存し、選ぶための一覧を表示する。
      すでに data/arxiv/ に載っている論文と、改訂版（replace）は除く。

  python3 scripts/arxiv_digest.py write 2612.06409 2612.06412 ...
      fetch で集めた候補のうち、指定した arXiv 番号の論文を
      data/arxiv/<発表日>.json に書き出す。タイトル・著者は arXiv のデータをそのまま使う。
      関連する論文がない日は、番号を付けずに write だけ実行する（空のリストを書く）。
      その日のファイルがもうあるときは書かずに止まる（定期実行との重なりで上書きしないため）。置き換えるときは --force を付ける。

  python3 scripts/arxiv_digest.py fetch-week
      arXiv の過去1週間の一覧（list/<分野>/pastweek）から、data/arxiv/ にまだない発表日の新着と
      cross-list を集め、アブストラクトを arXiv API で取ってきて .cache/arxiv-week.json に保存し、日ごとに表示する。
      定期実行が抜けた日もこれで埋められる（毎日の更新はこちらを使う）。
      pastweek は新着の一覧（list/<分野>/new）より更新が遅れることがあるので、新着の一覧も見て、
      そこに出ている発表日の分も足す（replace は除く）。

  python3 scripts/arxiv_digest.py write --date 2026-12-04 2612.03001 ...
      fetch-week で集めた候補のうち、その発表日の分から指定した論文を data/arxiv/<発表日>.json に書き出す。
"""
import email.utils
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "arxiv-candidates.json"
WEEK_CACHE = ROOT / ".cache" / "arxiv-week.json"
DATA = ROOT / "data" / "arxiv"
CATEGORIES = ["hep-th", "math-ph", "math.QA", "math.GT", "math.CT", "math.AT", "cond-mat.str-el"]
NS = {"arxiv": "http://arxiv.org/schemas/atom", "dc": "http://purl.org/dc/elements/1.1/"}

ACCENTS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303", "=": "\u0304", ".": "\u0307",
           "c": "\u0327", "v": "\u030c", "u": "\u0306", "H": "\u030b", "k": "\u0328", "r": "\u030a"}
LETTERS = {"o": "ø", "O": "Ø", "aa": "å", "AA": "Å", "ae": "æ", "AE": "Æ", "oe": "œ", "OE": "Œ", "ss": "ß", "l": "ł", "L": "Ł", "i": "ı", "j": "ȷ"}


def detex(s):
    r"""TeX のアクセント記号（Jos\'e, Stefa\'nski, {\o} など）を Unicode の文字に直す。$...$ の数式の中は触らない。"""
    import unicodedata

    def base(letter):
        # \\i のように \\ の付いた文字だけ特殊文字（ı など）にする。ふつうの o は o のまま
        return LETTERS.get(letter[1:], letter[1:]) if letter.startswith("\\") else letter

    def fix(text):
        text = re.sub(r"\\([cvuHkr])\s*\{\s*(\\?[A-Za-z]{1,2})\s*\}|\\([cvuHkr])\s+([A-Za-z])",
                      lambda m: base(m.group(2) or m.group(4)) + ACCENTS[m.group(1) or m.group(3)], text)
        text = re.sub(r"\{?\\(['`^\"~=.])\s*\{?\s*(\\?[A-Za-z])\}?\}?",
                      lambda m: base(m.group(2)) + ACCENTS[m.group(1)], text)
        text = re.sub(r"\{?\\(aa|AA|ae|AE|oe|OE|ss|o|O|l|L|i|j)(?![A-Za-z])\}?", lambda m: LETTERS[m.group(1)], text)
        return unicodedata.normalize("NFC", text)

    parts = s.split("$")
    return "$".join(fix(p) if i % 2 == 0 else p for i, p in enumerate(parts))


def fetch_feed(cat):
    req = urllib.request.Request(f"https://rss.arxiv.org/rss/{cat}", headers={"User-Agent": "ippo0127.github.io arXiv digest"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return ET.fromstring(r.read())


def already_listed():
    ids = set()
    for f in DATA.glob("*.json"):
        for p in json.loads(f.read_text(encoding="utf-8")).get("papers", []):
            ids.add(p["id"])
    return ids


def fetch():
    seen = already_listed()
    papers, date = {}, None
    for cat in CATEGORIES:
        channel = fetch_feed(cat).find("channel")
        pub = channel.findtext("pubDate")
        if pub:
            d = email.utils.parsedate_to_datetime(pub).date().isoformat()
            date = max(date or d, d)
        for item in channel.findall("item"):
            kind = item.findtext("arxiv:announce_type", default="", namespaces=NS)
            if kind not in ("new", "cross"):
                continue
            pid = item.findtext("link", "").rsplit("/", 1)[-1]
            if not pid or pid in seen or pid in papers:
                continue
            desc = item.findtext("description", "")
            abstract = desc.split("Abstract:", 1)[-1].strip()
            authors = [detex(a.strip()) for a in re.split(r",\s*", item.findtext("dc:creator", default="", namespaces=NS)) if a.strip()]
            papers[pid] = {
                "id": pid,
                "title": detex(" ".join(item.findtext("title", "").split())),
                "authors": authors,
                "categories": [c.text for c in item.findall("category")],
                "abstract": " ".join(abstract.split()),
            }
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps({"date": date, "papers": list(papers.values())}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"announcement date: {date}   candidates: {len(papers)}   (saved to {CACHE.relative_to(ROOT)})\n")
    for p in papers.values():
        print(f"[{p['id']}] ({', '.join(p['categories'])}) {p['title']}")
        print(f"    {', '.join(p['authors'][:6])}{' et al.' if len(p['authors']) > 6 else ''}")
        print(f"    {p['abstract'][:450]}{'…' if len(p['abstract']) > 450 else ''}\n")


def get(url):
    import time
    import urllib.error
    req = urllib.request.Request(url, headers={"User-Agent": "ippo0127.github.io arXiv digest"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            # arXiv の API は混んでいると 429 / 503 を返すので、少し待ってやり直す
            if e.code not in (429, 503) or attempt == 4:
                raise
            wait = e.headers.get("Retry-After", "")
            time.sleep(int(wait) if wait.isdigit() else 30 * (attempt + 1))
        except (TimeoutError, urllib.error.URLError):
            # 発表の直後は返事が来ないまま止まることがある（2026-12-24）ので、間を空けてやり直す
            if attempt == 4:
                raise
            time.sleep(10 * (attempt + 1))


def list_entries(sec, cat):
    """arXiv の一覧ページ（pastweek / new）の1つの節から、論文ごとの id・タイトル・著者・分野を取り出す。"""
    import html as htmllib
    for dt, dd in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", sec, re.S):
        m = re.search(r'id="(\d{4}\.\d{4,5})"', dt)
        if not m:
            continue
        title = re.search(r"<div class=.list-title[^>]*>.*?</span>(.*?)</div>", dd, re.S)
        authors = re.findall(r"<a href=[^>]*searchtype=author[^>]*>(.*?)</a>", dd)
        subjects = re.search(r"<div class=.list-subjects.>(.*?)</div>", dd, re.S)
        cats = re.findall(r"\(([a-z\-]+(?:\.[A-Za-z\-]+)?)\)", subjects.group(1)) if subjects else [cat]
        yield {
            "id": m.group(1),
            "title": detex(" ".join(htmllib.unescape(re.sub(r"<[^>]+>", "", title.group(1) if title else "")).split())),
            "authors": [detex(" ".join(htmllib.unescape(a).split())) for a in authors],
            "categories": cats or [cat],
            "abstract": "",
        }


def new_listing(cat):
    """新着の一覧（list/<分野>/new）の発表日と、新着・cross-list の論文（replace は除く）を返す。"""
    import datetime
    page = get(f"https://arxiv.org/list/{cat}/new?skip=0&show=2000")
    head = re.search(r"Showing new listings for [A-Za-z]+, (\d{1,2} [A-Za-z]+ \d{4})", page)
    if not head:
        return None, []
    date = datetime.datetime.strptime(head.group(1), "%d %B %Y").date().isoformat()
    entries = []
    for sec in re.split(r"<h3>", page)[1:]:
        if sec.lstrip().startswith(("New submissions", "Cross submissions")):
            entries += list(list_entries(sec, cat))
    return date, entries


def fetch_week():
    import datetime
    import time
    have = {f.stem for f in DATA.glob("*.json")}
    seen = already_listed()
    days = {}
    for cat in CATEGORIES:
        page = get(f"https://arxiv.org/list/{cat}/pastweek?show=2000")
        for sec in re.split(r"<h3>", page)[1:]:
            head = re.match(r"\s*([A-Za-z]{3}, \d{1,2} [A-Za-z]{3} \d{4})", sec)
            if not head:
                continue
            date = datetime.datetime.strptime(head.group(1), "%a, %d %b %Y").date().isoformat()
            if date in have:
                continue
            for p in list_entries(sec, cat):
                if p["id"] not in seen:
                    days.setdefault(date, {})[p["id"]] = p
        time.sleep(3)
        # pastweek は新着の一覧より更新が遅れることがある（2026-12-15 は定期実行が3回とも新しい発表日を見つけられなかった）ので、
        # 新着の一覧の発表日がまだなければ、そちらからも足す
        date, entries = new_listing(cat)
        if date and date not in have:
            for p in entries:
                if p["id"] not in seen:
                    days.setdefault(date, {}).setdefault(p["id"], p)
        time.sleep(3)
    ids = [pid for d in days.values() for pid in d]
    for i in range(0, len(ids), 100):
        feed = ET.fromstring(get("https://export.arxiv.org/api/query?max_results=100&id_list=" + ",".join(ids[i:i + 100])))
        atom = {"a": "http://www.w3.org/2005/Atom"}
        for entry in feed.findall("a:entry", atom):
            pid = re.sub(r"v\d+$", "", entry.findtext("a:id", "", atom).rsplit("/", 1)[-1])
            for d in days.values():
                if pid in d:
                    d[pid]["abstract"] = " ".join(entry.findtext("a:summary", "", atom).split())
        time.sleep(3)
    out = {date: list(ps.values()) for date, ps in sorted(days.items())}
    WEEK_CACHE.parent.mkdir(exist_ok=True)
    WEEK_CACHE.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    if not out:
        print("every announcement day of the past week already has a digest")
    for date, ps in out.items():
        print(f"===== announcement date: {date}   candidates: {len(ps)}\n")
        for p in ps:
            print(f"[{p['id']}] ({', '.join(p['categories'])}) {p['title']}")
            print(f"    {', '.join(p['authors'][:6])}{' et al.' if len(p['authors']) > 6 else ''}")
            print(f"    {p['abstract'][:300]}{'…' if len(p['abstract']) > 300 else ''}\n")


def write(ids):
    date = None
    force = "--force" in ids
    ids = [i for i in ids if i != "--force"]
    if ids[:1] == ["--date"]:
        date, ids = ids[1], ids[2:]
        week = json.loads(WEEK_CACHE.read_text(encoding="utf-8"))
        if date not in week:
            sys.exit(f"{date} is not among the days collected by fetch-week")
        cache = {"date": date, "papers": week[date]}
    else:
        cache = json.loads(CACHE.read_text(encoding="utf-8"))
    by_id = {p["id"]: p for p in cache["papers"]}
    missing = [i for i in ids if i not in by_id]
    if missing:
        sys.exit(f"not among today's candidates: {', '.join(missing)}")
    chosen = [{k: by_id[i][k] for k in ("id", "title", "authors", "categories")} for i in sorted(set(ids))]
    DATA.mkdir(parents=True, exist_ok=True)
    out = DATA / f"{cache['date']}.json"
    if out.exists() and not force:
        # 定期実行と手動の更新が同時に走ると、後から書いた方が先の選択を黙って上書きしてしまうので止める
        sys.exit(f"{out.relative_to(ROOT)} already exists (another run may have just written it); "
                 "check `git log` and rerun with --force to replace it")
    out.write_text(json.dumps({"date": cache["date"], "papers": chosen}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({len(chosen)} papers)")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "fetch":
        fetch()
    elif len(sys.argv) >= 2 and sys.argv[1] == "fetch-week":
        fetch_week()
    elif len(sys.argv) >= 2 and sys.argv[1] == "write":
        write(sys.argv[2:])
    else:
        sys.exit(__doc__)
