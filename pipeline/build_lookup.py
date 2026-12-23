"""Write records/enemies.json and records/materials.json from the pinned client data.

Usage: python3 -I pipeline/build_lookup.py [--report]
Run after build_records.py and released.py; reads cache/arikatsu/<commit>/ (fetch_data.py) and
records/ (released.json, echoes.json, weapons.json, resonators/, versions.json, enemy-echoes.json).
Exit 1 (writing nothing) on a table or text that cannot be read as expected.

Enemies: the Data Bank's rows (handbook/monsterhandbook) without the IsSkin variants, named by
monster_Info/monsterinfo (the handbook's own name key is empty for most rows). Rows with the same
name in all five languages and the same class are one enemy (the Data Bank lists some bosses
twice). An enemy is written when released.json "enemies" lists any of its rows (fail closed).
Fields: class (the handbook's Type 0-3, named by the echo class texts Text_CalabashCatchGain_<n>),
attributes (monsterinfo.ElementIdArray, named by element_info), the echo it drops (the row's
MonsterId, or records/enemy-echoes.json), and the materials whose boss-challenge path names it.
The Data Bank's description text (DiscoveredDes) and its empty ResistanceElement are not read; a
raised resistance comes only from an official enemy notice (records/enemy-notices.json).

Materials: every item that a released Resonator's or weapon's records list as a cost (ascension,
skill levels, Forte nodes, weapon ascension), with the Resonators and weapons that use it, its
inventory group (iteminfo.ShowTypes, named by item/itemshowtype; two ids named alike are one group)
and the ways to obtain it that the client's access paths (iteminfo.ItemAccess, accesspath/accesspath)
give and that are known to be open (fail closed):
  - kept: synthesis (SkipName 21), supply chests (28), enrichment areas (15), the Exchange (3) and
    drops of an enemy family (37);
  - a boss challenge (52 with Val2 21 or 7): kept when the boss it names is a released enemy, and
    linked to that enemy; a name that matches no Data Bank enemy stops the run unless BOSS_NAMES
    maps it (to the Data Bank's name, or to None: kept as a place is, unlinked);
  - a place (Type 1 texts, shops: SkipName 0, Forgery Challenges: 52 with Val2 4): kept when the
    launch client holds the same path, or its zh-tw text names an area that a version's notes list
    as new (records/versions.json);
  - left out: the "early access" duplicates (SkipName 1, gated by FunctionOpenCheckMap), events and
    modes (52 with Val2 19), and any other kind, which is listed with --report.
A path text is the client's own label in each language; a path some language lacks is left out.
"""
import collections
import glob
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'pipeline'))
from gametext import GameText  # noqa: E402

LANGS = ('en', 'zh-tw', 'zh-cn', 'ja', 'ko')
LAUNCH = '2330710a54711f6391b18d58166728a50605bf95'
# A boss challenge path names its boss as the Data Bank does, except these (zh-tw path name -> zh-tw enemy
# name, or None: no Data Bank row of that name, so the path is kept only as a place is, unlinked).
BOSS_NAMES = {
    '歲主「角」': '角',  # the Sentinel's title in front of the name
    '傷痕': None,  # the weekly challenge; the Data Bank lists only 傷痕·異生夢魘 and 傷痕·光暗逆位, which the path does not name
    '芬萊克·異海歸途': '芬萊克',  # the challenge's name for Fenrico (echo 共鳴迴響·芬萊克)
    '迷惘之獸·刻托': '刻托',  # paths 242000, the boss challenge's name for Ceto
    '遺恨的葬列·波萊莫斯': '波萊莫斯',  # path 241000, the boss challenge's name for Polemos
}


