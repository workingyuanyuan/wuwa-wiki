"""Write records/released.json: which client ids are released, from the official notices.

An id is released only on evidence (fail closed):

- Listed as new in a version's patch notes (records/versions.json, written by versions.py from the
  notices): released in that version. Its date is the start of its first featured Convene banner
  in records/banners.json when that banner starts after the update on a later day, else the
  version's start. A banner start given in server time keeps the date the notice writes.
- Not new in any version, but playable in the launch client (the first Release build, GameVer
  1.0.0 ResVer 1.0.14, commit LAUNCH below, published on launch day): released at launch,
  2024-05-23 (UTC+8), notice en 748. Entries of the launch client that a later version's notes
  list as new are that version's, not the launch's.
- Main story acts: see story_acts(); companion stories, exploration and tales quests: see
  side_quests(). Both are keyed by quest tree node under "story".
- Enemies (the Data Bank's rows, handbook/monsterhandbook, without the IsSkin variants): released
  no later than the echo they drop (the row's MonsterId, or records/enemy-echoes.json for a row
  whose MonsterId is 0) when released.json lists that echo, with that echo's version, date and
  notice; else at launch when the launch client's Data Bank holds the row; else by an entry of
  released-extra.json "enemies". See enemies().
- Everything else in the pinned client is left out and listed on stderr: entries the notices do
  not name (e.g. echoes that a version's notes count without naming) and entries ahead of release.

Sonata sets: released when a released echo carries the set, with the earliest such echo's date.

Usage: python3 -I pipeline/released.py [--report]
"""
import json
import os
import re
import sys
import unicodedata
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAUNCH = "2330710a54711f6391b18d58166728a50605bf95"
LAUNCH_FILES = ["BinData/role/roleinfo.json", "BinData/weapon/weaponconf.json", "BinData/phantom/phantomitem.json",
                "BinData/handbook/monsterhandbook.json", "BinData/accesspath/accesspath.json"]
LAUNCH_DATE = "2024-05-23"
NOTICE = {
    "en": "https://wutheringwaves.kurogames.com/en/main/news/detail/{}",
    "zh-tw": "https://wutheringwaves.kurogames.com/zh-tw/main/news/detail/{}",
    "ja": "https://wutheringwaves.kurogames.com/jp/main/news/detail/{}",
    "ko": "https://wutheringwaves.kurogames.com/kr/main/news/detail/{}",
    "zh-cn": "https://mc.kurogames.com/main/news/detail/{}",
}


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def launch_table(path):
    local = os.path.join(ROOT, "cache", "arikatsu", LAUNCH, path)
    if not os.path.exists(local):
        os.makedirs(os.path.dirname(local), exist_ok=True)
        url = f"https://raw.githubusercontent.com/Arikatsu/WutheringWaves_Data/{LAUNCH}/{path}"
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        json.loads(data)
        with open(local, "wb") as f:
            f.write(data)
    with open(local, encoding="utf-8") as f:
        return json.load(f)


def norm(s):
    """A name as a key: width and dot variants, case, spaces and the Rover's separators folded."""
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"[\s·・•‧:：\-–()（）\[\]「」]", "", s)
    return s


def date_of(start, version_start):
    if not start or "after_update" in start:
        return version_start[:10]
    return start["at"][:10]


def story_acts(versions):
    """Main story acts (quest tree nodes of QuestType 1), keyed by node id. An act is released in
    the version whose notes name it (the title inside 「」 of a main story item, zh-tw), else at
    launch when the launch client holds every quest of the node; a node with the same quests as
    an earlier node is the same act and left out."""
    sys.path.insert(0, os.path.join(ROOT, "pipeline"))
    from gametext import GameText
    gt = GameText()
    pin = load("records/pins.json")["arikatsu"]["commit"]
    nodes = [x for x in load(f"cache/arikatsu/{pin}/BinData/QuestTree/questtreenode.json") if x["QuestType"] == 1]
    named = {}
    for v in versions:
        for item in (v.get("new") or {}).get("stories", []):
            m = re.search(r"「(.+?)」", item["names"].get("zh-tw") or "")
            if item["kind"] == "main" and m:
                named.setdefault(norm(m.group(1)), (v, item))
    launch_quests = {q["QuestId"] for q in launch_table("BinData/QuestData/questdata.json")}
    out, left, seen = {}, [], {}
    for x in nodes:
        title = gt.raw(x["Name"], "zh-tw") or ""
        quests = tuple(sorted(x["QuestArray"]))
        if quests in seen:
            left.append(f'{x["Id"]} {title}: the quests of node {seen[quests]}')
            continue
        seen[quests] = x["Id"]
        hit = named.get(norm(title))
        if hit:
            v = hit[0]
            notes = v.get("notes") or {}
            out[str(x["Id"])] = {"version": v["version"], "date": v["start"][:10],
                                 "notice": NOTICE["en"].format(notes["en"]) if notes.get("en") else NOTICE["zh-tw"].format(notes["zh-tw"]),
                                 "evidence": hit[1]["names"].get("zh-tw")}
        elif all(q in launch_quests for q in quests):
            out[str(x["Id"])] = {"version": "1.0", "date": LAUNCH_DATE, "notice": NOTICE["en"].format(748), "evidence": f"launch client {LAUNCH[:8]}"}
        else:
            left.append(f'{x["Id"]} {title}')
    out["_left_out"] = left
    return out


