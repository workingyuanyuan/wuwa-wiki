"""Write the community section (社群攻略, /community/) from records/community/: one guide page per
Resonator a guide is about, the tier list page, and the index, in en, zh-tw, zh-cn, ja and ko.

  python3 -I pipeline/build_community.py
  python3 -I pipeline/build_community.py --check <claims.json> [<sources.json>]   # validate one claims file (with sources not yet recorded), write nothing

Run it after pipeline/build_pages.py. Every sentence of a claim is written in each of the five
languages; names inside it come from the site's records in that language (zh-cn from the client's
zh-Hans text), never by conversion.

records/community/sources.json holds one record per guide (a Bilibili video): creator, platform,
title and address as published, publication and reading dates, the video's length in seconds
(`seconds`: a claim's `at` must fall inside it, or the build stops), the game version and server
the creator played, and the subject: the Resonator the guide is about (its slug), or `tier-list`. A
tier list also carries its scale (the creator's tiers, best first), its conditions and its caveat in
each language, and `chartAt`, the second at which the whole chart and its legend are on screen (the
tier page links it there). records/community/claims.json holds one record per rating or piece of advice, with
the second of the video it rests on (`at`) or the id of the creator's comment (`reply`, the pinned
comment included); a page links each source once per section, the anchors stay in the records.
Kinds and fields: `_about` of claims.json.

Every name inside a claim is the Simplified Chinese name (zh-cn) of a thing the site's records hold
and resolves here, or the build stops: Resonators against records/resonators/, weapons against
records/weapons.json, Sonata sets against records/sonatas.json, Echoes against records/echoes.json.
In Korean, a particle right after a placeholder (은/는, 이/가, 을/를, 과/와, 으로/로) is set to fit the
name it becomes.

The site never merges or ranks: every claim is shown under its creator's name, tiers keep the
creator's scale, and rows follow the order of the Resonator list (records/resonator-order.json). Each
subject shows only the guides of the newest game version that covers it; older claims stay in the
records (../COMMUNITY.md).
"""

import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import controls  # noqa: E402  (the default keys that open every guide page)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'src', 'content', 'docs')
REC = os.path.join(ROOT, 'records')
LANGS = ('en', 'zh-tw', 'zh-cn', 'ja', 'ko')
TEXT_LANGS = set(LANGS)
PREFIX = {'en': '', 'zh-tw': 'zh-tw/', 'zh-cn': 'zh-cn/', 'ja': 'ja/', 'ko': 'ko/'}
GUIDE_KINDS = ('pull', 'gain', 'rotation', 'reason', 'tip')
KINDS = GUIDE_KINDS + ('team', 'build', 'tier')
TOPICS = ('gear', 'teams', 'play')  # and 'team:<key>'; pull claims have none
TOPIC_PAGES = ('tier-list',)  # subjects of a source that are not a Resonator

# The columns of a tier chart (the creator's grouping of Resonators, not a tag of the game).
ROLES = {
    'main': {'en': 'Main DPS', 'zh-tw': '主C', 'zh-cn': '主C', 'ja': 'メインアタッカー', 'ko': '메인 딜러'},
    'sub': {'en': 'Sub-DPS', 'zh-tw': '副C', 'zh-cn': '副C', 'ja': 'サブアタッカー', 'ko': '서브 딜러'},
    'support': {'en': 'Support', 'zh-tw': '輔助', 'zh-cn': '辅助', 'ja': 'サポーター', 'ko': '서포터'},
    'healer': {'en': 'Healer', 'zh-tw': '治療', 'zh-cn': '治疗', 'ja': 'ヒーラー', 'ko': '힐러'},
}
# The game's terms (records/terms.json: resonanceChain) with a node's number.
CHAIN = {'en': 'Resonance Chain {n}', 'zh-tw': '共鳴鏈 {n}', 'zh-cn': '共鸣链 {n}', 'ja': '共鳴チェーン{n}', 'ko': '공명 체인 {n}'}

