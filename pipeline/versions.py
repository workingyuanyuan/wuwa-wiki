"""Version and banner records from the cached official notices: records/versions.json, records/banners.json.

Reads records/version-notices.json (which notices each version rests on, per edition) and the notices in
cache/official/<edition>/article/ (fetch them with fetch_notices.py first). No network.

  python3 -I pipeline/versions.py            # write both records
  python3 -I pipeline/versions.py --report   # also print what could not be matched across editions

Names are copied as each edition's notice writes them; items are matched across editions by their order
within a section of the patch notes, and a section whose item count differs from the English one is left
out for that edition (listed by --report). Times keep the kind the notice gives: the version start is the
end of the update maintenance in the English notice (UTC+8); banner times keep "server time" and the
"after the Version X update" wording, never converted.
"""
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from notice_text import text  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "records")
LANGS = {"en": "en", "zh-tw": "zh-tw", "ja": "jp", "ko": "kr", "zh-cn": "zh"}  # our language -> CDN edition
REPORT = []


def note(msg):
    REPORT.append(msg)


def lines_of(lang, i):
    d, t = text(LANGS[lang], i)
    t = t.replace("\u200b", "").replace("\ufeff", "")
    return d, [ln.strip() for ln in t.splitlines() if ln.strip()]


def vkey(v):
    return tuple(int(x) for x in v.split("."))


# ---------------------------------------------------------------- dates

DATE = re.compile(r"(20\d\d)\s*[-/年.년]\s*(\d{1,2})\s*[-/月.월]\s*(\d{1,2})\s*[日일]?\s*(?:[（(][^）)]*[）)])?\s*(\d{1,2}):\s?(\d\d)")


def dates(s):
    return ["%s-%02d-%02d %02d:%s" % (m[0], int(m[1]), int(m[2]), int(m[3]), m[4]) for m in DATE.findall(s)]


def clock_of(s):
    m = re.search(r"[（(]\s*(UTC\+8|server time|Server Time|伺服器時間|服务器时间|サーバー時間|서버 시간|日本標準時|한국 시간)\s*[）)]", s)
    return m.group(1) if m else None


# ---------------------------------------------------------------- version start and title

def maintenance(lang, i):
    """The maintenance-time line of an update maintenance notice: (line, start, end, clock)."""
    if not i:
        return None
    _, L = lines_of(lang, i)
    for ln in L:
        if re.search(r"Maintenance (Time|Duration)|更新維護時間|更新维护时间|メンテナンス日時|점검 시간", ln) and dates(ln):
            ds = dates(ln)
            return {"line": re.sub(r"^✦\s*", "", ln), "start": ds[0], "end": ds[-1], "clock": clock_of(ln)}
    note(f"maintenance time not found: {lang} {i}")
    return None


OFFSET = {"UTC+8": 8, "日本標準時": 9}


def instant(m, lang):
    """Minutes since epoch-ish for comparing editions only (never recorded)."""
    import datetime
    off = OFFSET.get(m["clock"])
    if off is None:
        off = 9 if lang in ("ja", "ko") else 8   # assumption for comparison only: jp/kr notices without a label use local time
    dt = datetime.datetime.strptime(m["end"], "%Y-%m-%d %H:%M")
    return dt - datetime.timedelta(hours=off)


def title_of(lang, i):
    if not i:
        return None
    d, _ = lines_of(lang, i)
    t = d["articleTitle"].strip()
    if lang == "en":
        for p in (r"^Version \d\.\d:\s*(.+?)\s+Patch Notes$", r"^Patch Notes for (?:Wuthering Waves )?Version \d\.\d:\s*(.+)$",
                  r"^Version \d\.\d\s+(.+?)\s+Content Overview$"):
            m = re.match(p, t)
            if m:
                return m.group(1).strip().strip('"')
        note(f"title not parsed: en {i} {t}")
        return None
    t2 = re.sub(r"『[^』]*』|《[^》]*》", "", t)
    m = re.search(r"「(.+)」", t2)
    if m:
        return m.group(1)
    note(f"title not parsed: {lang} {i} {t}")
    return None


# ---------------------------------------------------------------- patch-note sections

STOP = re.compile(r"^(【[^】]*(調整|调整|優化|优化|改善|最適化)[^】]*】|\[[^\]]*(Adjust|Optimi|최적화|조정)[^\]]*\]|>>>[^<]*(调整|优化)[^<]*<<<|Adjustments (and|&) Optimizations)$")
SECTION = [
    ("resonators", r"Resonator|角色|キャラ|캐릭터|共鳴者|共鸣者"),
    ("weapons", r"Weapon|武器|무기"),
    ("echoes", r"Echo|聲骸|声骸|音骸|에코"),
    ("stories", r"Stor|劇情|剧情|ストーリー|스토리"),
    ("areas", r"Area|Region|Location|區域|区域|場景|场景|地區|地区|エリア|マップ|구역|지역|맵|장소"),
]
HEADER = re.compile(r"^✦\s*【?([^✦：:]{1,30}?)】?\s*(✦\s*[：:]?|[：:])$")


def sections(L):
    out, cur = {}, None
    for ln in L:
        if STOP.match(ln):
            break
        m = HEADER.match(ln)
        if m:
            cur = None
            for name, p in SECTION:
                if re.search(p, m.group(1)):
                    cur = name
                    break
            if cur:
                out.setdefault(cur, [])
            continue
        if cur:
            out[cur].append(ln)
    return out


RAR = re.compile(r"(\d)\s*-?\s*[Ss]tar|(\d)\s*星|星\s*(\d)|(\d)\s*성")
SKIP0 = ("※", "●", "✦", "-", "—", "·")


