#!/usr/bin/env python3
"""Tìm, nghe thử, tải nhạc nền và hiệu ứng âm thanh dùng được cho video kiếm tiền.

Chỉ nhận CC0 và CC BY, và chỉ tải khi trang gốc của bài còn ghi đúng giấy phép đó.
Chỉ dùng thư viện chuẩn của Python (3.9+).

  music_finder.py moods
  music_finder.py search --mood epic,love --sfx whoosh,applause --out DIR
  music_finder.py download --from DIR/search-xxx.json --pick 1,4,7 --out DIR
  music_finder.py credits --out DIR [--files a.mp3,b.mp3] [--edited]
"""
import argparse
import csv
import datetime
import gzip
import hashlib
import html
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

UA = "free-music-finder/1.0"
CACHE = Path(os.environ.get("FREE_MUSIC_CACHE") or Path.home() / ".cache" / "free-music-finder")
WEEK, MONTH = 7 * 86400, 30 * 86400
MAX_AUDIO = 200 * 1024 * 1024
FIELDS = ["file", "kind", "title", "artist", "license", "license_url", "page", "audio",
          "credit", "license_checked_at", "downloaded_at", "seconds", "sha256"]

# ---------------------------------------------------------------- thể loại
# strong: từ quyết định; weak: từ hỗ trợ; avoid: từ làm lệch không khí;
# an: trang thể loại tương ứng của Audionautix.
_DARK = "dark eerie unnerving aggressive horror scary creepy evil ominous suspenseful"
_FUNNY = "humorous funny silly goofy"


def _m(vi, strong, weak="", avoid="", an=""):
    return {"vi": vi, "strong": strong.split(), "weak": weak.split(),
            "avoid": avoid.split(), "an": an.split()}


MOODS = {
    "epic": _m("hùng tráng, sử thi", "epic heroic trailer triumphant powerful majestic battle",
               "orchestral orchestra brass choir intense driving action percussion adventure",
               _FUNNY + " relaxed relaxing calming bouncy grooving", "symphony soundtrack"),
    "love": _m("tình yêu, lãng mạn", "love romantic romance tender wedding valentine heartfelt intimate ballad",
               "piano strings warm sweet gentle beautiful calming relaxed acoustic uplifting",
               _DARK + " " + _FUNNY + " intense action", "ballad easy-listening"),
    "sad": _m("buồn, chia ly", "sad melancholy meloncholy sorrow grief loss mourning tragic somber",
              "piano cello violin strings slow reflective pensive emotional calming",
              _FUNNY + " bouncy bright happy uplifting grooving aggressive horror", "ballad"),
    "happy": _m("vui tươi", "happy cheerful joyful fun jolly upbeat sunny",
                "bright bouncy uplifting ukulele whistle grooving", _DARK + " somber sad intense",
                "acoustic folk"),
    "inspirational": _m("truyền cảm hứng", "inspirational inspiring inspiration uplifting hopeful hope motivational soaring",
                        "bright piano strings driving triumphant emotional", _DARK + " " + _FUNNY, "soundtrack"),
    "chill": _m("thư giãn, lo-fi, vlog", "chill lo-fi lofi laid-back mellow smooth relaxed relaxing",
                "cool calming groove grooving warm", _DARK + " intense action", "lo-fi easy-listening"),
    "ambient": _m("nhẹ nền, thiền", "ambient meditation meditative drone peaceful soothing calming atmospheric dreamy",
                  "relaxed slow pad space texture", _DARK + " " + _FUNNY + " bouncy action driving", "meditative"),
    "horror": _m("kinh dị", "horror scary creepy eerie unnerving haunting spooky evil terrifying",
                 "dark mysterious suspenseful drone", _FUNNY + " bright uplifting bouncy relaxed happy", "soundtrack"),
    "suspense": _m("hồi hộp, trinh thám", "suspense suspenseful tension tense thriller ominous crime investigation",
                   "dark mysterious driving intense", _FUNNY + " bright uplifting bouncy happy relaxed", "soundtrack"),
    "mystery": _m("bí ẩn, huyền ảo", "mysterious mystical mystery magical magic enigmatic",
                  "dark calming harp bells ethereal", _FUNNY + " aggressive grooving", "soundtrack"),
    "action": _m("hành động, rượt đuổi", "action chase fast energetic aggressive fight battle",
                 "driving intense drums epic percussion", _FUNNY + " relaxed relaxing calming somber", "hard-rock techno"),
    "funny": _m("hài hước", "funny humorous comedy silly goofy quirky whimsical playful cartoon",
                "bouncy bright pizzicato tuba", "horror unnerving somber sad intense", "other"),
    "corporate": _m("doanh nghiệp, công nghệ", "corporate technology business presentation podcast documentary modern",
                    "bright uplifting driving electronic clean synth", _DARK + " " + _FUNNY, "electronic"),
    "cinematic": _m("điện ảnh", "cinematic orchestral film movie score orchestra",
                    "strings epic emotional soundtrack piano", _FUNNY, "symphony soundtrack"),
    "jazz": _m("jazz", "jazz swing bossa lounge", "saxophone trumpet piano relaxed grooving", _DARK, "jazz acid-jazz"),
    "electronic": _m("điện tử, EDM", "electronic electronica techno house dance edm synthwave",
                     "synth synths driving grooving beat", "", "electronic techno"),
    "rock": _m("rock", "rock metal punk", "electric-guitar guitars guitar drums driving aggressive", "calming", "rock hard-rock"),
    "hiphop": _m("hip-hop", "hip-hop hiphop trap rap", "beat bass groove urban grooving", "orchestral", "hip-hop trip-hop"),
    "acoustic": _m("mộc, guitar", "acoustic folk fingerpicked acoustic-guitar country bluegrass",
                   "guitar banjo mandolin warm bright relaxed", _DARK, "acoustic folk"),
    "classical": _m("cổ điển", "classical baroque waltz sonata concerto symphony",
                    "piano strings violin harpsichord orchestra", "electronic rock", "symphony"),
    "asian": _m("Á Đông, cổ trang", "asian asia chinese china japanese japan oriental koto erhu shakuhachi",
                "flute pentatonic world bamboo", "", "ethnic"),
    "world": _m("dân tộc, du lịch", "world african ethnic tribal celtic arabic indian latin travel",
                "percussion flute drums", "", "ethnic latin"),
    "holiday": _m("Giáng sinh, lễ hội", "christmas holiday festive xmas halloween", "bells jingle choir", "", "other"),
    "game": _m("game, 8-bit", "game video-game chiptune 8-bit 8bit arcade retro", "synth bouncy electronic", "", "electronic"),
    "sting": _m("nhạc hiệu ngắn, logo, intro", "stings sting logo intro fanfare jingle", "", "", ""),
}
ALIASES = {
    "romantic": "love", "tinh yeu": "love", "lang man": "love", "hung trang": "epic", "su thi": "epic",
    "buon": "sad", "vui": "happy", "vui tuoi": "happy", "cam hung": "inspirational", "motivational": "inspirational",
    "thu gian": "chill", "lofi": "chill", "lo-fi": "chill", "vlog": "chill", "thien": "ambient", "meditation": "ambient",
    "kinh di": "horror", "hoi hop": "suspense", "trinh tham": "suspense", "bi an": "mystery", "hanh dong": "action",
    "hai huoc": "funny", "hai": "funny", "comedy": "funny", "cong nghe": "corporate", "dien anh": "cinematic",
    "edm": "electronic", "dien tu": "electronic", "hip-hop": "hiphop", "co dien": "classical", "co trang": "asian",
    "du lich": "world", "travel": "world", "giang sinh": "holiday", "christmas": "holiday", "8bit": "game",
    "intro": "sting", "nhac hieu": "sting",
}
INC_GENRES = {"2": "African", "3": "Blues", "4": "Classical", "5": "Contemporary", "6": "Disco", "7": "Electronica",
              "8": "Funk", "9": "Holiday", "10": "Horror", "11": "Jazz", "12": "Latin", "13": "Modern", "14": "Musical",
              "15": "Polka", "16": "Pop", "18": "Reggae", "19": "Rock", "20": "Silent film", "21": "Ska",
              "22": "Soundtrack", "23": "Stings", "24": "Unclassifiable", "25": "World", "26": "Urban"}