T = {
    'en': dict(
        section='Community guides', resonators='Resonators', topics='Topics', sources='Sources',
        creator='Creator', video='Guide', published='Published', server='Server', version='Version', subject='Subject',
        cn='CN server', cn_creator='CN creator test server', sep=', ', or_=' or ', paren='{a} ({b})',
        idx_desc='Wuthering Waves player guides: {tier}advice on {n} Resonator{s} from {v} guide{vs} on {platforms}.',
        idx_tier='a tier list and ',
        idx_caveat='Every rating and recommendation is a named creator\'s, for the game version and server the creator played, not game data.',
        applies='{versions}, {server}; {n} guide{s} by {creators} ({platforms}, published {dates}; read {read})',
        src_title='{title} ({platform}, {creator}, {date})',
        title='{name} guide', desc='{platforms} creators\' advice on {name}: {topics}.',
        caveat='Every figure is the creator\'s own estimate under the conditions in its row, for the game version and server the creator played.',
        pull='Pulls and Resonance Chain', gear='Weapons and Echoes', teams='Teams and rotations', play='Skills and play',
        advice='Advice ({who})', item='Item', gain='Gain ({who})', cond='Conditions',
        members='Members', rotation='Rotation', reason='Reason', tip='Tip', note='Note',
        weapon='Weapons ({who})', sonata='Sonata Effect', echo='Main Echo', stats='Main stats', subs='Sub-stats',
        tier_title='Tier list', tier_desc='Wuthering Waves tier list{s} for version {v}: {creators} rated {n} Resonators.',
        tier_caveat='A tier means something only within its own list: {scales}. Each creator states other conditions.',
        tier_scale='{who} uses {k} tiers ({a} to {b})',
        tiers='Tiers by Resonator', resonator='Resonator', column='Column ({who})', tier='Tier ({who})',
        conditions='Conditions of each list', scale='Tiers (best first)'),
    'zh-tw': dict(
        section='社群攻略', resonators='共鳴者', topics='主題', sources='來源',
        creator='創作者', video='攻略', published='發布日期', server='伺服器', version='遊戲版本', subject='對象',
        cn='國服', cn_creator='國服創作體驗服', sep='、', or_='或', paren='{a}（{b}）',
        idx_desc='《鳴潮》玩家攻略：{platforms} 上 {v} 份攻略的{tier}對 {n} 名共鳴者的建議。',
        idx_tier='強度榜與',
        idx_caveat='每項評價與建議都是具名創作者對其所玩版本與伺服器的看法，不是遊戲資料。',
        applies='{versions}，{server}；{creators}的 {n} 份攻略（{platforms}，{dates} 發布，{read} 讀取）',
        src_title='{title}（{platform}，{creator}，{date}）',
        title='{name}攻略', desc='{platforms} 攻略創作者對{name}的建議：{topics}。',
        caveat='每項數字都是創作者在該列條件下、於其所玩版本與伺服器的估算。',
        pull='抽取與共鳴鏈', gear='武器與聲骸', teams='配隊與出招順序', play='技能與操作',
        advice='建議（{who}）', item='項目', gain='提升（{who}）', cond='條件',
        members='成員', rotation='出招順序', reason='理由', tip='技巧', note='備註',
        weapon='武器（{who}）', sonata='合鳴效果', echo='首位聲骸', stats='主詞條', subs='副詞條',
        tier_title='強度榜', tier_desc='《鳴潮》{v} 版強度榜：{creators}為 {n} 名共鳴者排的梯度。',
        tier_caveat='梯度只在各自的榜內有意義：{scales}。各榜的評估條件也不同。',
        tier_scale='{who}分 {k} 級（{a} 到 {b}）',
        tiers='各共鳴者的梯度', resonator='共鳴者', column='分欄（{who}）', tier='梯度（{who}）',
        conditions='各榜的評估條件', scale='梯度（高到低）'),
    'zh-cn': dict(
        section='社群攻略', resonators='共鸣者', topics='主题', sources='来源',
        creator='创作者', video='攻略', published='发布日期', server='服务器', version='游戏版本', subject='对象',
        cn='国服', cn_creator='国服创作体验服', sep='、', or_='或', paren='{a}（{b}）',
        idx_desc='《鸣潮》玩家攻略：{platforms} 上 {v} 份攻略的{tier}对 {n} 名共鸣者的建议。',
        idx_tier='强度榜与',
        idx_caveat='每项评价与建议都是具名创作者对其所玩版本与服务器的看法，不是游戏资料。',
        applies='{versions}，{server}；{creators}的 {n} 份攻略（{platforms}，{dates} 发布，{read} 读取）',
        src_title='{title}（{platform}，{creator}，{date}）',
        title='{name}攻略', desc='{platforms} 攻略创作者对{name}的建议：{topics}。',
        caveat='每项数字都是创作者在该行条件下、于其所玩版本与服务器的估算。',
        pull='抽取与共鸣链', gear='武器与声骸', teams='配队与出招顺序', play='技能与操作',
        advice='建议（{who}）', item='项目', gain='提升（{who}）', cond='条件',
        members='成员', rotation='出招顺序', reason='理由', tip='技巧', note='备注',
        weapon='武器（{who}）', sonata='合鸣效果', echo='首位声骸', stats='主词条', subs='副词条',
        tier_title='强度榜', tier_desc='《鸣潮》{v} 版强度榜：{creators}为 {n} 名共鸣者排的梯度。',
        tier_caveat='梯度只在各自的榜内有意义：{scales}。各榜的评估条件也不同。',
        tier_scale='{who}分 {k} 级（{a} 到 {b}）',
        tiers='各共鸣者的梯度', resonator='共鸣者', column='分栏（{who}）', tier='梯度（{who}）',
        conditions='各榜的评估条件', scale='梯度（高到低）'),
    'ja': dict(
        section='コミュニティ攻略', resonators='共鳴者', topics='トピック', sources='出典',
        creator='投稿者', video='攻略（中国語）', published='投稿日', server='サーバー', version='ゲームバージョン', subject='対象',
        cn='中国サーバー', cn_creator='中国版クリエイター体験サーバー', sep='、', or_='または', paren='{a}（{b}）',
        idx_desc='『鳴潮』の攻略：{platforms}の攻略 {v} 件の{tier}共鳴者 {n} 人への助言。',
        idx_tier='ティア表と',
        idx_caveat='どの評価と推奨も、名前のある投稿者がプレイしたバージョンとサーバーでの見解であり、ゲームデータではない。',
        applies='{versions}、{server}；{creators}の攻略 {n} 件（{platforms}、{dates} 投稿、{read} 確認）',
        src_title='{title}（{platform}、{creator}、{date}）',
        title='{name}攻略', desc='{platforms}の攻略投稿者による{name}への助言：{topics}。',
        caveat='どの数値も、投稿者がその行の条件で、プレイしたバージョンとサーバーについて見積もった値である。',
        pull='入手と共鳴チェーン', gear='武器と音骸', teams='編成とスキル回し', play='スキルと操作',
        advice='推奨（{who}）', item='項目', gain='効果（{who}）', cond='条件',
        members='メンバー', rotation='スキル回し', reason='理由', tip='コツ', note='注記',
        weapon='武器（{who}）', sonata='ハーモニー効果', echo='メイン音骸', stats='メインステータス', subs='サブステータス',
        tier_title='ティア表', tier_desc='『鳴潮』Ver.{v}のティア表：{creators}が共鳴者 {n} 人に付けた段階。',
        tier_caveat='段階はそれぞれの表の中でのみ意味を持つ：{scales}。表ごとに評価の条件も異なる。',
        tier_scale='{who}は {k} 段階（{a}〜{b}）',
        tiers='共鳴者ごとの段階', resonator='共鳴者', column='区分（{who}）', tier='段階（{who}）',
        conditions='各表の評価条件', scale='段階（高い順）'),
    'ko': dict(
        section='커뮤니티 공략', resonators='공명자', topics='주제', sources='출처',
        creator='제작자', video='공략(중국어)', published='게시일', server='서버', version='게임 버전', subject='대상',
        cn='중국 서버', cn_creator='중국 서버 크리에이터 체험 서버', sep=', ', or_=' 또는 ', paren='{a}({b})',
        idx_desc='명조 플레이어 공략: {platforms} 공략 {v}건의 {tier}공명자 {n}명에 대한 조언.',
        idx_tier='티어표와 ',
        idx_caveat='모든 평가와 추천은 이름이 밝혀진 제작자가 자신이 플레이한 버전과 서버에서 내린 판단이며 게임 데이터가 아니다.',
        applies='{versions}, {server}; {creators}의 공략 {n}건({platforms}, {dates} 게시, {read} 확인)',
        src_title='{title} ({platform}, {creator}, {date})',
        title='{name} 공략', desc='{platforms} 공략 제작자의 {name} 조언: {topics}.',
        caveat='모든 수치는 제작자가 해당 행의 조건에서, 자신이 플레이한 버전과 서버를 기준으로 추정한 값이다.',
        pull='획득과 공명 체인', gear='무기와 에코', teams='파티와 스킬 순서', play='스킬과 조작',
        advice='추천({who})', item='항목', gain='효과({who})', cond='조건',
        members='멤버', rotation='스킬 순서', reason='이유', tip='팁', note='비고',
        weapon='무기({who})', sonata='화음 이펙트', echo='메인 에코', stats='주 옵션', subs='부 옵션',
        tier_title='티어표', tier_desc='명조 {v} 버전 티어표: {creators}의 공명자 {n}명 등급.',
        tier_caveat='등급은 각 표 안에서만 의미가 있다: {scales}. 표마다 평가 조건도 다르다.',
        tier_scale='{who}의 {k}단계({a}~{b})',
        tiers='공명자별 등급', resonator='공명자', column='구분({who})', tier='등급({who})',
        conditions='각 표의 평가 조건', scale='등급(높은 순)'),
}
# Words of a guide page's description, for the sections the page has.
DESC_TOPIC = {
    'pull': {'en': 'pulls and Resonance Chains', 'zh-tw': '抽取與共鳴鏈', 'zh-cn': '抽取与共鸣链', 'ja': '入手と共鳴チェーン', 'ko': '획득과 공명 체인'},
    'gear': {'en': 'weapons and Echoes', 'zh-tw': '武器與聲骸', 'zh-cn': '武器与声骸', 'ja': '武器と音骸', 'ko': '무기와 에코'},
    'teams': {'en': 'teams', 'zh-tw': '配隊與出招順序', 'zh-cn': '配队与出招顺序', 'ja': '編成とスキル回し', 'ko': '파티와 스킬 순서'},
    'play': {'en': 'play', 'zh-tw': '技能與操作', 'zh-cn': '技能与操作', 'ja': 'スキルと操作', 'ko': '스킬과 조작'},
}
VERSION_WORD = {'en': 'Version {v}', 'zh-tw': '{v} 版', 'zh-cn': '{v} 版', 'ja': 'Ver.{v}', 'ko': '{v} 버전'}
DATES = {'en': ('{a}', '{a} to {b}'), 'zh-tw': ('{a}', '{a} 至 {b}'), 'zh-cn': ('{a}', '{a} 至 {b}'), 'ja': ('{a}', '{a}〜{b}'), 'ko': ('{a}', '{a}~{b}')}
# Title and aliases name the same set of strings in every language: every language's title and these.
INDEX_ALIASES = ['WuWa guides', 'Wuthering Waves guides', '鳴潮攻略', '鸣潮攻略', '社区攻略']
TIER_ALIASES = ['WuWa tier list', 'Wuthering Waves tier list', '鳴潮強度榜', '鸣潮强度榜', '节奏榜', '角色强度榜']
# Names players search a Resonator by besides the client's names (the guide page carries them).
NICKNAMES = {'hsin': ['心月狐']}
CREATORS = {  # creators' names as their channels write them; zh-tw converts the characters only
    '梦轩dada': {'zh-tw': '夢軒dada'},
    '金铃子攻略组': {'zh-tw': '金鈴子攻略組'},
    '绝不是dd': {'zh-tw': '絕不是dd'},
    '打游戏的老二': {'zh-tw': '打遊戲的老二'},
}