def rarity(s):
    m = RAR.search(s)
    return int(next(g for g in m.groups() if g)) if m else None


def tokens(s):
    return [x for x in re.split(r"[/|｜・：:（）()\s、,]+", s) if x]


def first_quote(s):
    m = re.search(r"「([^」]+)」", s)
    return m.group(1) if m else None


# The line below a new Resonator in the patch notes that names its Convene:
# "※Obtainable through the [X] Featured Resonator Convene." and its equivalents.
NOTES_BANNER = re.compile(r"^※.*?[\[「]([^\]」]+)[\]」]\s*(?:Featured Resonator Convene|角色活動喚取|角色活动唤取|캐릭터 이벤트 튜닝)|"
                          r"^※\s*캐릭터 이벤트 튜닝\s*\[([^\]]+)\]|"
                          r"^※共鳴者集音（イベント）「([^」]+)」で獲得")


def parse_resonators(lang, L):
    out = []
    for ln in L:
        m = NOTES_BANNER.match(ln)
        if m and out and "banner" not in out[-1]:
            out[-1]["banner"] = next(g for g in m.groups() if g)
            continue
        if ln.startswith(SKIP0) or len(ln) > 90 or not rarity(ln):
            continue
        if not re.search(r"Resonator|共鳴者|共鸣者|공명자|キャラ|角色|캐릭터", ln):
            continue
        if lang == "en":
            m = re.match(r"^(\d)-Star Resonator:?\s+(.+?)\s*\(([^()]+)\)\s*$", ln)
            if not m:
                continue
            out.append({"rarity": int(m.group(1)), "name": m.group(2), "tags": [x.strip() for x in re.split(r"[/|]", m.group(3))]})
        else:
            n = first_quote(ln)
            if not n:
                continue
            rest = ln.split("」", 1)[1]
            out.append({"rarity": rarity(ln), "name": n, "tags": tokens(rest)})
    return out


SERIES = re.compile(r"Series|系列|シリーズ|시리즈")


def series_items(lang, s):
    if lang == "en":
        return [(a.strip(), b.strip()) for a, b in re.findall(r"([^,()]+?)\s*\(([^()]+)\)", s)]
    return re.findall(r"「([^」]+)」\s*[（(]([^）)]+)[）)]", s)


def parse_weapons(lang, L):
    out = []
    for k, ln in enumerate(L):
        if ln.startswith(SKIP0) or not rarity(ln) or not re.search(r"Weapon|武器|무기|Series", ln):
            continue
        r = rarity(ln)
        if SERIES.search(ln):
            if lang == "en":
                head, _, body = ln.partition(":")
                m = re.search(r"\(([^()]*)\)", head)
                sname = m.group(1) if m and not re.search(r"Star", m.group(1)) else None
                if not sname:
                    m = re.match(r"^(.+?) Series", head)
                    sname = m.group(1) if m and not re.search(r"Star", m.group(1)) else None
                if "—" in body.split("(")[0]:
                    sname, body = body.split("—", 1)
                    sname = sname.strip()
            else:
                sname = first_quote(ln)
                body = ln.split("：", 1)[1] if "：" in ln else (ln.split(":", 1)[1] if ":" in ln else "")
                body = body if series_items(lang, body) else ""
            if not series_items(lang, body) and k + 1 < len(L):
                body = L[k + 1]
            for n, ty in series_items(lang, body):
                out.append({"rarity": r, "name": n, "type": ty, "series": sname})
            continue
        if len(ln) > 90:
            continue
        if lang == "en":
            m = re.match(r"^(\d)-Star (?:Event )?Weapon:?\s+(.+?)\s*\(([^()]+)\)\s*$", ln)
            if m:
                out.append({"rarity": r, "name": m.group(2), "type": m.group(3).strip()})
            continue
        n = first_quote(ln)
        if not n:
            continue
        before, after = ln.split("「", 1)[0], ln.split("」", 1)[1]
        paren = re.match(r"^\s*[（(]([^）)]+)[）)]", after)
        tail = re.match(r"^\s*[・/／|｜]\s*([^\s「（(]+)\s*$", after)
        ty = (tokens(paren.group(1)) if paren else [tail.group(1)] if tail
              else tokens(re.sub(r".*(武器|무기)", "", before)))
        out.append({"rarity": r, "name": n, "type": ty[0] if ty else None})
    return out


ECHO_SKIP = re.compile(r"Nightmare Purification|Nightmare Nest|Tacet|Challenge|Sonata|夢魘祓除|梦魇祓除|聚落|無音區|无音区|合鳴|合鸣|件套|"
                       r"悪夢浄化|ハーモニー|セット|無音区|残像|討伐|정화|소굴|세트|화음|무음|군락|集落|악몽 제거|Set\)|pcs")
CJK_SENT = re.compile(r"[。，！？]|[다요]\.?$|\.$")
SONATA = re.compile(r"Sonata|合鳴|合鸣|ハーモニー|하모니|화음|세트 효과|소나타")
END_P = re.compile(r"[.!?。！？…]$|[.。]\s")