# Variant characters that a notice and the client write differently for the same title, folded one
# pair at a time (never by a general rule): the key is the client's form, the value the notice's.
VARIANTS = {
    "恒": "恆",  # node 130708: the zh-Hant client writes 守望永恒, the 1.2 notes (zh-tw) 「守望永恆」
}


def side_quests(versions):
    """Quest tree nodes beyond the main story, keyed by node id: companion stories (QuestType 2),
    exploration quests (3) and tales quests (5). A node is released in the version whose notes name
    it: an item of kind companion (type 2) or other (3, 5) whose 【】 label starts with the client's
    name of the node's quest type (zh-tw) and whose title inside 「」 is the node's zh-tw name, both
    through norm() and VARIANTS. An item that names a 系列任務 (series) dates only a node of that
    name that the client makes a series (IncludeNodes) and the nodes it includes; a node merely named
    like the series is not dated by it. Else the node is released at launch when the launch client
    holds every quest of the node; a node with the quests of an earlier node is left out."""
    sys.path.insert(0, os.path.join(ROOT, "pipeline"))
    from gametext import GameText
    gt = GameText()
    pin = load("records/pins.json")["arikatsu"]["commit"]
    base = f"cache/arikatsu/{pin}/BinData"
    nodes = [x for x in load(f"{base}/QuestTree/questtreenode.json") if x["QuestType"] in (2, 3, 5)]
    qtype = {q["QuestId"]: q["Data"]["Type"] for q in load(f"{base}/QuestData/questdata.json")}
    type_name = {t["Id"]: gt.raw(t["QuestTypeName"], "zh-tw") for t in load(f"{base}/questtype/questtype.json")}

    def key(s):
        return norm(s).translate(str.maketrans(VARIANTS))

    named, series = {}, {}
    for v in versions:
        for item in (v.get("new") or {}).get("stories", []):
            zh = item["names"].get("zh-tw") or ""
            m = re.match(r"【([^】]+)】「(.+?)」(.*)$", zh)
            if item["kind"] not in ("companion", "other") or not m:
                continue
            label, title, rest = m.groups()
            (series if "系列任務" in rest else named).setdefault((item["kind"], label, key(title)), (v, item))
    launch_quests = {q["QuestId"] for q in launch_table("BinData/QuestData/questdata.json")}

    def hit(x, title, table):
        kinds = {qtype.get(q) for q in x["QuestArray"]}
        name = type_name.get(kinds.pop()) if len(kinds) == 1 else None
        kind = "companion" if x["QuestType"] == 2 else "other"
        return next((r for (k, label, t), r in table.items() if k == kind and name and label.startswith(name) and t == key(title)), None)

    by_id = {x["Id"]: x for x in nodes}
    in_series = {}
    for x in nodes:
        r = hit(x, gt.raw(x["Name"], "zh-tw") or "", series)
        if r and x["IncludeNodes"]:
            for i in [x["Id"]] + x["IncludeNodes"]:
                in_series[i] = r
    out, left, seen = {}, [], {}
    for x in nodes:
        title = gt.raw(x["Name"], "zh-tw") or ""
        quests = tuple(sorted(x["QuestArray"]))
        if quests in seen:
            left.append(f'{x["Id"]} {title}: the quests of node {seen[quests]}')
            continue
        seen[quests] = x["Id"]
        r = hit(x, title, named) or in_series.get(x["Id"])
        if r:
            v, item = r
            notes = v.get("notes") or {}
            out[str(x["Id"])] = {"version": v["version"], "date": v["start"][:10],
                                 "notice": NOTICE["en"].format(notes["en"]) if notes.get("en") else NOTICE["zh-tw"].format(notes["zh-tw"]),
                                 "evidence": item["names"].get("zh-tw")}
        elif all(q in launch_quests for q in quests):
            out[str(x["Id"])] = {"version": "1.0", "date": LAUNCH_DATE, "notice": NOTICE["en"].format(748), "evidence": f"launch client {LAUNCH[:8]}"}
        else:
            left.append(f'{x["Id"]} {title} (quest tree type {x["QuestType"]})')
    used = {e["evidence"] for e in out.values()}
    for table in (named, series):
        for (kind, label, t), (v, item) in table.items():
            if item["names"].get("zh-tw") not in used:
                left.append(f'not matched to a node: {v["version"]} {item["names"].get("zh-tw")}')
    out["_left_out"] = left
    return out