# The default keys that open every guide page, so that one page is enough to go from a rotation to the
# keys. The keys themselves are those of records/controls.json, as on systems/controls (controls.py).
KEY_SOURCES = ('input_settings/actionmapping.json', 'input_settings/combinationaction.json', '/Textmaps')
KEYS = {
    'en': dict(title='Default keys', device='Device', switch='Switch to Resonator 1, 2, 3', notes=[
        'A step of another Resonator starts with the switch to that Resonator\'s place in the team (1, 2 or 3), followed by the keys of the moves in order.',
        '{liberation} needs full Resonance Energy, except for Phrolova and Lucilla, who use none. An Intro Skill is a switch made with full Concerto Energy (the teammates\' icons glow) or with Unison.',
        'In abbreviations each letter is one press of a move: E, Q and R are the PC keys of Resonance Skill, Echo Skill and Resonance Liberation; A means Basic Attack, not the A key. EQR is Resonance Skill, Echo Skill, Resonance Liberation; 3A is three Basic Attacks.',
        'When a yellow ring appears around an enemy, a Basic Attack that hits as the rings overlap is a Counterattack ([Controls](/systems/controls/)).']),
    'zh-tw': dict(title='預設按鍵', device='裝置', switch='切換隊員 1、2、3', notes=[
        '換到另一名共鳴者的步驟，以切換到其隊伍位置（1、2 或 3）開頭，之後依序是各招式的按鍵。',
        '{liberation}要共鳴能量全滿才能用，不用共鳴能量的弗洛洛與洛瑟菈除外。變奏是在協奏能量全滿（隊友頭像亮起）或擁有同奏時切換隊員。',
        '縮寫一個字母代表招式按一次：E、Q、R 是共鳴技能、聲骸技能、共鳴解放的 PC 按鍵；A 指普攻，不是 A 鍵。EQR 是共鳴技能、聲骸技能、共鳴解放；3A 是普攻三次。',
        '敵人周圍出現黃色光圈時，在光圈重疊時以普攻命中就是逆勢回擊（[操作方法](/zh-tw/systems/controls/)）。']),
    'zh-cn': dict(title='默认按键', device='设备', switch='切换队员 1、2、3', notes=[
        '换到另一名共鸣者的步骤，以切换到其队伍位置（1、2 或 3）开头，之后依次是各招式的按键。',
        '{liberation}要共鸣能量全满才能用，不用共鸣能量的弗洛洛与洛瑟菈除外。变奏是在协奏能量全满（队友头像亮起）或拥有同奏时切换队员。',
        '缩写一个字母代表招式按一次：E、Q、R 是共鸣技能、声骸技能、共鸣解放的 PC 按键；A 指普攻，不是 A 键。EQR 是共鸣技能、声骸技能、共鸣解放；3A 是普攻三次。',
        '敌人周围出现黄色光圈时，在光圈重叠时以普攻命中就是逆势回击（[操作方法](/zh-cn/systems/controls/)）。']),
    'ja': dict(title='初期設定のキー', device='機器', switch='キャラ1、2、3に切替', notes=[
        '別の共鳴者に移る手順は、チーム内のその位置（1、2、3）への切り替えから始まり、続いて技のキーが順に並ぶ。',
        '{liberation}には満タンの共鳴エネルギーが必要で、共鳴エネルギーを使わないフローヴァとルシラーは例外である。変奏は、協奏エネルギーが満タン（仲間のアイコンが光る）か同奏があるときの切り替えである。',
        '略語は 1 文字が技 1 回を表す：E、Q、R は共鳴スキル、音骸スキル、共鳴解放の PC キーで、A は A キーではなく通常攻撃を指す。EQR は共鳴スキル、音骸スキル、共鳴解放、3A は通常攻撃 3 回である。',
        '敵の周りに黄色い輪が出たら、輪が重なる瞬間に通常攻撃を当てるとパリィになる（[操作方法](/ja/systems/controls/)）。']),
    'ko': dict(title='기본 키', device='기기', switch='1, 2, 3번 파티원 교체', notes=[
        '다른 공명자의 단계는 파티 안의 그 자리(1, 2, 3)로 교체하는 것에서 시작하고, 이어서 기술의 키가 차례로 나온다.',
        '{liberation}은 공명 에너지가 가득 차야 쓸 수 있으며, 공명 에너지를 쓰지 않는 플로로와 루실라는 예외다. 변주는 협주 에너지가 가득 찼거나(파티원의 아이콘이 반짝임) 합일이 있을 때 교체하는 것이다.',
        '약어는 한 글자가 기술 한 번을 뜻한다: E, Q, R은 공명 스킬, 에코 어빌리티, 공명 해방의 PC 키이고, A는 A 키가 아니라 일반 공격이다. EQR은 공명 스킬, 에코 어빌리티, 공명 해방이고 3A는 일반 공격 3번이다.',
        '적 주위에 노란 고리가 나타나면 고리가 겹칠 때 일반 공격을 맞히면 패링이 된다([조작법](/ko/systems/controls/)).']),
}