def parse_echoes(lang, L):
    echoes, sonatas, partial = [], [], []
    for k, ln in enumerate(L):
        s = ln.lstrip("●-• ").strip()
        if SONATA.search(s) and re.match(r"^(New|新增|新|신규|追加)", s):
            body = re.split(r"[：:]", s, maxsplit=1)[-1]
            if lang == "en":
                for x in re.split(r",\s*", body):
                    x = x.strip()
                    if x:
                        m = re.match(r"^(.+?)\s*\((\d)\s*-?\s*(?:pcs|pieces?|piece)[^)]*\)$", x)
                        sonatas.append({"name": m.group(1) if m else x, "pieces": int(m.group(2)) if m else None})
            else:
                seen = set()
                for m in re.finditer(r"「([^」]+)」\s*(?:[（(](\d)[^）)]*[）)])?", body):
                    if m.group(1) not in seen:
                        seen.add(m.group(1))
                        sonatas.append({"name": m.group(1), "pieces": int(m.group(2)) if m.group(2) else None})
            continue
        if ln.startswith(SKIP0) or ECHO_SKIP.search(ln):
            continue
        if lang == "en":
            m = re.match(r"^(Overlord|Calamity|Elite|Common) Class:\s*(.+)$", ln)
            if m:
                echoes.append({"name": m.group(2).strip(), "class": m.group(1) + " Class"})
                continue
            m = re.match(r"^(.+?)\s*\((\w+ Class)\)$", ln)
            if m:
                echoes.append({"name": m.group(1).strip(), "class": m.group(2)})
                continue
            if "," in ln and not END_P.search(ln):
                parts = re.split(r",\s*|\s+and\s+", ln)
                for x in parts:
                    x = x.strip()
                    if re.search(r"\bnew\b.*\bEcho", x) or re.match(r"^(one|\d+) new", x):
                        partial.append(x)
                    elif x:
                        echoes.append({"name": x, "class": None})
                continue
            m = re.match(r"^(.+?) and (one|\d+) new COST \d Echoe?s?$", ln)
            if m:
                echoes.append({"name": m.group(1).strip(), "class": None})
                partial.append(ln)
                continue
            nxt = L[k + 1] if k + 1 < len(L) else ""
            if len(ln) < 50 and not END_P.search(ln) and (not nxt or nxt.startswith(("●", "-", "※")) or END_P.search(nxt) or len(nxt) > 60):
                echoes.append({"name": ln, "class": None})
            continue
        qs = re.findall(r"「([^」]+)」", ln)
        if CJK_SENT.search(ln):
            continue
        if len(qs) >= 2:
            for q in qs:
                echoes.append({"name": q, "class": None})
            if re.search(r"COST", ln):
                partial.append(ln)
            continue
        if len(qs) == 1 and len(ln) < 60 and not re.search(r"[。．]", ln):
            before = ln.split("「", 1)[0].strip()
            after = ln.split("」", 1)[1].strip()
            if re.search(r"COST", after):
                partial.append(ln)
                echoes.append({"name": qs[0], "class": None})
                continue
            cls = before or (re.sub(r"[（）()]", "", after) or None)
            echoes.append({"name": qs[0], "class": cls})
            continue
        if not qs and re.search(r"、|, ", ln):
            parts = [x.strip() for x in re.split(r"、|, ", ln) if x.strip()]
            if all(len(x) < 25 for x in parts):
                for x in parts:
                    echoes.append({"name": x, "class": None})
    return echoes, sonatas, partial


STORY_EN = re.compile(r"^\[?(Main Quest|Exploration Quests?|Event Quest|Episodic Quest|Tales Quest|Segue|[^\]:\[]{1,30}'s Companion Story|Companion Story|Overture)")
STORY_CJK = re.compile(r"任務|任务|임무|幕間|幕间|에필로그|이어진 조수")


def story_kind(s):
    if re.search(r"Companion|伴星|連星|동행|반성", s):
        return "companion"
    if re.search(r"Main Quest|潮汐任務|潮汐任务|조수 임무", s):
        return "main"
    return "other"


def parse_stories(lang, L):
    out = []
    for ln in L:
        s = re.sub(r"✦.*$", "", ln).strip()
        if not s or ln.startswith(SKIP0) or len(s) > 120:
            continue
        if lang == "en":
            if STORY_EN.match(s) and len(s) < 100:
                out.append({"name": s.rstrip(".") if s.endswith(".") and s.count(". ") == 0 else s, "kind": story_kind(s)})
        else:
            if "「" not in s or re.search(r"完成|クリア|완료|開放|开放|해제|오픈", s):
                continue
            head = s[:s.find("「", 1)] if s.startswith("「") else s.split("「")[0]
            if len(head) < 30 and STORY_CJK.search(head):
                out.append({"name": s, "kind": story_kind(s)})
    return out


def parse_areas(lang, L):
    out = []
    for ln in L:
        if ln.startswith("●"):
            break
        if ln.startswith(SKIP0):
            continue
        if lang == "en":
            s = ln.strip()
            if re.match(r"^(Area includes|This region includes|This area includes|New Vehicle:)", s):
                continue
            s2 = s[1:-1] if s.startswith("[") and s.endswith("]") else s
            if len(s2) < 60 and not re.search(r"[.!?。…]$", s2) and not re.search(r"[,;!?]\s|^\W", s2) and not re.search(r"\[", s2):
                out.append({"name": s2})
        else:
            m = re.match(r"^[「【\[]([^」】\]]+)[」】\]]$", ln)
            if m:
                out.append({"name": m.group(1)})
    return out


# ---------------------------------------------------------------- aligning editions

def weapon_vocab(per_lang_weapons):
    return {lang: {w["type"] for w in ws if w.get("type")} for lang, ws in per_lang_weapons.items()}


def split_tags(tags, vocab):
    attr = weap = None
    for t in tags:
        if any(t.startswith(v) for v in vocab) and weap is None:
            weap = t
        elif attr is None:
            attr = t
    return attr, weap