def enemies(released_echoes, extra):
    """Data Bank enemies, keyed by handbook Id. An Overlord or Calamity row (Type 2 or 3) with
    MonsterId 0 that records/enemy-echoes.json does not list stops the run, unless another row of the
    same class and name links an echo: a new boss must be read by hand before its echo is joined."""
    sys.path.insert(0, os.path.join(ROOT, "pipeline"))
    from gametext import GameText
    gt = GameText()
    pin = load("records/pins.json")["arikatsu"]["commit"]
    rows = [h for h in load(f"cache/arikatsu/{pin}/BinData/handbook/monsterhandbook.json") if not h["IsSkin"]]
    info = {m["Id"]: m for m in load(f"cache/arikatsu/{pin}/BinData/monster_Info/monsterinfo.json")}
    hand = {int(k): v for k, v in load("records/enemy-echoes.json").items() if not k.startswith("_")}
    launch = {h["Id"] for h in launch_table(LAUNCH_FILES[3]) if not h.get("IsSkin")}
    launch_table(LAUNCH_FILES[4])  # the launch client's access paths, which build_lookup.py reads
    name = lambda h: (gt.raw(info[h["Id"]]["Name"], "en"), gt.raw(info[h["Id"]]["Name"], "zh-tw"), h["Type"])
    linked = {name(h) for h in rows if h["MonsterId"]}
    out, left = {}, []
    for h in rows:
        i = h["Id"]
        if h["MonsterId"] == 0 and h["Type"] >= 2 and i not in hand and name(h) not in linked:
            raise SystemExit(f"enemy {i} {name(h)}: an Overlord or Calamity row with MonsterId 0 that records/enemy-echoes.json lacks")
        echo = h["MonsterId"] or (hand.get(i) or {}).get("echo")
        if str(i) in extra:
            out[str(i)] = extra[str(i)]
        elif echo and str(echo) in released_echoes:
            e = released_echoes[str(echo)]
            out[str(i)] = {"version": e["version"], "date": e["date"], "notice": e["notice"], "by": "echo",
                           "evidence": f"drops echo {echo}, released {e['version']}; the enemy was released no later"}
        elif i in launch:
            out[str(i)] = {"version": "1.0", "date": LAUNCH_DATE, "notice": NOTICE["en"].format(748), "evidence": f"launch client {LAUNCH[:8]} Data Bank"}
        else:
            left.append(f"{i} {name(h)[0]} / {name(h)[1]}")
    return out, left