def load(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return json.load(f)


def norm(s):
    s = unicodedata.normalize('NFKC', s or '').lower()
    return re.sub(r"[\s·・•‧:：\-–()（）\[\]「」]", '', s)


class Fail(Exception):
    pass


def main():
    gt = GameText()
    pin = load('records/pins.json')['arikatsu']['commit']
    bd = lambda t: load(f'cache/arikatsu/{pin}/BinData/{t}.json')
    report = '--report' in sys.argv

    def text(key, what):
        t = {lang: gt.raw(key, lang) for lang in LANGS}
        if not all(t.values()):
            raise Fail(f'{what}: text {key} missing in {[k for k, v in t.items() if not v]}')
        return t

    def maybe(key):
        t = {lang: gt.raw(key, lang) for lang in LANGS}
        return t if all(t.values()) else None

    released = load('records/released.json')
    terms = load('records/terms.json')
    echoes = {e['id']: e for e in load('records/echoes.json')}
    hand = {int(k): v for k, v in load('records/enemy-echoes.json').items() if not k.startswith('_')}

    # ------------------------------------------------------------ enemies
    info = {m['Id']: m for m in bd('monster_Info/monsterinfo')}
    rows = [h for h in bd('handbook/monsterhandbook') if not h['IsSkin']]
    groups = collections.OrderedDict()
    for h in sorted(rows, key=lambda h: (h['Type'], h['SortId'], h['Id'])):
        names = text(info[h['Id']]['Name'], f"enemy {h['Id']}")
        groups.setdefault((tuple(names.values()), h['Type']), []).append((h, names))
    enemies, left = [], []
    for (_, typ), members in groups.items():
        ids = [h['Id'] for h, _ in members]
        rel = [released['enemies'][str(i)] for i in ids if str(i) in released.get('enemies', {})]
        names = members[0][1]
        if not rel:
            left.append(f"{ids} {names['en']} / {names['zh-tw']}")
            continue
        elems = {tuple(info[i]['ElementIdArray']) for i in ids}
        if len(elems) != 1:
            raise Fail(f'enemy {ids}: rows disagree on attributes {elems}')
        drops = set()
        for h, _ in members:
            e = h['MonsterId'] or (hand.get(h['Id']) or {}).get('echo')
            if e and e in echoes:
                drops.add(e)
                en = echoes[e]['names']
                if h['MonsterId'] == 0 and not all(norm(names[lang]) in norm(en[lang]) for lang in LANGS):
                    raise Fail(f'enemy {ids}: echo {e} of records/enemy-echoes.json is not named after it in every language')
        drops = sorted(drops)
        first = min(rel, key=lambda r: (r['date'], [int(x) for x in r['version'].split('.')]))
        enemies.append({
            'id': ids[0], 'ids': ids, 'names': names,
            'class': {'id': typ, 'names': terms['echoClasses'][str(typ)]['names']},
            'attributes': [{'id': a, 'names': terms['attributes'][str(a)]['names']} for a in info[ids[0]]['ElementIdArray']],
            'echoes': drops,
            'release': {k: first[k] for k in ('version', 'date', 'notice', 'evidence') if k in first},
        })
    # Raised resistances an official enemy notice states (records/enemy-notices.json, read by hand).
    elem_ids = {v['names']['zh-tw']: int(k) for k, v in terms['attributes'].items()}
    by_zh = {norm(e['names']['zh-tw']): e for e in enemies}
    for n in load('records/enemy-notices.json')['enemies']:
        e = by_zh.get(norm(n['name']))
        if not e:
            raise Fail(f"enemy-notices.json: {n['name']} is not a released enemy")
        els = []
        for r in n['resistance']:
            m = re.fullmatch(r'該敵人(.+?)傷害抗性提高', r['text'])
            if not m or m.group(1) not in elem_ids:
                raise Fail(f"enemy-notices.json: cannot read {r['text']}")
            els.append(elem_ids[m.group(1)])
        e['raisedResistance'] = {'attributes': [{'id': a, 'names': terms['attributes'][str(a)]['names']} for a in els],
                                 'notice': n['notice'], 'title': n['title'], 'date': n['date']}
    by_echo = collections.defaultdict(list)
    for en in enemies:
        for e in en['echoes']:
            by_echo[e].append(en['id'])
    orphan = [e for e in echoes if e not in by_echo]
    if orphan:
        raise Fail(f'released echoes no released enemy drops: {orphan}')

    # ------------------------------------------------------------ materials
    use = collections.defaultdict(lambda: {'resonators': set(), 'weapons': set()})

    def walk(o, kind, who):
        if isinstance(o, dict):
            for m in o.get('materials') or []:
                use[m['id']][kind].add(who)
            for v in o.values():
                walk(v, kind, who)
        elif isinstance(o, list):
            for v in o:
                walk(v, kind, who)
    for p in sorted(glob.glob(os.path.join(ROOT, 'records', 'resonators', '*.json'))):
        r = json.load(open(p, encoding='utf-8'))
        walk({k: r[k] for k in ('ascension', 'skills', 'statNodes')}, 'resonators', r['slug'])
    for w in load('records/weapons.json'):
        walk(w['ascension'], 'weapons', w['id'])

    items = {i['Id']: i for i in bd('item/iteminfo')}
    shows = {s['Id']: s for s in bd('item/itemshowtype')}
    paths = {a['Id']: a for a in bd('accesspath/accesspath')}
    launch_file = os.path.join(ROOT, 'cache', 'arikatsu', LAUNCH, 'BinData', 'accesspath', 'accesspath.json')
    if not os.path.exists(launch_file):
        raise Fail(f'{launch_file} missing: run released.py, which fetches the launch tables')
    launch_paths = {a['Id']: a for a in json.load(open(launch_file, encoding='utf-8'))}
    areas = [(a['names']['zh-tw'], v['version']) for v in load('records/versions.json')
             for a in (v.get('new') or {}).get('areas', []) if a['names'].get('zh-tw')]
    enemy_by_name = {norm(e['names']['zh-tw']): e for e in enemies}
    all_enemy_names = {norm(gt.raw(info[h['Id']]['Name'], 'zh-tw')) for h in rows}

    def place_ok(pid, a, zh):
        la = launch_paths.get(pid)
        if la and la['Description'] == a['Description']:
            return 'launch client'
        hit = next((f'area {n} new in {v}' for n, v in areas if norm(n) in norm(zh)), None)
        return hit

    materials, dropped = [], collections.Counter()
    for mid in sorted(use):
        it = items.get(mid)
        if not it:
            raise Fail(f'material {mid} not in iteminfo')
        gid = it['ShowTypes'][0] if it['ShowTypes'] else None
        if gid is None:
            raise Fail(f'material {mid}: no ShowTypes')
        obtain = []
        for pid in it['ItemAccess']:
            a = paths.get(pid)
            if not a:
                dropped['path missing'] += 1
                continue
            t = maybe(a['Description'])
            if not t:
                dropped['text missing in a language'] += 1
                continue
            sk, v2 = a['SkipName'], a['Val2']
            entry = {'id': pid, 'text': t}
            if a['Type'] == 1 or sk == 0 or (sk == 52 and v2 == '4'):
                why = place_ok(pid, a, t['zh-tw'])
                if not why:
                    dropped['place not known to be open'] += 1
                    if report:
                        print(f"  left out (place): {pid} {t['zh-tw']} for {mid}", file=sys.stderr)
                    continue
                entry['kind'] = 'place'
                entry['evidence'] = why
            elif sk in (21, 28, 15, 3, 37):
                entry['kind'] = {21: 'synthesis', 28: 'chest', 15: 'enrichment', 3: 'exchange', 37: 'drop'}[sk]
            elif sk == 52 and v2 in ('21', '7'):
                m = re.fullmatch(r'(.+?)挑戰獲[得取]', t['zh-tw'])
                if not m:
                    raise Fail(f'boss path {pid}: unexpected text {t["zh-tw"]}')
                if m.group(1) in BOSS_NAMES and BOSS_NAMES[m.group(1)] is None:
                    why = place_ok(pid, a, t['zh-tw'])
                    if not why:
                        dropped['place not known to be open'] += 1
                        continue
                    entry.update(kind='boss', evidence=why)
                    if not any(o['text'] == t for o in obtain):
                        obtain.append(entry)
                    continue
                boss = norm(BOSS_NAMES.get(m.group(1), m.group(1)))
                if boss not in all_enemy_names:
                    raise Fail(f'boss path {pid} {t["zh-tw"]}: no Data Bank enemy of that name; add it to BOSS_NAMES after reading')
                if boss not in enemy_by_name:
                    dropped['boss not released'] += 1
                    continue
                entry['kind'] = 'boss'
                entry['enemy'] = enemy_by_name[boss]['id']
            elif sk == 1 or (sk == 52 and v2 == '19'):
                dropped['early access or event'] += 1
                continue
            else:
                dropped[f'other kind {a["Type"]}/{sk}/{v2}'] += 1
                if report:
                    print(f"  left out (kind): {pid} {t['zh-tw']}", file=sys.stderr)
                continue
            if not any(o['text'] == t for o in obtain):
                obtain.append(entry)
        materials.append({
            'id': mid, 'names': text(it['Name'], f'material {mid}'), 'quality': it['QualityId'],
            'group': {'id': gid, 'names': text(shows[gid]['Name'], f'show type {gid}')},
            'sort': it['SortIndex'],
            'usedBy': {'resonators': sorted(use[mid]['resonators']), 'weapons': sorted(use[mid]['weapons'])},
            'obtain': obtain,
        })
    for en in enemies:
        en['materials'] = [m['id'] for m in materials if any(o.get('enemy') == en['id'] for o in m['obtain'])]

    for name, data in (('enemies.json', enemies), ('materials.json', materials)):
        path = os.path.join(ROOT, 'records', name)
        new = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
        old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if old != new:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new)
    print(f'enemies: {len(enemies)} written, {len(left)} without release evidence; materials: {len(materials)}, '
          f'{sum(len(m["obtain"]) for m in materials)} ways to obtain kept; left out: {dict(dropped)}')
    if report:
        print('enemies left out:', *left, sep='\n  ', file=sys.stderr)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Fail as e:
        print('FAILED:', e, file=sys.stderr)
        sys.exit(1)