CC_BY4 = "https://creativecommons.org/licenses/by/4.0/"
CLAIM = {
    "incompetech": "Nhạc đã đăng ký Content ID. Ghi credit trong mô tả TRƯỚC, nếu bị claim thì khiếu nại là được gỡ.",
    "scottbuckley": "Hệ thống của tác giả quét mô tả video; thiếu credit là bị claim.",
    "silverman": "Cần credit trong mô tả để tránh claim.",
    "audionautix": "Cần credit trong mô tả.",
    "freesound": "Có thể bị quét nhầm nếu ai đó dùng cùng âm thanh trong bài đã đăng ký. Khiếu nại kèm link trang Freesound.",
}
HOSTS = {
    "incompetech": ("incompetech.com",), "scottbuckley": ("scottbuckley.com.au",),
    "silverman": ("silvermansound.com",), "audionautix": ("audionautix.com",), "freesound": ("freesound.org",),
}


class Problem(Exception):
    pass


def warn(msg):
    print("! " + msg, file=sys.stderr)


# ---------------------------------------------------------------- mạng + cache
_host_locks, _host_last, _guard = {}, {}, threading.Lock()


def _polite(url):
    """audionautix.com yêu cầu cách 3 giây giữa hai lượt (robots.txt)."""
    host = urllib.parse.urlsplit(url).hostname or ""
    if not host.endswith("audionautix.com"):
        return
    with _guard:
        lock = _host_locks.setdefault(host, threading.Lock())
    with lock:
        wait = _host_last.get(host, 0) + 3 - time.time()
        if wait > 0:
            time.sleep(wait)
        _host_last[host] = time.time()


def _tls():
    """Python cài từ python.org trên macOS thường thiếu chứng chỉ gốc: mượn bộ của hệ thống, vẫn xác minh đầy đủ."""
    ctx = ssl.create_default_context()
    if not ctx.cert_store_stats()["x509_ca"]:
        for bundle in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt", "/etc/pki/tls/certs/ca-bundle.crt"):
            if os.path.exists(bundle):
                ctx.load_verify_locations(bundle)
                break
    return ctx