def align(version, cat, per_lang, build):
    """per_lang: {lang: [parsed]}; build(i, {lang: parsed}) -> item. English order is the reference."""
    base = per_lang.get("en") or []
    n = len(base)
    use = {}
    for lang, xs in per_lang.items():
        if xs is None:
            continue
        if len(xs) == n:
            use[lang] = xs
        else:
            note(f"{version} {cat}: {lang} has {len(xs)} item(s), en has {n}; {lang} left out "
                 f"(en={[x['name'] for x in base]} {lang}={[x['name'] for x in xs]})")
    return [build(i, {lang: xs[i] for lang, xs in use.items()}) for i in range(n)]


def build_versions(vn, parsed):
    """parsed is filled with what each edition's patch notes hold: {version: {language: sections}}."""
    versions = []
    allw = {}
    for e in vn["versions"]:
        v = e["version"]
        parsed[v] = {}
        for lang in LANGS:
            i = e["notes"].get(lang)
            if not i:
                continue
            _, L = lines_of(lang, i)
            sec = sections(L)
            p = {
                "resonators": parse_resonators(lang, sec.get("resonators", [])),
                "weapons": parse_weapons(lang, sec.get("weapons", [])),
                "stories": parse_stories(lang, sec.get("stories", [])),
                "areas": parse_areas(lang, sec.get("areas", [])),
            }
            p["echoes"], p["sonatas"], p["partial"] = parse_echoes(lang, sec.get("echoes", []))
            parsed[v][lang] = p
            allw.setdefault(lang, []).extend(p["weapons"])
    vocab = weapon_vocab(allw)

    for e in vn["versions"]:
        v = e["version"]
        P = parsed[v]
        ent = {"version": v}
        ent["title"] = {lang: title_of(lang, e["notes"].get(lang)) for lang in LANGS if e["notes"].get(lang)}
        ent["title"] = {k: x for k, x in ent["title"].items() if x}
        if v == "1.0":
            _, L = lines_of("en", e["launch"]["en"])
            ln = next(x for x in L if re.search(r"release on|launch on", x))
            m = re.search(r"(20\d\d)/(\d\d)/(\d\d) (\d\d:\d\d) \(UTC\+8\)", ln)
            ent["start"] = f"{m.group(1)}-{m.group(2)}-{m.group(3)}T{m.group(4)}+08:00"
            ent["start_kind"] = "release time given in the pre-download notice"
            ent["start_notice"] = {"en": e["launch"]["en"]}
            ent["release_lines"] = {}
            for lang, i in e["launch"].items():
                try:
                    _, L = lines_of(lang, i)
                except FileNotFoundError:
                    note(f"1.0 launch notice not cached: {lang} {i}")
                    continue
                for x in L[:4]:
                    if dates(x.replace("/", "-")):
                        ent["release_lines"][lang] = x
                        break
        else:
            ms = {lang: maintenance(lang, e["maint"].get(lang)) for lang in LANGS}
            en = ms["en"]
            ent["start"] = en["end"].replace(" ", "T") + "+08:00" if en["clock"] == "UTC+8" else None
            ent["start_kind"] = "end of the update maintenance (scheduled, as the maintenance notice gives it)"
            ent["start_notice"] = {"en": e["maint"]["en"]}
            ent["maintenance"] = {lang: m["line"] for lang, m in ms.items() if m}
            base = instant(en, "en")
            for lang, m in ms.items():
                if m and instant(m, lang) != base:
                    note(f"{v} maintenance end differs: {lang} {m['line']} vs en {en['line']}")
        ent["notes"] = {lang: i for lang, i in e["notes"].items() if i}

        def res(i, by):
            en = by["en"]
            it = {"rarity": en["rarity"], "names": {}, "attribute": {}, "weapon": {}}
            for lang, x in by.items():
                if x["rarity"] != en["rarity"]:
                    note(f"{v} resonator {en['name']}: {lang} rarity {x['rarity']} vs en {en['rarity']}")
                it["names"][lang] = x["name"]
                a, w = split_tags(x["tags"], vocab.get(lang, set()))
                if a:
                    it["attribute"][lang] = a
                if w:
                    it["weapon"][lang] = w
                if x.get("banner"):
                    it.setdefault("convene", {})[lang] = x["banner"]
            return it

        def wpn(i, by):
            en = by["en"]
            it = {"rarity": en["rarity"], "names": {}, "type": {}}
            if any(x.get("series") for x in by.values()):
                it["series"] = {lang: x["series"] for lang, x in by.items() if x.get("series")}
            for lang, x in by.items():
                it["names"][lang] = x["name"]
                if x.get("type"):
                    it["type"][lang] = x["type"]
            return it

        def echo(i, by):
            it = {"names": {lang: x["name"] for lang, x in by.items()}}
            cls = {lang: x["class"] for lang, x in by.items() if x["class"]}
            if cls:
                it["class"] = cls
            return it

        def sonata(i, by):
            it = {"names": {lang: x["name"] for lang, x in by.items()}}
            pcs = {x["pieces"] for x in by.values() if x["pieces"]}
            if len(pcs) == 1:
                it["pieces"] = pcs.pop()
            return it

        def story(i, by):
            return {"kind": by["en"]["kind"], "names": {lang: x["name"] for lang, x in by.items()}}

        def area(i, by):
            return {"names": {lang: x["name"] for lang, x in by.items()}}

        new = {}
        for cat, fn in (("resonators", res), ("weapons", wpn), ("echoes", echo), ("sonatas", sonata), ("stories", story), ("areas", area)):
            per = {lang: P[lang][cat] for lang in P}
            new[cat] = align(v, cat, per, fn) if "en" in P else []
        unnamed = {}
        for lang in P:
            for x in P[lang]["partial"]:
                note(f"{v} echoes: {lang} names only part of the new echoes: {x}")
                unnamed.setdefault(lang, []).append(x)
        if unnamed:
            # The notice counts more new echoes than it names; the line is kept as written.
            new["echoes_unnamed"] = unnamed
        ent["new"] = new
        versions.append(ent)
    return versions