def key_section(lang):
    """The default keys of the moves a guide names, one row per device."""
    t, k = KEYS[lang], controls.Keys(lang)
    c = controls.TEXT[lang]
    moves = ('attack', None, 'skill', 'liberation', 'echo', 'dodge', 'jump', ('one', 'two', 'three'))
    rows = []
    for device, get in ((c['pc'], k.pc), (c['ps'], lambda *r: k.pad(0, *r)), (c['xbox'], lambda *r: k.pad(1, *r))):
        rows.append([device] + [controls.hold(get('attack'), lang) if m is None else get(*m) if isinstance(m, tuple) else get(m) for m in moves])
    head = [t['device'], c['basic'], c['heavy'], *[k.name(x) for x in ('skill', 'liberation', 'echo')], c['dodge'], c['jump'], t['switch']]
    return [f"## {t['title']}", '', table(head, rows), *[f"- {x.format(liberation=k.name('liberation'))}" for x in t['notes']], '']


def key_sources():
    """[(title, url)] of KEY_SOURCES, as the controls page lists them."""
    return [next((title, url) for title, url in controls.sources() if url.endswith(end)) for end in KEY_SOURCES]


# Korean particles that depend on whether the word before ends in a consonant: (after one, after a vowel).
KO_JOSA = {p: pair for pair in (('은', '는'), ('이', '가'), ('을', '를'), ('과', '와')) for p in pair}


def creator(name, lang):
    return CREATORS.get(name, {}).get(lang, name)


def die(msg):
    raise SystemExit(f'records/community: {msg}')


def load(rel):
    return json.load(open(os.path.join(REC, rel), encoding='utf-8'))


def norm(s):
    return re.sub(r'[\s·・.:：「」『』]', '', s).lower()