TLS = _tls()


def fetch(url, timeout=30):
    """Trả về (nội dung, header). Thử lại một lần khi lỗi mạng tạm thời."""
    for attempt in (1, 2):
        _polite(url)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=timeout, context=TLS) as r:
                body, head = r.read(), dict((k.lower(), v) for k, v in r.headers.items())
                return (gzip.decompress(body) if head.get("content-encoding") == "gzip" else body), head
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 2:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if "CERTIFICATE_VERIFY_FAILED" in str(e):
                raise Problem("Python chưa có chứng chỉ SSL. Trên macOS, chạy file 'Install Certificates.command' "
                              "trong thư mục Applications/Python 3.x.")
            if attempt == 2:
                raise
        time.sleep(1)


def cache_path(key):
    return CACHE / (re.sub(r"[^a-z0-9]+", "-", key.lower())[:60] + "-" + hashlib.sha1(key.encode()).hexdigest()[:8] + ".json")


def cached(key, ttl, make):
    path = cache_path(key)
    old = None
    if path.exists():
        try:
            old = json.loads(path.read_text("utf-8"))
        except ValueError:
            old = None
        if old and time.time() - old["at"] < ttl:
            return old["data"]
    try:
        data = make()
    except (OSError, ValueError, KeyError) as e:
        if old:
            warn(f"{key}: không tải mới được ({e}), dùng bản lưu cũ.")
            return old["data"]
        raise
    CACHE.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps({"at": time.time(), "data": data}, ensure_ascii=False), "utf-8")
    tmp.replace(path)
    return data


def text_of(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup or ""))).strip()


def seconds_of(clock):
    total = 0
    for part in (clock or "").split(":"):
        if not part.strip().isdigit():
            return None
        total = total * 60 + int(part)
    return total or None


def track(source, title, artist, page, audio, tags, desc="", seconds=None, bpm=None, lic="by",
          license_url=CC_BY4, credit=None, kind="music"):
    return {"source": source, "kind": kind, "title": title, "artist": artist, "page": page, "audio": audio,
            "tags": [t.strip().lower() for t in tags if t and t.strip()], "desc": desc, "seconds": seconds,
            "bpm": bpm, "license": lic, "license_url": license_url, "credit": credit}


# ---------------------------------------------------------------- các kho nhạc
def load_incompetech():
    raw, _ = fetch("https://incompetech.com/music/royalty-free/pieces.json", 60)
    out = []
    for p in json.loads(raw):
        title = p["title"].strip()
        tags = (p.get("feel") or "").split(",") + (p.get("instruments") or "").split(",") + [INC_GENRES.get(str(p.get("genre")), "")]
        bpm = str(p.get("bpm") or "")
        out.append(track(
            "incompetech", title, "Kevin MacLeod",
            "https://incompetech.com/music/royalty-free/index.html?isrc=" + urllib.parse.quote(p.get("isrc") or ""),
            "https://incompetech.com/music/royalty-free/mp3-royaltyfree/" + urllib.parse.quote(p["filename"]),
            tags, text_of(p.get("description")), seconds_of(p.get("length")), int(bpm) if bpm.isdigit() and int(bpm) else None,
            credit=f'"{title}" Kevin MacLeod (incompetech.com)\nLicensed under Creative Commons: By Attribution 4.0 License\n{CC_BY4}'))
    return out


def _wp_pages(url):
    raw, head = fetch(url + "&page=1", 60)
    items = json.loads(raw)
    pages = int(head.get("x-wp-totalpages") or 1)
    if pages > 1:
        with ThreadPoolExecutor(3) as pool:
            for raw, _ in pool.map(lambda n: fetch(f"{url}&page={n}", 60), range(2, pages + 1)):
                items += json.loads(raw)
    return items


def load_scottbuckley():
    out = []
    for p in _wp_pages("https://www.scottbuckley.com.au/library/wp-json/wp/v2/posts?per_page=100&_fields=title,link,content"):
        body = p["content"]["rendered"]
        mp3 = re.search(r'href="([^"]+\.mp3)"', body)
        if not mp3 or "creativecommons.org/licenses/by/4.0" not in body:
            continue
        title = text_of(p["title"]["rendered"])
        fmt = re.search(r"Attribution format:\s*(.+?www\.scottbuckley\.com\.au)", text_of(body))
        credit = fmt.group(1) if fmt else f"'{title}' by Scott Buckley - released under CC-BY 4.0. www.scottbuckley.com.au"
        out.append(track("scottbuckley", title, "Scott Buckley", p["link"], mp3.group(1).replace("http://", "https://"),
                         [], text_of(body.split("<!--more-->")[0].split("<table")[0]), credit=credit))
    return out