# ---------------------------------------------------------------- banners

RATE = re.compile(r"boosted drop rate|機率|概率|出現率|확률", re.I)
BWORD = re.compile(r"Conven|喚取|唤取|集音|튜닝")


def featured(lang, ln):
    """Five-star and four-star names from a rate line, in the notice's order."""
    if lang == "en":
        s = re.sub(r"[\[\]]", "", ln)
        m5 = re.search(r"5-[Ss]tar (?:Resonators?|Weapons?)\s*:?\s*(.+?)(?:,?\s*(?:and\s+)?4-[Ss]tar|\s+receive|!|$)", s)
        m4 = re.search(r"4-[Ss]tar (?:Resonators?|Weapons?)\s*:?\s*(.+?)(?:\s+receive|!|$)", s)

        def names(x):
            x = re.sub(r"^selectable\s+", "", x or "")
            return [y.strip() for y in re.split(r",\s*(?:and\s+)?|\s+and\s+", x) if y.strip()]
        return names(m5.group(1) if m5 else ""), names(m4.group(1) if m4 else "")
    marks = list(re.finditer(r"(\d)\s*星|星\s*(\d)|(\d)\s*성", ln))
    five, four = [], []
    for k, m in enumerate(marks):
        r = int(next(g for g in m.groups() if g))
        seg = ln[m.end(): marks[k + 1].start() if k + 1 < len(marks) else len(ln)]
        (five if r == 5 else four).extend(re.findall(r"「([^」]+)」", seg))
    return five, four


def schedule_parse(lang, s):
    """start/end from a schedule line, keeping the notice's kind."""
    out = {"line": s}
    m = re.search(r"(\d\.\d)\s*(?:版本更新|のアップデート|アップデート|버전 업데이트|[Uu]pdate)", s)
    ds = dates(s.replace("/", "-"))
    if m and (len(ds) == 1):
        out["start"] = {"after_update": m.group(1)}
        out["end"] = {"at": ds[0]}
    elif len(ds) >= 2:
        out["start"] = {"at": ds[0]}
        out["end"] = {"at": ds[1]}
    else:
        return None
    c = clock_of(s)
    if c:
        for k in ("start", "end"):
            if "at" in out[k]:
                out[k]["clock"] = c
    return out


def banner_blocks(lang, i):
    d, L = lines_of(lang, i)
    title = d["articleTitle"].strip()
    blocks = []
    rate_idx = [k for k, ln in enumerate(L) if RATE.search(ln) and RAR.search(ln) and not ln.startswith(("-", "※"))]
    for n, k in enumerate(rate_idx):
        head = None
        lo = rate_idx[n - 1] + 1 if n else 0
        for j in range(k - 1, lo - 1, -1):
            if BWORD.search(L[j]) and len(L[j]) < 90 and not L[j].startswith(("-", "※", "✦", "●")):
                head = L[j]
                break
        head = head or title
        sched = None
        hi = rate_idx[n + 1] if n + 1 < len(rate_idx) else len(L)
        for j in range(k + 1, min(hi, k + 6)):
            sched = schedule_parse(lang, L[j])
            if sched:
                break
        five, four = featured(lang, L[k])
        blocks.append({"notice": i, "lang": lang, "title": title, "head": head, "rate": L[k], "five": five, "four": four,
                       "schedule": sched, "order": n})
    if not rate_idx:
        # a notice with no rate line: name and schedule only
        sched = next((schedule_parse(lang, ln) for ln in L if schedule_parse(lang, ln)), None)
        m = re.search(r"——「([^」]+)」", title)
        blocks.append({"notice": i, "lang": lang, "title": title, "head": title, "rate": None,
                       "five": [m.group(1)] if m else [], "four": [], "schedule": sched, "order": 0})
        note(f"banner notice without a rate line: {lang} {i} {title}")
    if len(blocks) == 1 and blocks[0]["five"]:
        m = re.search(r"——「([^」]+)」\s*(?:ピックアップ|확률|機率|概率)|Boosted Drop Rate for \[?([^\]]+?)\]?$", title)
        x = m and (m.group(1) or m.group(2))
        if x and x not in blocks[0]["five"]:
            blocks[0]["title_conflict"] = x
            note(f"banner notice {lang} {i}: title names {x}, body names {blocks[0]['five']}; its five-star names left out")
    for b in blocks:
        h = b["head"]
        src = b["rate"] or h
        b["kind"] = "weapon" if re.search(r"Weapon|武器|무기", src) and not re.search(r"Resonator|共鳴者|共鸣者|角色|キャラ|캐릭터", src) else "resonator"
        if lang == "en":
            b["type"] = ("collab" if "Collab" in h else "reverb" if "Reverb" in h else
                         "anniversary" if "Anniversary" in h else "featured")
        m = re.search(r"\[([^\]]+)\]|「([^」]+)」|<([^>]+)>|＜([^＞]+)＞", h)
        b["name"] = next(g for g in m.groups() if g) if m else h
        if lang == "en" and re.match(r"^\[(Version|Anniversary)", h) and h == title:
            b["name"] = b["name"]
    return blocks


def phase_key(sch):
    if not sch:
        return (9, "")
    st = sch["start"]
    return (0, "") if "after_update" in st else (1, st["at"][:10])