class Names:
    """The site's names of Resonators, weapons, Sonata sets and Echoes, by any of their names."""

    def __init__(self):
        self.res = {}
        self.res_by = {}
        for f in sorted(glob.glob(os.path.join(REC, 'resonators', '*.json'))):
            r = json.load(open(f, encoding='utf-8'))
            self.res[r['slug']] = r
            for key in (r['slug'], *r['names'].values(), *NICKNAMES.get(r['slug'], [])):
                self.res_by[norm(key)] = r['slug']
        self.weapons = self._table(load('weapons.json'))
        self.sonatas = self._table(load('sonatas.json'))
        self.echoes = self._table(load('echoes.json'))

    @staticmethod
    def _table(rows):
        by = {}
        for r in rows:
            for key in r['names'].values():
                by.setdefault(norm(key), r['names'])
        return by

    def resonator(self, name):
        slug = self.res_by.get(norm(name))
        if not slug:
            die(f'unknown Resonator {name!r}')
        return slug

    def res_name(self, name, lang):
        return self.res[self.resonator(name)]['names'][lang]

    def _get(self, table, what, name):
        n = table.get(norm(name))
        if not n:
            die(f'unknown {what} {name!r}')
        return n

    def weapon(self, name):
        return self._get(self.weapons, 'weapon', name)

    def sonata(self, name):
        return self._get(self.sonatas, 'Sonata set', name)

    def echo(self, name):
        return self._get(self.echoes, 'Echo', name)


def fill_names(names):
    """The function that fills a claim's placeholders with the names of the page's language."""
    def fill(text, lang):
        """{res:X}, {weapon:X}, {sonata:X}, {echo:X} and {chain:n} in a claim's sentence -> that name in the page's language."""
        def one(m):
            kind, arg = m.group(1), m.group(2)
            if kind == 'res':
                return names.res_name(arg, lang)
            if kind == 'weapon':
                return names.weapon(arg)[lang]
            if kind == 'sonata':
                return names.sonata(arg)[lang]
            if kind == 'echo':
                return names.echo(arg)[lang]
            if not arg.isdigit():
                die(f'{{chain:…}} needs a number: {arg!r}')
            return CHAIN[lang].format(n=arg)
        pat = r'\{(res|weapon|sonata|echo|chain):([^}]+)\}'
        if lang == 'ko':  # a particle right after a name follows the Korean name's last syllable
            def josa(m):
                name = one(m)
                p = m.group(3)
                last = name.rstrip(')）]」』\'" ')[-1:]
                if '0' <= last <= '9':  # a number read in Korean: 0 영, 1 일, 3 삼, 6 육, 7 칠, 8 팔 end in a consonant
                    jong = 0 if last in '2459' else 1
                elif '가' <= last <= '힣':
                    jong = (ord(last) - 0xAC00) % 28
                else:
                    return name + p
                if p in ('로', '으로'):
                    return name + ('로' if jong in (0, 8) else '으로')  # 8: ㄹ
                pair = KO_JOSA[p]
                return name + (pair[0] if jong else pair[1])
            text = re.sub(pat + r'(은|는|이|가|을|를|과|와|으로|로)(?![가-힣])', josa, text)
        out = re.sub(pat, one, text)
        if lang in ('zh-tw', 'zh-cn'):  # a space between a node's number and the Chinese word after it
            out = re.sub(r'((?:共鳴鏈|共鸣链) \d)(?=[\u4e00-\u9fff])', r'\1 ', out)
        if re.search(r'[{}]', out):
            die(f'a brace left in {text!r}')
        return out

    return fill


def order_of_resonators():
    return json.load(open(os.path.join(ROOT, 'records', 'resonator-order.json'), encoding='utf-8'))


def check_langs(c, key):
    if key in c and set(c[key]) != TEXT_LANGS:
        die(f"{key} needs exactly {sorted(TEXT_LANGS)}: {json.dumps(c, ensure_ascii=False)[:120]}")


def validate(claims, sources, names, fill):
    for c in claims:
        s = sources.get(c.get('source'))
        if not s:
            die(f"unknown source {c.get('source')!r}")
        if sum(k in c for k in ('at', 'reply')) != 1:
            die(f'a claim needs one of at, reply: {json.dumps(c, ensure_ascii=False)[:120]}')
        if 'at' in c and not isinstance(c['at'], int):
            die(f"at is a whole number of seconds: {c['at']!r}")
        if 'at' in c:  # a time in the video needs the video's length, and falls inside it
            if not isinstance(s.get('seconds'), int) or s['seconds'] <= 0:
                die(f"source {s['id']} has claims with at but no seconds (the video's duration)")
            if not 0 <= c['at'] < s['seconds']:
                die(f"at {c['at']} is outside {s['id']}, which lasts {s['seconds']} s: {json.dumps(c, ensure_ascii=False)[:120]}")
        kind = c.get('kind')
        if kind not in KINDS:
            die(f'unknown kind {kind!r}')
        if (kind == 'tier') != (s['subject'] == 'tier-list'):
            die(f"tier claims belong to a tier-list source and only there: {json.dumps(c, ensure_ascii=False)[:120]}")
        for key in ('text', 'value', 'cond', 'note', 'label', 'stats', 'subs'):
            if c.get(key) is not None and not (kind == 'tier' and key == 'value'):
                check_langs(c, key)
        keys = {t['key'] for t in claims if t['kind'] == 'team' and t['source'] == c['source']}
        if kind == 'tier':
            names.resonator(c['resonator'])
            if c.get('role') is not None and c['role'] not in ROLES:
                die(f"tier of {c['resonator']}: role is one of {sorted(ROLES)} or absent")
            if c.get('value') not in s.get('scale', []):
                die(f"tier of {c['resonator']}: {c.get('value')!r} is not on the scale of {s['id']}")
        elif kind == 'team':
            if not c.get('key'):
                die('a team needs a key (the creator\'s name for it)')
            c['slugs'] = [[names.resonator(n) for n in slot] for slot in c['members']]
        elif kind == 'build':
            for w in c.get('weapons', []):
                names.weapon(w)
            for g in c.get('sonatas', []):
                names.sonata(g)
            for e in c.get('echoes', []):
                names.echo(e)
        elif kind == 'gain':
            item = c.get('item', {})
            if 'weapon' in item:
                names.weapon(item['weapon'])
            elif not isinstance(item.get('chain'), int):
                die(f'a gain needs an item (chain n or weapon X): {c}')
            if 'value' not in c:
                die(f'a gain needs a value: {c}')
        elif kind == 'rotation':
            if c.get('team') not in keys:
                die(f"rotation: {c.get('team')!r} names no team of {c['source']}")
            if 'text' not in c:
                die('a rotation needs text')
        if kind in ('reason', 'tip'):
            topic = c.get('topic', '')
            if topic not in TOPICS and not (topic.startswith('team:') and topic[5:] in keys):
                die(f'unknown topic {topic!r} (one of {TOPICS} or team:<key of a team of the source>)')
        if kind in ('pull', 'reason', 'tip') and 'text' not in c:
            die(f'{kind} needs text')
        for lang in LANGS:  # every placeholder resolves in every language
            for key in ('text', 'value', 'cond', 'note', 'label', 'stats', 'subs'):
                if c.get(key) and kind != 'tier':
                    fill(c[key][lang], lang)