def load_silverman():
    out = []
    for p in _wp_pages("https://www.silvermansound.com/wp-json/wp/v2/product?per_page=100&_fields=title,link,excerpt,class_list"):
        title = text_of(p["title"]["rendered"])
        tags = [c[len("product_tag-"):] for c in p.get("class_list", []) if c.startswith("product_tag-")]
        out.append(track("silverman", title, "Shane Ivers", p["link"], None, tags, text_of(p["excerpt"]["rendered"]),
                         credit=f"Music: {title} by Shane Ivers - https://www.silvermansound.com\n"
                                f"Licensed under Creative Commons Attribution 4.0\n{CC_BY4}"))
    return out


def load_audionautix(genre):
    page = "https://audionautix.com/free-music/" + genre
    markup = fetch(page)[0].decode("utf-8", "replace")
    out = []
    for block in markup.split('class="single-song"')[1:]:
        head = re.search(r"<h3>(.*?)(?:\((\d+:\d+)\)[^<]*)?</h3>", block, re.S)
        mp3 = re.search(r'href="(/Music/[^"]+\.mp3)"[^>]*\bdownload\b', block)
        if not head or not mp3:
            continue
        info = dict((k.lower(), text_of(v)) for k, v in re.findall(r"<td>(\w+):</td>\s*<td>(.*?)</td>", block, re.S))
        title = text_of(head.group(1))
        out.append(track("audionautix", title, "Jason Shaw", page,
                         "https://audionautix.com/Music/" + urllib.parse.quote(urllib.parse.unquote(mp3.group(1)[7:])),
                         info.get("mood", "").split(",") + [info.get("genre", ""), info.get("tempo", "")],
                         seconds=seconds_of(head.group(2)),
                         credit=f'"{title}" by Jason Shaw on Audionautix.com (https://audionautix.com)\n'
                                f"Licensed under Creative Commons Attribution 4.0\n{CC_BY4}"))
    return out


def safe_load(name, key, make):
    try:
        return cached(key, WEEK, make)
    except (OSError, ValueError, KeyError, Problem) as e:
        warn(f"Bỏ qua nguồn {name}: {e}")
        return []


def music_catalog(moods):
    pages = list(dict.fromkeys(g for m in moods for g in MOODS[m]["an"])) if moods else []
    jobs = [("incompetech", "incompetech catalog", load_incompetech),
            ("scottbuckley", "scottbuckley catalog", load_scottbuckley),
            ("silverman", "silverman catalog", load_silverman)]
    jobs += [("audionautix", "audionautix " + g, lambda g=g: load_audionautix(g)) for g in pages]
    with ThreadPoolExecutor(6) as pool:
        lists = list(pool.map(lambda j: safe_load(*j), jobs))
    seen, out = set(), []
    for t in (t for part in lists for t in part):
        key = (t["source"], t["title"])
        if key not in seen:
            seen.add(key)
            out.append(t)
    return out


# ---------------------------------------------------------------- hiệu ứng (Freesound qua Openverse)
def search_sfx(word):
    """Openverse cho khách 10 lượt tìm mỗi ngày, nên mỗi từ khoá được lưu 30 ngày."""
    def make():
        q = urllib.parse.urlencode({"q": word, "license": "cc0,by", "source": "freesound", "page_size": 20, "format": "json"})
        try:
            raw, head = fetch("https://api.openverse.org/v1/audio/?" + q)
        except urllib.error.HTTPError as e:
            if e.code in (401, 429):
                raise Problem("đã hết lượt tìm miễn phí hôm nay của Openverse (10 lượt/ngày). Từ khoá đã tìm trước đó "
                              "vẫn dùng được; hoặc mở các trang trong references/licenses.md.")
            raise
        left = head.get("x-ratelimit-available-anon_search")
        if left is not None:
            print(f"(Openverse: còn {left} lượt tìm hiệu ứng hôm nay)")
        return json.loads(raw)["results"]

    out = []
    for r in cached("openverse sfx " + word.lower().strip(), MONTH, make):
        if r["license"] not in ("cc0", "by") or r.get("mature"):
            continue
        title, ver = html.unescape(r["title"] or "Untitled"), r.get("license_version") or ""
        page = r["foreign_landing_url"]
        name = "Creative Commons 0" if r["license"] == "cc0" else "CC BY " + ver
        out.append(track("freesound", title, r.get("creator") or "?", page, r["url"], [t["name"] for t in r.get("tags") or []],
                         seconds=round(r["duration"] / 1000, 1) if r.get("duration") else None, lic=r["license"],
                         license_url=r["license_url"], kind="sfx",
                         credit=f'"{title}" by {r.get("creator")} -- {page} -- License: {name}\n{r["license_url"]}'))
    return out