def name_from_notes(banners, parsed):
    """A Resonator banner whose record lacks its name in a language (that edition's Convene notice leaves it
    out, or there is none) takes the name from the edition's patch notes, which name the Convene of each
    new Resonator, or from another run of the same Convene."""
    # a notice without the banner's name above its section (zh-tw 4920) leaves its own heading as the name
    for b in banners:
        for lang in [k for k, x in b["name"].items() if x.startswith("角色/武器活動喚取")]:
            del b["name"][lang]
            if b["kind"] == "weapon" and len(b["five_star"]) == 1 and b["five_star"][0].get(lang):
                b["name"][lang] = b["five_star"][0][lang]
    for b in banners:
        if b["kind"] != "resonator" or len(b["five_star"]) != 1:
            continue
        P = parsed.get(b["version"], {})
        five = b["five_star"][0]
        at = {k for lang, x in five.items() if lang in P
              for k, r in enumerate(P[lang]["resonators"]) if r["name"] == x}
        if len(at) != 1:
            continue
        k = at.pop()
        counts = {len(p["resonators"]) for p in P.values()}
        names = {lang: P[lang]["resonators"][k].get("banner") for lang in P} if len(counts) == 1 else {}
        if any(names.get(lang) != x for lang, x in b["name"].items()):
            continue  # the patch notes do not name this banner as its own notice does
        for lang in LANGS:
            if names.get(lang) and lang not in b["name"]:
                b["name"][lang] = names[lang]
                note(f"banner {b['version']} {five}: {lang} name {names[lang]} from its patch notes")
    # a rerun of the same Convene (same English name, and one name in the language) keeps the name another run has in the language
    runs = {}
    for b in banners:
        if b["kind"] == "resonator" and b["name"].get("en") and len(b["five_star"]) == 1:
            runs.setdefault(b["name"]["en"], []).append(b)
    for name, bs in runs.items():
        for lang in LANGS:
            known = {b["name"][lang] for b in bs if b["name"].get(lang)}
            for b in bs:
                if len(known) == 1 and not b["name"].get(lang):
                    b["name"][lang] = next(iter(known))
                    note(f"banner {b['version']} {name}: {lang} name {b['name'][lang]} from another run of it")


def build_banners(vn, versions):
    starts = {x["version"]: x["start"][:10] for x in versions}
    order = sorted(starts, key=vkey)

    def version_of(sch, fallback):
        if not sch:
            return fallback
        st = sch["start"]
        if "after_update" in st:
            return st["after_update"]
        best = None
        for v in order:
            if starts[v] <= st["at"][:10]:
                best = v
        return best

    # name dictionary from aligned version items: en name -> {lang: name}
    names = {}
    for x in versions:
        for cat in ("resonators", "weapons"):
            for it in x["new"][cat]:
                if "en" in it["names"]:
                    names.setdefault(it["names"]["en"], {}).update(it["names"])

    per = {}
    for e in vn["versions"]:
        for lang, ids in e["banners"].items():
            for i in ids:
                for b in banner_blocks(lang, i):
                    b["version"] = version_of(b["schedule"], e["version"])
                    if b["version"] != e["version"]:
                        note(f"banner {lang} {i} listed under {e['version']} but its schedule says {b['version']}")
                    per.setdefault(lang, []).append(b)
    # de-duplicate blocks repeated in a later notice of the same edition
    for lang, bs in per.items():
        seen, keep = {}, []
        for b in sorted(bs, key=lambda b: (b["notice"], b["order"])):
            k = (b["version"], b["kind"], tuple(b["five"]), json.dumps(b["schedule"] and {x: b["schedule"][x] for x in ("start", "end")}, sort_keys=True))
            if k in seen:
                seen[k]["also"].append(b["notice"])
                continue
            b["also"] = []
            seen[k] = b
            keep.append(b)
        per[lang] = keep

    def group_key(b):
        return (b["version"], phase_key(b["schedule"]), b["kind"])

    groups = {}
    for lang, bs in per.items():
        for b in bs:
            groups.setdefault(group_key(b), {}).setdefault(lang, []).append(b)

    inv = {}
    for en_name, by in names.items():
        for lang, x in by.items():
            inv.setdefault(lang, {})[x] = en_name

    def want_for(ref_lang, ref, lang):
        out = []
        for n in ref["five"]:
            en_name = n if ref_lang == "en" else inv.get(ref_lang, {}).get(n)
            out.append(en_name if lang == "en" else names.get(en_name, {}).get(lang) if en_name else None)
        return out

    banners = []
    for gk in sorted(groups, key=lambda g: (vkey(g[0]), g[1], g[2])):
        g = groups[gk]
        for lang in g:
            g[lang].sort(key=lambda b: (b["notice"], b["order"]))
        used = {lang: set() for lang in g}
        for ref_lang in [x for x in ("en", "zh-tw", "ja", "ko", "zh-cn") if x in g]:
            refs = [b for b in g[ref_lang] if id(b) not in used[ref_lang]]
            if ref_lang != "en" and refs:
                note(f"banner group {gk}: {len(refs)} banner(s) with no en notice; built from {ref_lang}")
            for k, ref in enumerate(refs):
                matched = {ref_lang: ref}
                used[ref_lang].add(id(ref))
                for lang, bs in g.items():
                    if lang == ref_lang:
                        continue
                    free = [x for x in bs if id(x) not in used[lang]]
                    want = want_for(ref_lang, ref, lang)
                    cand = None
                    if want and all(want):
                        cand = next((x for x in free if x["five"] == want), None)
                        if cand is None:
                            near = [x for x in free if len(x["five"]) == len(want) and
                                    all(difflib.SequenceMatcher(None, p, q).ratio() >= 0.6 for p, q in zip(x["five"], want))]
                            if len(near) == 1:
                                cand = near[0]
                                note(f"banner {gk} {ref['five']}: {lang} spells {cand['five']} where its patch notes have {want}")
                    if cand is None and len(free) == len(refs) - k and free and not (want and all(want)):
                        cand = free[0]
                    if cand is None and len(bs) == len(g[ref_lang]) and id(bs[g[ref_lang].index(ref)]) not in used[lang]:
                        cand = bs[g[ref_lang].index(ref)]
                        if want and all(want) and cand["five"] != want:
                            note(f"banner {gk} {ref['five']}: {lang} matched by order gives {cand['five']}, its patch notes have {want}")
                    if cand is None:
                        continue
                    used[lang].add(id(cand))
                    matched[lang] = cand
                missing = [x for x in ("en", "zh-tw") if x not in matched]
                if missing:
                    note(f"banner {gk} {ref['five']}: no {'/'.join(missing)} notice for it")
                if ref_lang == "en":
                    for lang, x in matched.items():
                        for p_, q_ in ((ref["five"], x["five"]), (ref["four"], x["four"])):
                            if len(p_) == len(q_):
                                for y, z in zip(p_, q_):
                                    names.setdefault(y, {}).setdefault(lang, z)
                                    inv.setdefault(lang, {}).setdefault(z, y)
                banners.append(make_banner(gk, matched, ref_lang))
    # phase numbers
    byv = {}
    for b in banners:
        byv.setdefault(b["version"], set()).add(b["_pk"])
    for b in banners:
        pks = sorted(byv[b["version"]])
        b["phase"] = pks.index(b["_pk"]) + 1
        del b["_pk"]
    return banners