def main():
    cand = load("cache/candidates.json")
    versions = load("records/versions.json")
    banners = load("records/banners.json")["featured"]

    # name key -> (version, date, notice id in en/zh-tw) for every item a version lists as new
    new = {"resonators": {}, "weapons": {}, "echoes": {}}
    for v in versions:
        notes = v.get("notes") or {}
        for kind in new:
            for item in (v.get("new") or {}).get(kind, []):
                rec = {"version": v["version"], "date": v["start"][:10], "notes": notes, "names": item["names"]}
                for lang in ("en", "zh-tw"):
                    if item["names"].get(lang):
                        new[kind].setdefault(norm(item["names"][lang]), rec)
    # first featured banner per five-star name
    first_banner = {}
    for b in banners:
        for item in b.get("five_star", []):
            for lang in ("en", "zh-tw"):
                k = norm(item.get(lang))
                if k and k not in first_banner:
                    first_banner[k] = b

    launch_roles = {r["Id"] for r in launch_table(LAUNCH_FILES[0]) if r.get("RoleType") == 1 and not r.get("IsTrial")}
    launch_weapons = {w["ItemId"] for w in launch_table(LAUNCH_FILES[1])}
    launch_echoes = {p["MonsterId"] for p in launch_table(LAUNCH_FILES[2]) if p.get("PhantomType", 1) == 1 and not p.get("ParentMonsterId")}

    out = {"_about": __doc__.strip().splitlines()[0], "resonators": {}, "weapons": {}, "echoes": {}, "sonatas": {}}
    left_out = {k: [] for k in ("resonators", "weapons", "echoes")}
    matched_keys = {k: set() for k in new}

    def keys(c):
        ks = {norm(c["names"].get("en")), norm(c["names"].get("zh-tw"))}
        # The client names each Rover form "Rover: Spectro"; the notes write "Rover (Electro)" or 漂泊者·導電.
        return {k for k in ks if k}

    for kind, launch in (("resonators", launch_roles), ("weapons", launch_weapons), ("echoes", launch_echoes)):
        for c in cand[kind]:
            if not c.get("playable"):
                continue
            hit = next((new[kind][k] for k in keys(c) if k in new[kind]), None)
            if hit:
                for k in keys(c):
                    if k in new[kind]:
                        matched_keys[kind].add(k)
                date, notice = hit["date"], hit["notes"]
                b = next((first_banner[k] for k in keys(c) if k in first_banner), None) if kind != "echoes" else None
                if b and b["version"] == hit["version"]:
                    date = date_of(b.get("start"), [v for v in versions if v["version"] == hit["version"]][0]["start"])
                rec = {"version": hit["version"], "date": date, "notice": NOTICE["en"].format(notice["en"]) if notice.get("en") else NOTICE["zh-tw"].format(notice["zh-tw"])}
                if b and b["version"] == hit["version"] and b.get("notices"):
                    n = b["notices"]
                    rec["banner_notice"] = NOTICE["en"].format(n["en"][0]) if n.get("en") else NOTICE["zh-tw"].format(n["zh-tw"][0]) if n.get("zh-tw") else None
                out[kind][str(c["id"])] = rec
            elif c["id"] in launch:
                out[kind][str(c["id"])] = {"version": "1.0", "date": LAUNCH_DATE, "notice": NOTICE["en"].format(748), "evidence": f"launch client {LAUNCH[:8]}"}
            else:
                left_out[kind].append(f'{c["id"]} {c["names"].get("en")} / {c["names"].get("zh-tw")}')

    extra = load("records/released-extra.json")
    for kind in ("resonators", "weapons", "echoes"):
        for i, rec in extra.get(kind, {}).items():
            out[kind][i] = rec
            left_out[kind] = [x for x in left_out[kind] if not x.startswith(i + " ")]

    # Sonata sets: carried by a released echo
    pin = load("records/pins.json")["arikatsu"]["commit"]
    sonata_of_echo = {}
    for p in load(f"cache/arikatsu/{pin}/BinData/phantom/phantomitem.json"):
        if p.get("PhantomType") == 1 and not p.get("ParentMonsterId"):
            sonata_of_echo.setdefault(str(p["MonsterId"]), set()).update(p.get("FetterGroup") or [])
    if True:
        for eid, sids in sonata_of_echo.items():
            if eid not in out["echoes"]:
                continue
            e = out["echoes"][eid]
            for sid in sids:
                cur = out["sonatas"].get(str(sid))
                if not cur or (e["date"], e["version"]) < (cur["date"], cur["version"]):
                    out["sonatas"][str(sid)] = {"version": e["version"], "date": e["date"], "notice": e["notice"], "evidence": f"carried by echo {eid}"}

    out["enemies"], left_out["enemies"] = enemies(out["echoes"], extra.get("enemies", {}))
    out["story"], left_out["story"], new["story"] = story_acts(versions), [], {}
    side = side_quests(versions)
    side_left = side.pop("_left_out")
    unmatched = {k: sorted({json.dumps(r["names"], ensure_ascii=False) for kk, r in new[k].items() if kk not in matched_keys[k] and not any(norm(n) in matched_keys[k] for n in r["names"].values())}) for k in new if k not in ("story", "enemies")}
    left_out["story"] = out["story"].pop("_left_out") + side_left
    out["story"].update(side)
    with open(os.path.join(ROOT, "records", "released.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1, sort_keys=False)
        f.write("\n")
    print({k: len(v) for k, v in out.items() if k != "_about"})
    if "--report" in sys.argv:
        for k, v in left_out.items():
            print(f"\nleft out ({k}, {len(v)}):", *v, sep="\n  ", file=sys.stderr)
        for k, v in unmatched.items():
            print(f"\nnew in the notes but not matched to a client entry ({k}, {len(v)}):", *v, sep="\n  ", file=sys.stderr)


if __name__ == "__main__":
    main()