# ---------------------------------------------------------------- chấm điểm
def words(s):
    return set(re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", s.lower()))


VOCAL = {"vocal", "vocals", "voice", "voices", "rap", "singer", "lyrics", "female-vocal", "male-vocal", "female-vocals", "male-vocals"}


def has_vocals(t):
    return bool(VOCAL & (words(" ".join(t["tags"])) | set(t["tags"])))


def score(t, mood, query):
    tagw = words(" ".join(t["tags"])) | set(t["tags"])
    titlew, descw = words(t["title"]), words(t["desc"])
    s = 0.0
    in_desc = 3 if t["tags"] else 5  # Scott Buckley không gắn tag, phần mô tả là tín hiệu duy nhất
    if mood:
        m = MOODS[mood]
        hit = 0
        for w in m["strong"]:
            hit += 4 * (w in tagw) + 2.5 * (w in titlew) + in_desc * (w in descw)
        if not hit:
            return 0
        s += min(hit, 12)
        s += min(sum((w in tagw) + 0.7 * (w in descw) for w in m["weak"]), 4)
        s -= sum(3 * (w in tagw) + 1.5 * (w in descw) for w in m["avoid"])
    if query:
        got = sum(1 for w in query if w in tagw or w in titlew or w in descw)
        if not got:
            return 0
        s += 5 * got
    return s


def pick_diverse(scored, limit):
    """Không để một tác giả hay một loạt bản gần giống nhau chiếm hết danh sách."""
    chosen, by_source, by_stem = [], {}, {}
    pool = list(scored)
    while pool and len(chosen) < limit:
        def value(item):
            s, t = item
            stem = " ".join(t["title"].lower().split()[:2])
            return s - 1.8 * by_source.get(t["source"], 0) - 6 * by_stem.get(stem, 0)
        best = max(pool, key=value)
        pool.remove(best)
        t = best[1]
        stem = " ".join(t["title"].lower().split()[:2])
        by_source[t["source"]] = by_source.get(t["source"], 0) + 1
        by_stem[stem] = by_stem.get(stem, 0) + 1
        chosen.append(t)
    return chosen


def resolve_mood(name):
    import unicodedata
    key = name.strip().lower()
    flat = "".join(c for c in unicodedata.normalize("NFD", key) if unicodedata.category(c) != "Mn").replace("đ", "d")
    for k in (key, flat):
        if k in MOODS:
            return k
        if k in ALIASES:
            return ALIASES[k]
    raise Problem(f"Không có thể loại '{name}'. Có: {', '.join(MOODS)}. Muốn tìm từ khác, dùng --query.")


# ---------------------------------------------------------------- xác minh giấy phép
def host_ok(source, url):
    p = urllib.parse.urlsplit(url or "")
    h = p.hostname or ""
    return p.scheme == "https" and any(h == d or h.endswith("." + d) for d in HOSTS.get(source, ()))


def license_on_page(markup):
    found = set(re.findall(r"creativecommons\.org/(licenses|publicdomain)/([a-z+-]+)/([\d.]+)", markup))
    codes = {c for _, c, _ in found}
    if not found:
        raise Problem("trang gốc không còn ghi giấy phép Creative Commons")
    bad = codes - {"by", "zero"}
    if bad:
        raise Problem("trang gốc ghi giấy phép không dùng được cho video kiếm tiền: " + ", ".join(sorted(bad)))
    if len(found) > 1:
        raise Problem("trang gốc ghi nhiều giấy phép khác nhau, cần xem tay")
    kind, code, ver = found.pop()
    return ("cc0" if code == "zero" else "by"), f"https://creativecommons.org/{kind}/{code}/{ver}/"


def inspect(t, ttl=0):
    """Đọc trang gốc: giấy phép hiện hành, và link mp3 + thời lượng nếu danh mục chưa có."""
    if not host_ok(t["source"], t["page"]):
        raise Problem("địa chỉ trang gốc không thuộc nguồn đã duyệt")

    def make():
        return fetch(t["page"])[0].decode("utf-8", "replace")
    markup = cached("page " + t["page"], ttl, make) if ttl else make()
    lic, url = license_on_page(markup)
    t = dict(t, license=lic, license_url=url)
    if t["source"] == "silverman" and not t["audio"]:
        mp3 = re.search(r'class="[^"]*mp3-download[^"]*"\s+href="([^"]+\.mp3)"', markup)
        if not mp3:
            raise Problem("không thấy link tải trên trang gốc")
        t["audio"] = mp3.group(1)
        dur = re.search(r'"duration":\s*"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?"', markup)
        if dur:
            h, m, s = (int(x or 0) for x in dur.groups())
            t["seconds"] = h * 3600 + m * 60 + s
    return t


# ---------------------------------------------------------------- search
def in_range(v, lo, hi):
    return v is not None and (lo is None or v >= lo) and (hi is None or v <= hi)


def cmd_search(a):
    moods = [resolve_mood(m) for m in a.mood.split(",") if m.strip()] if a.mood else []
    sfx = [s.strip() for s in (a.sfx or "").split(",") if s.strip()]
    query = [w for w in words(a.query or "")]
    if not (moods or sfx or query):
        raise Problem("Cần ít nhất một trong --mood, --query, --sfx.")
    groups = []
    if moods or query:
        catalog = music_catalog(moods)
        if not catalog:
            raise Problem("Không tải được kho nhạc nào. Kiểm tra kết nối mạng.")
        timed = a.min_sec is not None or a.max_sec is not None
        for mood in moods or [None]:
            scored = [(score(t, mood, query), t) for t in catalog]
            scored = [(s - 2 * has_vocals(t), t) for s, t in scored if s > 0 and not (a.no_vocals and has_vocals(t))]
            if a.bpm:
                lo, _, hi = a.bpm.partition("-")
                scored = [x for x in scored if in_range(x[1]["bpm"], int(lo), int(hi or lo))]
            if timed:
                scored = [x for x in scored if x[1]["source"] == "silverman" or in_range(x[1]["seconds"], a.min_sec, a.max_sec)]
            scored.sort(key=lambda x: (-x[0], x[1]["title"]))
            short = pick_diverse(scored[:150], a.limit + (6 if timed else 1))

            name = f"{mood} ({MOODS[mood]['vi']})" if mood else "Từ khoá: " + a.query
            groups.append({"name": name, "tag": mood or "query", "tracks": short})

        def complete(t):
            if t["source"] != "silverman":
                return t
            try:
                return inspect(t, WEEK)
            except (OSError, Problem) as e:
                warn(f"Bỏ '{t['title']}': {e}")
        with ThreadPoolExecutor(6) as pool:
            for g in groups:
                g["jobs"] = [pool.submit(complete, t) for t in g["tracks"]]
        for g in groups:
            done = [t for t in (j.result() for j in g.pop("jobs")) if t]
            if timed:
                done = [t for t in done if in_range(t["seconds"], a.min_sec, a.max_sec)]
            g["tracks"] = [dict(t) for t in done[:a.limit]]
    for word in sfx:
        try:
            found = search_sfx(word)
        except (OSError, ValueError, KeyError, Problem) as e:
            warn(f"Hiệu ứng '{word}': {e}")
            found = []
        cap = a.sfx_max_sec
        found = [t for t in found if cap is None or in_range(t["seconds"], None, cap)]
        found.sort(key=lambda t: t["license"] != "cc0")  # CC0 không cần credit: ưu tiên
        groups.append({"name": f"Hiệu ứng: {word}", "tag": "sfx-" + word, "tracks": found[:a.limit]})

    n = 0
    for g in groups:
        for t in g["tracks"]:
            n += 1
            t["n"], t["group"], t["claim"] = n, g["tag"], CLAIM[t["source"]]
            t["vocals"] = has_vocals(t)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", "-".join(moods + query + sfx).lower()).strip("-")
    if len(slug) > 40:  # hai lần tìm dài khác nhau không được ghi đè lên nhau
        slug = slug[:32].rstrip("-") + "-" + hashlib.sha1(slug.encode()).hexdigest()[:4]
    data = out / f"search-{slug}.json"
    data.write_text(json.dumps({"groups": groups}, ensure_ascii=False, indent=1), "utf-8")
    page = out / f"search-{slug}.html"
    page.write_text(render(groups), "utf-8")
    for g in groups:
        print(f"\n## {g['name']}" + ("" if g["tracks"] else "\n(không có kết quả)"))
        for t in g["tracks"]:
            extra = [clock(t["seconds"]), f"{t['bpm']} bpm" if t["bpm"] else "", "có giọng hát" if t["vocals"] else "",
                     "CC0 (không cần credit)" if t["license"] == "cc0" else "CC BY (phải ghi credit)"]
            print(f"{t['n']:>3}. {t['title']} | {t['artist']} | " + " | ".join(x for x in extra if x))
            about = ", ".join(t["tags"][:6]) if t["source"] != "scottbuckley" else t["desc"][:110]
            if about:
                print("     " + about)
    print(f"\nTrang nghe thử: {page}\nDữ liệu:        {data}")
    if sfx:
        print("Tìm hiệu ứng bằng Openverse API; Openverse không bảo trợ hay chứng nhận công cụ này.")


def clock(s):
    if not s:
        return "?:??"
    return f"{s:.1f}s" if s < 10 else f"{int(s) // 60}:{int(s) % 60:02d}"


def render(groups):
    e = lambda s: html.escape(str(s or ""), quote=True)
    rows = []
    for g in groups:
        rows.append(f"<h2>{e(g['name'])}</h2>")
        if not g["tracks"]:
            rows.append("<p>Không có kết quả.</p>")
        for t in g["tracks"]:
            audio = f'<audio controls preload="none" src="{e(t["audio"])}"></audio>' if host_ok(t["source"], t["audio"]) else ""
            page = e(t["page"]) if host_ok(t["source"], t["page"]) else "#"
            lic = "CC0, không cần credit" if t["license"] == "cc0" else "CC BY, phải ghi credit"
            meta = " · ".join(x for x in [clock(t["seconds"]) if t["seconds"] else "", f"{t['bpm']} BPM" if t["bpm"] else "",
                                          "có giọng hát" if t["vocals"] else "", lic] if x)
            about = t["desc"] or ", ".join(t["tags"][:8])
            rows.append(f'<label class="t"><input type="checkbox" value="{t["n"]}"><span class="b"><b>{t["n"]}. {e(t["title"])}</b> '
                        f'<span class="a">{e(t["artist"])}</span><small>{e(meta)}</small><small>{e(about[:180])}</small></span>'
                        f'<span class="p">{audio}<a href="{page}" target="_blank" rel="noopener">Trang gốc</a></span></label>')
    return PAGE.replace("%ROWS%", "\n".join(rows))


PAGE = """<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nghe thử nhạc</title><style>
:root{color-scheme:light dark;--line:#8884;--dim:color-mix(in srgb,currentColor 65%,transparent)}
body{font:16px/1.5 system-ui,sans-serif;max-width:900px;margin:0 auto;padding:24px 16px 110px}
h1{font-size:1.5rem;margin:0 0 4px}h2{font-size:1.1rem;margin:32px 0 4px}p{margin:0;color:var(--dim)}
.t{display:grid;grid-template-columns:22px 1fr auto;gap:12px;align-items:center;padding:12px 0;border-top:1px solid var(--line);cursor:pointer}
.t input{width:18px;height:18px}.b small{display:block;color:var(--dim);font-size:.85rem}.a{color:var(--dim)}
.p{display:flex;flex-direction:column;align-items:flex-end;gap:4px;font-size:.85rem}audio{width:270px;height:36px;max-width:100%}
#bar{position:fixed;inset:auto 0 0;padding:14px 16px;background:Canvas;border-top:1px solid var(--line);display:flex;gap:12px;justify-content:center;align-items:center}
button{font:inherit;padding:8px 16px;border-radius:8px;border:1px solid var(--line);cursor:pointer}
@media(max-width:640px){.t{grid-template-columns:22px 1fr}.p{grid-column:2;align-items:flex-start}#bar{flex-wrap:wrap}}
</style><h1>Nghe thử và chọn nhạc</h1><p>Bấm nghe, tích bài muốn lấy, rồi sao chép câu ở dưới gửi cho Claude.</p>
%ROWS%
<div id="bar"><span id="say">Chưa chọn bài nào</span><button id="cp" disabled>Sao chép</button></div><script>
const box=[...document.querySelectorAll('input[type=checkbox]')],say=document.getElementById('say'),cp=document.getElementById('cp');
function up(){const n=box.filter(b=>b.checked).map(b=>b.value);cp.disabled=!n.length;cp.textContent='Sao chép';say.textContent=n.length?'Tải các bài số '+n.join(', '):'Chưa chọn bài nào'}
box.forEach(b=>b.addEventListener('change',up));up();
document.querySelectorAll('audio').forEach(a=>a.addEventListener('play',()=>document.querySelectorAll('audio').forEach(o=>o!==a&&o.pause())));
cp.onclick=async()=>{try{await navigator.clipboard.writeText(say.textContent);cp.textContent='Đã chép'}catch{const r=document.createRange();r.selectNodeContents(say);getSelection().removeAllRanges();getSelection().addRange(r);cp.textContent='Nhấn Cmd/Ctrl+C'}};
</script></html>"""


# ---------------------------------------------------------------- download
def looks_like_audio(head):
    return (head[:3] == b"ID3" or (len(head) > 1 and head[0] == 0xFF and head[1] & 0xE0 == 0xE0)
            or head[:4] in (b"OggS", b"fLaC") or (head[:4] == b"RIFF" and head[8:12] == b"WAVE"))


def save_audio(t, dest):
    if not host_ok(t["source"], t["audio"]):
        raise Problem("địa chỉ file nhạc không thuộc nguồn đã duyệt")
    _polite(t["audio"])
    part = dest.with_name(dest.name + ".part")
    sha, size, head = hashlib.sha256(), 0, b""
    try:
        req = urllib.request.Request(t["audio"], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=60, context=TLS) as r, open(part, "wb") as f:
            if not host_ok(t["source"], r.url):
                raise Problem("link tải chuyển hướng sang trang lạ: " + r.url)
            want = r.headers.get("Content-Length")
            while True:
                chunk = r.read(1 << 16)
                if not chunk:
                    break
                head = head or chunk[:16]
                size += len(chunk)
                if size > MAX_AUDIO:
                    raise Problem("file lớn hơn 200 MB")
                sha.update(chunk)
                f.write(chunk)
        if want and int(want) != size:
            raise Problem(f"tải thiếu dữ liệu ({size}/{want} byte)")
        if not looks_like_audio(head):
            raise Problem("nội dung tải về không phải file âm thanh")
        part.replace(dest)
    finally:
        part.unlink(missing_ok=True)
    return sha.hexdigest()


def probe_seconds(path, fallback):
    if shutil.which("ffprobe"):
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                           capture_output=True, text=True)
        try:
            return round(float(r.stdout.strip()), 1)
        except ValueError:
            pass
    return fallback