def make_banner(gk, matched, ref_lang):
    ref = matched[ref_lang]
    b = {"version": gk[0], "phase": None, "_pk": gk[1], "kind": ref["kind"],
         "type": matched["en"]["type"] if "en" in matched else None,
         "name": {lang: x["name"] for lang, x in matched.items()}}
    n5 = len(ref["five"])
    n4 = len(ref["four"])
    b["five_star"] = [{lang: x["five"][k] for lang, x in matched.items() if len(x["five"]) == n5 and not x.get("title_conflict")}
                      for k in range(n5)]
    b["four_star"] = [{lang: x["four"][k] for lang, x in matched.items() if len(x["four"]) == n4} for k in range(n4)]
    for lang, x in matched.items():
        if len(x["five"]) != n5 or len(x["four"]) != n4:
            note(f"banner {gk} {ref['five']}: {lang} lists {x['five']}/{x['four']} vs {ref_lang} {ref['five']}/{ref['four']}; names left out")
    sch = ref["schedule"]
    b["start"] = sch["start"] if sch else None
    b["end"] = sch["end"] if sch else None
    b["schedule"] = {lang: x["schedule"]["line"] for lang, x in matched.items() if x["schedule"]}
    if "en" in matched and "zh-tw" in matched and matched["en"]["schedule"] and matched["zh-tw"]["schedule"]:
        a, c = matched["en"]["schedule"], matched["zh-tw"]["schedule"]
        for k in ("start", "end"):
            x = {kk: vv for kk, vv in a[k].items() if kk != "clock"}
            y = {kk: vv for kk, vv in c[k].items() if kk != "clock"}
            if x != y:
                note(f"banner {gk} {ref['five']}: en {k} {a[k]} vs zh-tw {c[k]}")
    b["notices"] = {lang: [x["notice"]] + x.get("also", []) for lang, x in matched.items()}
    # Required editions that publish no notice for this banner (checked by check_versions.py against
    # that edition's notices for the version).
    missing = [lang for lang in ("en", "zh-tw") if lang not in matched]
    if missing:
        b["no_notice"] = missing
    return b


# The Convene Details notice (758 and its editions) has one rules block per banner, in the same order in
# every edition: new players, Beginner's Choice, standard resonator, standard weapon, then the launch
# featured banners. A block opens with the line that names the banner and the kind it belongs to.
RULE_HEAD = {
    "en": re.compile(r"^-\s*\[(.+?)\] is an? (?:event banner available for new players|\[(.+?)\] event banner)"),
    "zh-tw": re.compile(r"^-\s*【(.+?)】(?:喚取活動面向新人|歸屬於【(.+?)】)"),
    "zh-cn": re.compile(r"^-\s*【(.+?)】(?:唤取活动面向新人|归属于【(.+?)】)"),
    "ja": re.compile(r"^-\s*【(.+?)】は(?:初心者向け|【(.+?)】に分類)"),
    "ko": re.compile(r"^●\s*「(.+?)」\s*(?:은|는)\s*(?:초보 방랑자를 위한|.*?「(.+?)」\s*에 속)"),
}
SELECT = re.compile(r"select one of the following 5-star|可自選的常駐5星|可自选的常驻5星|選択可能な恒常星5|선택 가능한 5성")
STANDARD_ROLES = ("new players", "beginner's choice", "standard resonator", "standard weapon")


def rule_blocks(lang, i):
    _, L = lines_of(lang, i)
    out = []
    for k, ln in enumerate(L):
        m = RULE_HEAD[lang].match(ln)
        if m:
            out.append({"name": m.group(1), "category": m.group(2), "lines": []})
        elif out:
            out[-1]["lines"].append(ln)
    for b in out:
        sel = next((x for x in b["lines"] if SELECT.search(x)), None)
        b["selectable"] = ([y.strip().strip("「」") for y in re.split(r"[|｜、,，]", re.split(r"[：:]", sel, maxsplit=1)[-1].strip().rstrip("。."))]
                           if sel else [])
    return out