def yaml_str(s):
    return json.dumps(s, ensure_ascii=False)


def table(head, rows):
    out = ['| ' + ' | '.join(head) + ' |', '| ' + ' | '.join('---' for _ in head) + ' |']
    out += ['| ' + ' | '.join(str(x).replace('|', '／').replace('\n', ' ') for x in r) + ' |' for r in rows]
    return '\n'.join(out) + '\n'


def main():
    path = os.path.join(REC, 'community', 'sources.json')
    sources = {s['id']: s for s in json.load(open(path, encoding='utf-8'))['sources']} if os.path.exists(path) else {}
    path = os.path.join(REC, 'community', 'claims.json')
    claims = json.load(open(path, encoding='utf-8'))['claims'] if os.path.exists(path) else []
    check = sys.argv[1:2] == ['--check']
    if check:
        if len(sys.argv) not in (3, 4):
            raise SystemExit('usage: build_community.py --check <claims.json> [<sources.json>]')
        data = json.load(open(sys.argv[2], encoding='utf-8'))
        claims = data['claims'] if isinstance(data, dict) else data
        if len(sys.argv) == 4:  # sources not yet in records/community/sources.json (a batch in staging)
            extra = json.load(open(sys.argv[3], encoding='utf-8'))
            sources.update({s['id']: s for s in (extra['sources'] if isinstance(extra, dict) else extra)})
    names = Names()
    order = [s for s in order_of_resonators() if s in names.res]

    fill = fill_names(names)

    for x in sources.values():
        if x.get('server') not in ('cn', 'cn_creator'):
            die(f"{x['id']}: server is cn or cn_creator, not {x.get('server')!r}")
        if 'chartAt' in x and not (type(x['chartAt']) is type(x.get('seconds')) is int and 0 <= x['chartAt'] < x['seconds']):  # no booleans
            die(f"{x['id']}: chartAt {x['chartAt']!r} is not a whole second of the video (seconds: {x.get('seconds')!r})")
    validate(claims, sources, names, fill)
    if check:
        print(f'claims valid: {len(claims)} in {sys.argv[2]}')
        return

    def vkey(s):
        return tuple(int(x) for x in s['version'].split('.'))

    for x in sources.values():
        if x['subject'] not in order and x['subject'] not in TOPIC_PAGES:
            die(f"{x['id']}: subject {x['subject']!r} is neither a Resonator nor one of {TOPIC_PAGES}")
    rank = order + list(TOPIC_PAGES)
    subjects = [s for s in rank if any(sources[c['source']]['subject'] == s for c in claims)]

    def newest(subj):
        srcs = [s for s in sources.values() if s['subject'] == subj and any(c['source'] == s['id'] for c in claims)]
        top = max(map(vkey, srcs))
        return sorted((s for s in srcs if vkey(s) == top), key=lambda s: s['published'], reverse=True)

    guide_pages = []
    for lang in LANGS:
        t, p = T[lang], PREFIX[lang]
        shown_srcs = {}

        def who(s):
            return creator(s['creator'], lang)

        def res_link(slug):
            return f"[{names.res[slug]['names'][lang]}](/{p}resonators/{slug}/)"

        def paren(a, b):
            return t['paren'].format(a=a, b=b)

        def platforms(srcs):
            ps = sorted({x['platform'] for x in srcs})
            return ' and '.join(ps) if lang == 'en' and len(ps) == 2 else t['sep'].join(ps)

        def applies(srcs):
            vs = sorted({s['version'] for s in srcs}, key=lambda v: tuple(map(int, v.split('.'))))
            dates = sorted(s['published'] for s in srcs)
            one, two = DATES[lang]
            return t['applies'].format(
                versions=t['sep'].join(VERSION_WORD[lang].format(v=v) for v in vs),
                server=t['sep'].join(t[x] for x in sorted({s['server'] for s in srcs})),
                n=len(srcs), s='' if len(srcs) == 1 else 's', platforms=platforms(srcs),
                creators=t['sep'].join(dict.fromkeys(who(s) for s in srcs)),
                dates=(one.format(a=dates[0]) if dates[0] == dates[-1] else two.format(a=dates[0], b=dates[-1])),
                read=t['sep'].join(sorted({s['read'] for s in srcs})))

        def front(title, desc, appl, caveat, srcs, aliases, more=()):
            fm = ['---', f'title: {yaml_str(title)}', f'description: {yaml_str(desc)}', 'aliases:']
            fm += [f'  - {yaml_str(a)}' for a in aliases if a != title]
            fm += [f'appliesTo: {yaml_str(appl)}', f"lastVerified: {max(s['read'] for s in srcs)}", f'caveat: {yaml_str(caveat)}', 'sources:']
            for s in srcs:
                fm += [f"  - title: {yaml_str(t['src_title'].format(title=s['title'], platform=s['platform'], creator=who(s), date=s['published']))}", f"    url: {s['url']}"]
            for name, url in more:
                fm += [f'  - title: {yaml_str(name)}', f'    url: {url}']
            return fm + ['---', '']

        def write(rel, fm, body):
            out = os.path.join(DOCS, p + 'community', rel)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, 'w', encoding='utf-8').write('\n'.join(fm + [body.rstrip('\n'), '']))

        def anchor(s, c):
            """Where a claim is shown: the video at the second, or the creator's comment under it."""
            if 'reply' in c:
                return f"{s['url']}#reply{c['reply']}"
            return f"{s['url']}?t={c['at']}"

        def chart(s, tiers):
            """Where a tier list is shown: the second of its whole chart, else its first claim's."""
            if 'chartAt' in s:
                return f"{s['url']}?t={s['chartAt']}"
            return anchor(s, next(c for c in tiers if c['source'] == s['id']))

        # ---- the guide pages of the Resonators
        for subj in [x for x in subjects if x not in TOPIC_PAGES]:
            srcs = newest(subj)
            ids = {s['id'] for s in srcs}
            cs = [c for c in claims if c['source'] in ids]

            def text(c):
                return fill(c['text'][lang], lang)

            def label(c):
                return {'reason': t['reason'], 'tip': t['tip'], 'pull': t['tip'], 'rotation': t['rotation']}[c['kind']]

            def item_label(item):
                if 'chain' in item:
                    return CHAIN[lang].format(n=item['chain'])
                return names.weapon(item['weapon'])[lang]

            def at(c):
                # A claim from a comment (`reply`) comes after those from the video.
                return (1 if 'reply' in c else 0, c.get('at', 0))

            # Each part of a page (h2) holds every guide's advice on it, newest guide first; a guide's
            # first table in a part links it (../COMMUNITY.md: each section links each source once).
            def part_pull(s, mine, head):
                out = []
                pulls = sorted([c for c in mine if c['kind'] == 'pull'], key=at)
                gains = sorted([c for c in mine if c['kind'] == 'gain' and 'chain' in c['item']], key=lambda c: c['item']['chain'])
                if pulls:
                    out += [table([t['advice'].format(who=head())], [[text(c)] for c in pulls])]
                if gains:
                    out += [table([t['item'], t['gain'].format(who=head()), t['cond']],
                                  [[item_label(c['item']), fill(c['value'][lang], lang), fill(c['cond'][lang], lang) if c.get('cond') else '—'] for c in gains])]
                return out

            def part_tips(topic):
                def part(s, mine, head):
                    rows = sorted([c for c in mine if c.get('topic') == topic], key=at)
                    return [table(['', head()], [[label(c), text(c)] for c in rows])] if rows else []
                return part

            def part_gear(s, mine, head):
                out = []
                for b in sorted([c for c in mine if c['kind'] == 'build'], key=at):
                    # A build without weapons (its weapons cited at another second) heads its table with the creator alone.
                    rows = [[t['weapon'].format(who=head()), t['sep'].join(names.weapon(w)[lang] for w in b['weapons'])]] if b.get('weapons') else [['', head()]]
                    if b.get('sonatas'):
                        rows.append([t['sonata'], t['or_'].join(names.sonata(g)[lang] for g in b['sonatas'])])
                    if b.get('echoes'):
                        rows.append([t['echo'], t['or_'].join(names.echo(e)[lang] for e in b['echoes'])])
                    for key in ('stats', 'subs', 'note'):
                        if b.get(key):
                            rows.append([t[key], fill(b[key][lang], lang)])
                    out += [table(rows[0], rows[1:])]
                gains = sorted([c for c in mine if c['kind'] == 'gain' and 'weapon' in c['item']], key=at)
                if gains:
                    out += [table([t['item'], t['gain'].format(who=head()), t['cond']],
                                  [[item_label(c['item']), fill(c['value'][lang], lang), fill(c['cond'][lang], lang) if c.get('cond') else '—'] for c in gains])]
                out += part_tips('gear')(s, mine, head)
                return out

            def part_teams(s, mine, head):
                out = part_tips('teams')(s, mine, head)
                for tm in sorted([c for c in mine if c['kind'] == 'team'], key=at):
                    key = tm['key']
                    rows = [[t['members'], ' + '.join(t['or_'].join(res_link(x) for x in slot) for slot in tm['slugs'])]]
                    if tm.get('note'):
                        rows.append([t['note'], fill(tm['note'][lang], lang)])
                    rest = sorted([c for c in mine if c.get('team') == key and c['kind'] == 'rotation'], key=at)
                    rest += sorted([c for c in mine if c.get('topic') == 'team:' + key], key=at)
                    rows += [[label(c), text(c)] for c in rest]
                    heading = fill(tm['label'][lang], lang) if tm.get('label') else t['sep'].join(names.res[x[0]]['names'][lang] for x in tm['slugs'])
                    out += [f'### {heading}', '', table(['', head()], rows)]
                return out

            parts = [('pull', part_pull), ('gear', part_gear), ('teams', part_teams), ('play', part_tips('play'))]
            body = []
            for key, part in parts:
                got = []
                for s in srcs:
                    linked = []

                    def head(s=s, linked=linked):
                        """The source's name for a table header: a link the first time in a part (h2)."""
                        if linked:
                            return who(s)
                        linked.append(True)
                        return f"[{who(s)}]({s['url']})"
                    got += part(s, [c for c in cs if c['source'] == s['id']], head)
                if got:
                    body += [f"## {t[key]}", ''] + got
            shown = [k for k, _ in parts if f"## {t[k]}" in body]
            res = names.res[subj]
            name = res['names'][lang]
            titles = [T[x]['title'].format(name=res['names'][x]) for x in LANGS]
            titles += [T['zh-cn']['title'].format(name=n) for n in NICKNAMES.get(subj, [])]
            desc = t['desc'].format(name=name, platforms=platforms(srcs), topics=t['sep'].join(DESC_TOPIC[k][lang] for k in shown))
            fm = front(t['title'].format(name=name), desc, applies(srcs), t['caveat'], srcs, list(dict.fromkeys(titles)), key_sources())
            write(f'{subj}.md', fm, '\n'.join(key_section(lang) + body))
            for s in srcs:
                shown_srcs[s['id']] = s
            if subj not in guide_pages:
                guide_pages.append(subj)

        # ---- the tier list: one column per list, rows in the Resonator list's order
        tier_srcs = newest('tier-list') if 'tier-list' in subjects else []
        if tier_srcs:
            tiers = [c for c in claims if c['kind'] == 'tier' and c['source'] in {s['id'] for s in tier_srcs}]
            rated = [x for x in order if any(names.resonator(c['resonator']) == x for c in tiers)]
            by = {}
            for c in tiers:
                by.setdefault((c['source'], names.resonator(c['resonator'])), []).append(c)
            heads = []
            with_roles = {s['id'] for s in tier_srcs if any(c.get('role') for c in tiers if c['source'] == s['id'])}
            for s in tier_srcs:
                heads += [t['tier'].format(who=f"[{who(s)}]({chart(s, tiers)})")]
                if s['id'] in with_roles:
                    heads += [t['column'].format(who=who(s))]
            rows = []
            for slug in rated:
                row = [res_link(slug)]
                for s in tier_srcs:
                    mine = by.get((s['id'], slug), [])
                    row += [t['sep'].join(dict.fromkeys(c['value'] for c in mine)) or '—']
                    if s['id'] in with_roles:
                        row += [t['sep'].join(paren(ROLES[c['role']][lang], c['value']) if len({x['value'] for x in mine}) > 1 else ROLES[c['role']][lang] for c in mine if c.get('role')) or '—']
                rows.append(row)
            cond_rows = [[f"[{who(s)}]({chart(s, tiers)})", s['conditions'][lang], t['sep'].join(s['scale'])] for s in tier_srcs]
            body = [f"## {t['tiers']}", '', table([t['resonator'], *heads], rows),
                    f"## {t['conditions']}", '', table([t['creator'], t['cond'], t['scale']], cond_rows)]
            v = max(s['version'] for s in tier_srcs)
            desc = t['tier_desc'].format(s='' if len(tier_srcs) == 1 else 's', v=v, creators=t['sep'].join(dict.fromkeys(who(s) for s in tier_srcs)), n=len(rated))
            scales = t['sep'].join(t['tier_scale'].format(who=who(s), k=len(s['scale']), a=s['scale'][0], b=s['scale'][-1]) for s in tier_srcs)
            # One list: its own caveat (what its tiers weigh); several: each keeps its scale.
            caveat = tier_srcs[0]['caveat'][lang] if len(tier_srcs) == 1 else t['tier_caveat'].format(scales=scales)
            titles = [T[x]['tier_title'] for x in LANGS] + TIER_ALIASES
            fm = front(t['tier_title'], desc, applies(tier_srcs), caveat, tier_srcs, list(dict.fromkeys(titles)))
            write('tier-list.md', fm, '\n'.join(body))
            for s in tier_srcs:
                shown_srcs[s['id']] = s
            if 'tier-list' not in guide_pages:
                guide_pages.append('tier-list')

        # ---- index: the tier list, the guide pages in the Resonator list's order, then the sources shown
        srcs = sorted(shown_srcs.values(), key=lambda s: (rank.index(s['subject']), s['published']))

        def subj_link(subj):
            if subj in TOPIC_PAGES:
                return f"[{t['tier_title']}](/{p}community/{subj}/)"
            return res_link(subj)
        rows = [[who(s), f"[{s['title']}]({s['url']})", s['published'], t[s['server']], VERSION_WORD[lang].format(v=s['version']), subj_link(s['subject'])] for s in srcs]
        res_pages = [x for x in guide_pages if x not in TOPIC_PAGES]
        body = []
        if tier_srcs:
            body += [f"## {t['topics']}", '', f"- [{t['tier_title']}](/{p}community/tier-list/)", '']
        body += [f"## {t['resonators']}", '', *[f"- [{t['title'].format(name=names.res[x]['names'][lang])}](/{p}community/{x}/)" for x in res_pages], '',
                 f"## {t['sources']}", '', table([t['creator'], t['video'], t['published'], t['server'], t['version'], t['subject']], rows)]
        n = len(res_pages)
        desc = t['idx_desc'].format(n=n, s='' if n == 1 else 's', v=len(srcs), vs='' if len(srcs) == 1 else 's', platforms=platforms(srcs),
                                    tier=t['idx_tier'] if tier_srcs else '')
        titles = [T[x]['section'] for x in LANGS] + INDEX_ALIASES
        fm = front(t['section'], desc, applies(srcs), t['idx_caveat'], srcs, list(dict.fromkeys(titles)))
        write('index.md', fm, '\n'.join(body))
    # The sidebar lists the pages after the index (astro.config.mjs reads this file): the tier list, then the Resonators.
    sidebar = [x for x in guide_pages if x in TOPIC_PAGES] + [x for x in guide_pages if x not in TOPIC_PAGES]
    open(os.path.join(ROOT, 'src', 'community-guides.json'), 'w', encoding='utf-8').write(json.dumps(sidebar) + '\n')
    print('community pages written:', len(LANGS), 'languages,', len(sidebar), 'pages besides the index,', len(claims), 'claims')


if __name__ == '__main__':
    main()