def file_name(t):
    ext = os.path.splitext(urllib.parse.urlsplit(t["audio"]).path)[1].lower()
    ext = ext if ext in (".mp3", ".ogg", ".wav", ".flac") else ".mp3"
    clean = lambda s: re.sub(r"\s+", " ", re.sub(r'[\\/:*?"<>|\x00-\x1f]+', " ", s)).strip(" .")
    return clean(f"{t['group']} - {t['title'][:70]} - {t['artist'][:40]}") + ext


def read_log(out):
    path = out / "licenses.csv"
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_log(out, rows):
    tmp = out / "licenses.csv.tmp"
    with open(tmp, "w", newline="", encoding="utf-8-sig") as f:  # BOM để Excel đọc đúng tiếng Việt
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    tmp.replace(out / "licenses.csv")


def credit_text(rows, edited=False):
    by = [r for r in rows if r["license"] == "by"]
    if not by:
        return "Không bài nào bắt buộc ghi credit (tất cả là CC0)."
    text = "Music & sound credits:\n\n" + "\n\n".join(dict.fromkeys(r["credit"] for r in by))
    return text + ("\n\nChanges: audio trimmed and mixed for this video." if edited else "")


def cmd_download(a):
    data = json.loads(Path(a.source).read_text("utf-8"))
    tracks = {t["n"]: t for g in data["groups"] for t in g["tracks"]}
    wanted = []
    for part in a.pick.split(","):
        lo, _, hi = part.strip().partition("-")
        wanted += range(int(lo), int(hi or lo) + 1)
    missing = [n for n in wanted if n not in tracks]
    if missing:
        raise Problem(f"Không có bài số {missing} trong {a.source}")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    def one(n):
        t = tracks[n]
        try:
            t = inspect(t)
            checked = now()
            dest = out / file_name(t)
            if dest.exists() and any(r["file"] == dest.name for r in read_log(out)):
                return n, "đã có sẵn", None
            sha = save_audio(t, dest)
            row = {k: t.get(k) for k in FIELDS}
            row.update(file=dest.name, license_checked_at=checked, downloaded_at=now(), sha256=sha,
                       seconds=probe_seconds(dest, t["seconds"]))
            return n, "OK " + dest.name, row
        except (OSError, ValueError, Problem) as e:
            return n, f"KHÔNG TẢI: {e}", None

    with ThreadPoolExecutor(3) as pool:
        results = list(pool.map(one, dict.fromkeys(wanted)))
    new = [r for _, _, r in results if r]
    names = {r["file"] for r in new}
    if new:
        write_log(out, [r for r in read_log(out) if r["file"] not in names] + new)
        write_credits(out)
    for n, msg, _ in results:
        print(f"{n:>3}. {tracks[n]['title']}: {msg}")
    print(f"\nĐã tải {len(new)} bài vào {out}\nBằng chứng giấy phép: {out / 'licenses.csv'}\nCredit để dán: {out / 'CREDITS.txt'}")
    return 1 if any(m.startswith("KHÔNG") for _, m, _ in results) else 0


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def write_credits(out):
    rows = [r for r in read_log(out) if (out / r["file"]).exists()]
    (out / "CREDITS.txt").write_text(credit_text(rows) + "\n", "utf-8")