def convene_details(vn):
    e = vn["versions"][0]
    per = {}
    for lang, i in e["standard"].items():
        try:
            per[lang] = rule_blocks(lang, i)
        except FileNotFoundError:
            note(f"Convene Details notice not cached: {lang} {i}")
    return e["standard"], per


def standard_banners(vn):
    ids, per = convene_details(vn)
    en = per["en"]
    out = []
    for k, role in enumerate(STANDARD_ROLES):
        sb = {"role": role, "kind": "weapon" if "weapon" in role else "resonator", "name": {}, "category": {},
              "selectable_five_star": [], "start": None, "end": None, "notices": {}}
        for lang, bl in per.items():
            if len(bl) <= k:
                note(f"standard banners: {lang} {ids[lang]} has no block {k + 1} ({role})")
                continue
            b = bl[k]
            sb["name"][lang] = b["name"]
            if b["category"]:
                sb["category"][lang] = b["category"]
            sb["notices"][lang] = [ids[lang]]
        sel = en[k]["selectable"]
        for n, x in enumerate(sel):
            item = {"en": x}
            for lang, bl in per.items():
                if lang != "en" and len(bl) > k and len(bl[k]["selectable"]) == len(sel):
                    item[lang] = bl[k]["selectable"][n]
                elif lang != "en" and n == 0:
                    note(f"standard banners: {lang} selectable list of {role} differs from en: {bl[k]['selectable'] if len(bl) > k else None}")
            sb["selectable_five_star"].append(item)
        out.append(sb)
    # the order is fixed across editions; check it on the en categories
    want = (None, "Beginner's Choice Convene", "Standard Resonator Convene", "Standard Weapon Convene")
    for sb, w in zip(out, want):
        if sb["category"].get("en") != w:
            note(f"standard banners: en block order unexpected: {sb['name'].get('en')} is {sb['category'].get('en')}")
    return out


def launch_featured(vn, known):
    """1.0 phase I featured banners, given only in the Convene Details notice (no schedule there).
    Only the en edition names the featured items; other editions' names come from that edition's own
    later banner notices (known), keyed by the en name."""
    ids, per = convene_details(vn)
    en = per["en"]
    out = []
    for k in range(len(STANDARD_ROLES), len(en)):
        b = en[k]
        if not b["category"] or "Featured" not in b["category"]:
            continue
        five = []
        four = []
        for ln in b["lines"]:
            if re.search(r"Limited 5-star", ln) and not five:
                five = re.findall(r"\[([^\]]+)\]", ln)[:1]
            elif re.search(r"4-star Featured", ln):
                four = re.findall(r"\[([^\]]+)\]", ln)
        name = {"en": b["name"]}
        notices = {"en": [ids["en"]]}
        for lang, bl in per.items():
            if lang != "en" and len(bl) == len(en):
                name[lang] = bl[k]["name"]
                notices[lang] = [ids[lang]]
            elif lang != "en" and k == len(STANDARD_ROLES):
                note(f"1.0 launch banners: {lang} {ids[lang]} has {len(bl)} blocks, en {len(en)}; its names left out")
        out.append({"name": name, "kind": "weapon" if "Weapon" in b["category"] else "resonator",
                    "five": five, "four": four, "notices": notices})
    return out


def main():
    vn = json.load(open(os.path.join(REC, "version-notices.json"), encoding="utf-8"))
    parsed = {}
    versions = build_versions(vn, parsed)
    banners = build_banners(vn, versions)
    name_from_notes(banners, parsed)
    # 1.0 phase I: the launch banners named in the Convene Details notice that no dated notice repeats
    dated = {(b["version"], b["kind"], tuple(x.get("en") for x in b["five_star"])) for b in banners}
    known = {}
    for b in banners:
        for x in b["five_star"] + b["four_star"]:
            if x.get("en"):
                known.setdefault(x["en"], {}).update({k: y for k, y in x.items() if k not in known.get(x["en"], {})})
    extra = []
    for lb in launch_featured(vn, known):
        if ("1.0", lb["kind"], tuple(lb["five"])) in dated:
            continue
        langs = list(lb["name"])

        def names(en):
            got = {"en": en}
            for lang in langs:
                if lang != "en" and lang in known.get(en, {}):
                    got[lang] = known[en][lang]
            return got
        extra.append({"version": "1.0", "phase": 1, "kind": lb["kind"], "type": "featured", "name": lb["name"],
                      "five_star": [names(x) for x in lb["five"]], "four_star": [names(x) for x in lb["four"]],
                      "names_from": "en: Convene Details notice; other languages: the item's name in that edition's later banner notices",
                      "start": None, "end": None, "schedule": {}, "notices": lb["notices"]})
        note(f"1.0 banner {lb['name'].get('en')} ({lb['five']}): only in the Convene Details notice, no schedule; "
             f"featured names other than en taken from later banners in each edition")
    for b in banners:
        if b["version"] == "1.0" and extra:
            b["phase"] += 1
    banners = extra + banners
    standard = standard_banners(vn)
    with open(os.path.join(REC, "versions.json"), "w", encoding="utf-8") as f:
        json.dump(versions, f, ensure_ascii=False, indent=1)
        f.write("\n")
    with open(os.path.join(REC, "banners.json"), "w", encoding="utf-8") as f:
        json.dump({"featured": banners, "standard": standard}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(len(versions), "versions,", len(banners), "featured banners,", len(standard), "standard banners,", len(REPORT), "notes")
    if "--report" in sys.argv:
        for r in REPORT:
            print(" -", r)


if __name__ == "__main__":
    main()