def cmd_credits(a):
    out = Path(a.out)
    rows = read_log(out)
    if not rows:
        raise Problem(f"Chưa có licenses.csv trong {out}")
    if a.files:
        names = [Path(x.strip()).name for x in a.files.split(",") if x.strip()]
        unknown = [n for n in names if n not in {r["file"] for r in rows}]
        if unknown:
            raise Problem("Không có hồ sơ giấy phép cho: " + ", ".join(unknown))
        rows = [r for r in rows if r["file"] in names]
    else:
        rows = [r for r in rows if (out / r["file"]).exists()]
    print(credit_text(rows, a.edited))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("moods", help="liệt kê thể loại")
    s = sub.add_parser("search", help="tìm nhạc và hiệu ứng, tạo trang nghe thử")
    s.add_argument("--mood", help="một hoặc nhiều thể loại, cách nhau dấu phẩy")
    s.add_argument("--query", help="từ khoá tiếng Anh, lọc thêm trong kho nhạc (vd: 'piano')")
    s.add_argument("--sfx", help="từ khoá hiệu ứng tiếng Anh, cách nhau dấu phẩy; mỗi từ mới tốn 1/10 lượt ngày")
    s.add_argument("--limit", type=int, default=6, help="số bài mỗi nhóm")
    s.add_argument("--min-sec", type=int)
    s.add_argument("--max-sec", type=int)
    s.add_argument("--bpm", help="vd 90-120")
    s.add_argument("--no-vocals", action="store_true", help="bỏ bài có giọng hát")
    s.add_argument("--sfx-max-sec", type=float, help="độ dài tối đa của hiệu ứng")
    s.add_argument("--out", default="nhac-youtube")
    d = sub.add_parser("download", help="kiểm tra giấy phép ở trang gốc rồi tải")
    d.add_argument("--from", dest="source", required=True)
    d.add_argument("--pick", required=True, help="vd 1,3,5-7")
    d.add_argument("--out", default="nhac-youtube")
    c = sub.add_parser("credits", help="in phần credit để dán vào mô tả YouTube")
    c.add_argument("--out", default="nhac-youtube")
    c.add_argument("--files", help="chỉ các file dùng trong video này")
    c.add_argument("--edited", action="store_true", help="thêm dòng báo đã cắt/trộn âm thanh")
    a = p.parse_args()
    try:
        if a.cmd == "moods":
            for k, m in MOODS.items():
                print(f"{k:<14} {m['vi']}")
            return 0
        return {"search": cmd_search, "download": cmd_download, "credits": cmd_credits}[a.cmd](a) or 0
    except (Problem, FileNotFoundError, ValueError) as e:
        print(f"Lỗi: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
