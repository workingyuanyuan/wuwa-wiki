"""Write the pages that come from records, in English, Traditional Chinese, Simplified Chinese,
Japanese and Korean.

Usage: python3 -I pipeline/build_pages.py [--verified-on YYYY-MM-DD]
Reads records/ only (no cache, no network) and writes, below src/content/docs/ and the same path
under zh-tw/, zh-cn/, ja/ and ko/:
  resonators/index.md, resonators/<slug>.md, resonators/<slug>/profile.md
  weapons/index.md, weapons/<type>.md
  echoes/index.md, echoes/cost-4.md, echoes/cost-3.md, echoes/cost-1.md, echoes/main-stats.md
  (records/echo-stats.json)
  sonatas.md
  enemies/index.md, enemies/<class>.md (records/enemies.json)
  materials/index.md, materials/<group>.md (records/materials.json)
  versions/index.md, versions/<x-y>.md
  story/index.md, story/chapter-<n>/index.md, story/chapter-<n>/<act>.md (the main story, from
  records/story/), and for each other story section in records/story/ (the companion stories)
  story/<section>/index.md and story/<section>/<slug>.md, <section> from the client's English name
  of the quest type (companion-stories); story/index.md links each section and its pages
and records/resonator-order.json (slugs in release order) and records/sidebar.json (the lists the sidebar
needs). Pages it wrote earlier that no record backs any more are removed. Do not edit the pages
it writes: change the record or this script.

The game's own text (skills, Resonance Chain, weapon passives, Echo Skills, Sonata effects,
profiles, stories, cherished items, voice lines) is shown in each language's edition exactly as
the record holds it, as block quotes (pipeline/pagetext.py); zh-cn pages take the zh-cn record
text, not a conversion. Everything else on a page is a fact from the records in our own words.
"""
import argparse
from datetime import date
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pagetext import (LANGS, PRE, MAX_DESC, AND, OBJ, SUBJ, TOPIC, cell, frontmatter, headings, josa,  # noqa: E402
                      quoted)
import damage  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'src', 'content', 'docs')
VERIFIED_ON = None
EN, TW, CN, JA, KO = LANGS
FOLDER = {EN: '', TW: 'zh-tw', CN: 'zh-cn', JA: 'ja', KO: 'ko'}
GENERATED = ('resonators', 'weapons', 'echoes', 'enemies', 'materials', 'versions', 'sonatas.md')
NOTICE = {
    EN: 'https://wutheringwaves.kurogames.com/en/main/news/detail/{}',
    TW: 'https://wutheringwaves.kurogames.com/zh-tw/main/news/detail/{}',
    JA: 'https://wutheringwaves.kurogames.com/jp/main/news/detail/{}',
    KO: 'https://wutheringwaves.kurogames.com/kr/main/news/detail/{}',
    CN: 'https://mc.kurogames.com/main/news/detail/{}',
}
ART = {'url': 'https://wutheringwaves.kurogames.com/en/main#resonator',
       'title': {EN: 'Official website: Resonators', TW: '官方網站：共鳴者', CN: '官方网站：共鸣者',
                 JA: '公式サイト：共鳴者', KO: '공식 사이트: 공명자'},
       'file': {EN: 'Image file', TW: '圖檔', CN: '图档', JA: '画像ファイル', KO: '이미지 파일'},
       'form': {'female': {EN: 'female', TW: '女性', CN: '女性', JA: '女性', KO: '여성'},
                'male': {EN: 'male', TW: '男性', CN: '男性', JA: '男性', KO: '남성'}}}
# The official art of each resonator (records/art.json; pipeline/fetch_art.py writes the files).
ART_FILES = json.load(open(os.path.join(ROOT, 'records', 'art.json'), encoding='utf-8'))['resonators']


def load(rel):
    with open(os.path.join(ROOT, 'records', rel), encoding='utf8') as f:
        return json.load(f)


TERMS = load('terms.json')
PIN = load('pins.json')['arikatsu']
RELEASED = load('released.json')
VERSIONS = load('versions.json')
VNOTICES = {v['version']: v for v in load('version-notices.json')['versions']}
BANNERS = load('banners.json')
WEAPONS = load('weapons.json')
ECHOES = load('echoes.json')
ECHO_STATS = load('echo-stats.json')
SONATAS = load('sonatas.json')
ENEMIES = load('enemies.json')
MATERIALS = load('materials.json')
GLOSSARY = {t['id']: t for t in load('glossary.json')}
RES = [json.load(open(p, encoding='utf8')) for p in sorted(glob.glob(os.path.join(ROOT, 'records', 'resonators', '*.json')))]
VBY = {v['version']: v for v in VERSIONS}
GAME = {EN: 'Wuthering Waves', TW: '《鳴潮》', CN: '《鸣潮》', JA: '『鳴潮』', KO: '『명조: 워더링 웨이브』'}


def ui(key, lang):
    return TERMS['ui'][key]['names'][lang]


def vslug(v):
    return v.replace('.', '-')


def vkey(v):
    return [int(x) for x in v.split('.')]


def link(lang, text, page, anchor=''):
    return f"[{text}]({PRE[lang]}/{page}/{'#' + anchor if anchor else ''})"


def sep(lang):
    return ', ' if lang in (EN, KO) else '、'


def norm(s):
    """A name as a key (as pipeline/released.py folds it)."""
    import unicodedata
    s = unicodedata.normalize('NFKC', s or '').lower()
    return re.sub(r"[\s·・•‧:：\-–()（）\[\]「」]", '', s)


# ---------------------------------------------------------------- labels (our words)

L = {
    'basic': {lang: ui('basicInformation', lang) for lang in LANGS},
    'rarity': {lang: ui('rarity', lang) for lang in LANGS},
    'attribute': {lang: ui('attribute', lang) for lang in LANGS},
    'weapon': {lang: ui('weapon', lang) for lang in LANGS},
    'roles': {EN: 'Combat roles', TW: '戰鬥定位', CN: '战斗定位', JA: '戦闘での役割', KO: '전투 역할'},
    'version': {EN: 'Version added', TW: '加入版本', CN: '加入版本', JA: '追加バージョン', KO: '추가 버전'},
    'obtain': {EN: 'How obtained', TW: '取得方式', CN: '获取方式', JA: '入手方法', KO: '획득 방법'},
    'birthday': {lang: ui('birthday', lang) for lang in LANGS},
    'birthplace': {lang: ui('birthplace', lang) for lang in LANGS},
    'affiliation': {lang: ui('affiliation', lang) for lang in LANGS},
    'gender': {lang: ui('gender', lang) for lang in LANGS},
    'ability': {lang: ui('resonanceAbility', lang) for lang in LANGS},
    'va': {
        'zh': {EN: 'Voice actor (Chinese)', TW: '中文配音', CN: '中文配音', JA: '中国語の声優', KO: '중국어 성우'},
        'ja': {EN: 'Voice actor (Japanese)', TW: '日文配音', CN: '日语配音', JA: '日本語の声優', KO: '일본어 성우'},
        'ko': {EN: 'Voice actor (Korean)', TW: '韓文配音', CN: '韩语配音', JA: '韓国語の声優', KO: '한국어 성우'},
        'en': {EN: 'Voice actor (English)', TW: '英文配音', CN: '英语配音', JA: '英語の声優', KO: '영어 성우'},
    },
    'archives': {lang: ui('archives', lang) for lang in LANGS},
    'item': {EN: 'Item', TW: '項目', CN: '项目', JA: '項目', KO: '항목'},
    'value': {EN: 'Value', TW: '內容', CN: '内容', JA: '内容', KO: '내용'},
    'stats': {EN: 'Base stats', TW: '基礎屬性', CN: '基础属性', JA: '基礎ステータス', KO: '기초 스탯'},
    'level': {lang: ui('level', lang) for lang in LANGS},
    'ascension': {lang: ui('ascension', lang) for lang in LANGS},
    'skills': {EN: 'Skills', TW: '技能', CN: '技能', JA: 'スキル', KO: '스킬'},
    'lv': {EN: 'Lv. {}', TW: '等級 {}', CN: '等级 {}', JA: 'Lv.{}', KO: 'Lv.{}'},
    'coop': {EN: 'In co-op:', TW: '多人連線時：', CN: '联机时：', JA: 'マルチプレイ時：', KO: '멀티플레이 시:'},
    'male': {EN: 'If the Rover is male:', TW: '漂泊者為男性時：', CN: '漂泊者为男性时：', JA: '漂泊者が男性の場合：', KO: '방랑자가 남성일 때:'},
    'chosen': {EN: 'If “{}” was chosen:', TW: '選擇「{}」時：', CN: '选择「{}」时：', JA: '「{}」を選んだ場合：', KO: '「{}」 선택 시:'},
    'female': {EN: 'If the Rover is female:', TW: '漂泊者為女性時：', CN: '漂泊者为女性时：', JA: '漂泊者が女性の場合：', KO: '방랑자가 여성일 때:'},
    'statNodes': {EN: 'Stat bonuses', TW: '屬性加成', CN: '属性加成', JA: 'ステータス強化', KO: '능력치 보너스'},
    'bonus': {EN: 'Bonus', TW: '加成', CN: '加成', JA: '効果', KO: '효과'},
    'name': {EN: 'Name', TW: '名稱', CN: '名称', JA: '名称', KO: '이름'},
    'chain': {lang: ui('resonanceChain', lang) for lang in LANGS},
    'ascMat': {EN: 'Ascension materials', TW: '突破材料', CN: '突破材料', JA: '突破素材', KO: '돌파 재료'},
    'rank': {EN: 'Rank', TW: '階段', CN: '阶段', JA: '段階', KO: '단계'},
    'atLevel': {EN: 'At level', TW: '突破等級', CN: '突破等级', JA: '突破時のレベル', KO: '돌파 레벨'},
    'maxLevel': {EN: 'New level cap', TW: '新等級上限', CN: '新等级上限', JA: '新しいレベル上限', KO: '새 레벨 상한'},
    'materials': {EN: 'Materials', TW: '材料', CN: '材料', JA: '素材', KO: '재료'},
    'material': {EN: 'Material', TW: '材料', CN: '材料', JA: '素材', KO: '재료'},
    'skillMat': {EN: 'Skill upgrade materials, total', TW: '技能升級材料總計', CN: '技能升级材料总计',
                 JA: 'スキルレベルアップ素材の合計', KO: '스킬 레벨 UP 재료 합계'},
    'skillMatCount': {EN: 'Count (skills Lv. 2–10, Inherent Skills, stat bonuses)', TW: '數量（技能 2–10 級、固有技能、屬性加成）',
                      CN: '数量（技能 2–10 级、固有技能、属性加成）', JA: '数（スキルLv.2～10、固有スキル、ステータス強化）',
                      KO: '수량(스킬 Lv.2~10, 고유 스킬, 능력치 보너스)'},
    'intro': {EN: 'Introduction', TW: '簡介', CN: '简介', JA: '紹介', KO: '소개'},
    'profile': {lang: ui('profile', lang) for lang in LANGS},
    'stories': {lang: ui('characterStories', lang) for lang in LANGS},
    'cherished': {lang: ui('cherishedItems', lang) for lang in LANGS},
    'personal': {lang: ui('personalVoicelines', lang) for lang in LANGS},
    'battle': {lang: ui('battleVoicelines', lang) for lang in LANGS},
    'rer': {lang: ui('resonanceEvaluationReport', lang) for lang in LANGS},
    'odr': {lang: ui('overclockDiagnosticReport', lang) for lang in LANGS},
    'resonators': {lang: ui('resonator', lang) for lang in LANGS},
    'mainStory': {EN: 'Main story', TW: '主線劇情', CN: '主线剧情', JA: 'メインストーリー', KO: '메인 스토리'},
    'cooldown': {EN: 'Cooldown', TW: '冷卻', CN: '冷却', JA: 'クールタイム', KO: '쿨타임'},
    'seconds': {EN: '{} s', TW: '{} 秒', CN: '{} 秒', JA: '{}秒', KO: '{}초'},
    'class': {EN: 'Class', TW: '級別', CN: '级别', JA: '級別', KO: '등급'},
    'sonata': {lang: TERMS['ui']['sonata']['names'][lang] for lang in LANGS},
    'echoSkillLv': {EN: 'Echo Skill, level {}:', TW: '聲骸技能 {} 級：', CN: '声骸技能 {} 级：', JA: '音骸スキル レベル{}：', KO: '에코 어빌리티 레벨 {}:'},
    'echoSkill': {EN: 'Echo Skill:', TW: '聲骸技能：', CN: '声骸技能：', JA: '音骸スキル：', KO: '에코 어빌리티:'},
    'terms': {EN: 'Terms', TW: '注釋', CN: '注释', JA: '用語', KO: '해설'},
    'colon': {EN: ': ', TW: '：', CN: '：', JA: '：', KO: ': '},
    'mainQuest': {EN: 'Main Quest', TW: '潮汐任務', CN: '潮汐任务', JA: '潮汐任務', KO: '조수 임무'},
    'chapterName': {EN: 'Chapter', TW: '章節', CN: '章节', JA: '章', KO: '장'},
    'act': {EN: 'Act', TW: '幕', CN: '幕', JA: '幕', KO: '막'},
    'actTitles': {EN: 'Act titles', TW: '各幕名稱', CN: '各幕名称', JA: '各幕のタイトル', KO: '막 제목'},
    'acts': {EN: 'Acts', TW: '幕數', CN: '幕数', JA: '幕数', KO: '막 수'},
    'versionsAdded': {EN: 'Versions', TW: '推出版本', CN: '推出版本', JA: 'バージョン', KO: '버전'},
    'quests': {EN: 'Quests', TW: '任務', CN: '任务', JA: '任務', KO: '임무'},
    'speakers': {EN: 'Speakers', TW: '說話角色', CN: '说话角色', JA: '話者', KO: '화자'},
    'prevAct': {EN: 'Previous act', TW: '上一幕', CN: '上一幕', JA: '前の幕', KO: '이전 막'},
    'nextAct': {EN: 'Next act', TW: '下一幕', CN: '下一幕', JA: '次の幕', KO: '다음 막'},
    'choice': {EN: 'Choice:', TW: '選項：', CN: '选项：', JA: '選択肢：', KO: '선택지:'},
    'cutscene': {EN: 'Cutscene', TW: '過場動畫', CN: '过场动画', JA: 'ムービー', KO: '컷신'},
    'otherDialogue': {EN: 'Other dialogue in this quest', TW: '任務中的其他對話', CN: '任务中的其他对话', JA: 'この任務のその他の会話', KO: '이 임무의 다른 대화'},
    'title': {EN: 'Title', TW: '標題', CN: '标题', JA: 'タイトル', KO: '제목'},
    'pieces': {EN: '{}-piece effect:', TW: '{} 件效果：', CN: '{} 件效果：', JA: '{}セット効果：', KO: '{}세트 효과:'},
    'carriedBy': {EN: 'Echoes that carry it:', TW: '可帶有此合鳴的聲骸：', CN: '可带有此合鸣的声骸：', JA: 'このハーモニーを持つ音骸：', KO: '이 화음을 가진 에코:'},
    'baseAtk': {lang: ui('baseAtk', lang) for lang in LANGS},
    'secondary': {EN: 'Secondary stat', TW: '副屬性', CN: '副属性', JA: 'サブステータス', KO: '부가 스탯'},
    'lv1to90': {EN: 'Lv. 1 → 90', TW: '1 → 90 級', CN: '1 → 90 级', JA: 'Lv.1 → 90', KO: 'Lv.1 → 90'},
    'syntonize': {EN: '{}, Syntonize Rank {}:', TW: '{}，諧振 {} 階：', CN: '{}，谐振 {} 阶：', JA: '{}、調律ランク{}：', KO: '{}, 공진 {}단계:'},
    'syntonizeOnly': {EN: 'Syntonize Rank {}:', TW: '諧振 {} 階：', CN: '谐振 {} 阶：', JA: '調律ランク{}：', KO: '공진 {}단계:'},
    'passiveOnly': {EN: '{}:', TW: '{}：', CN: '{}：', JA: '{}：', KO: '{}:'},
    'type': {EN: 'Type', TW: '類型', CN: '类型', JA: 'タイプ', KO: '유형'},
    'count': {EN: 'Count', TW: '數量', CN: '数量', JA: '数', KO: '수'},
    'cost': {EN: 'COST', TW: 'COST', CN: 'COST', JA: 'COST', KO: 'COST'},
    'page': {EN: 'Page', TW: '頁面', CN: '页面', JA: 'ページ', KO: '페이지'},
    'dates': {EN: 'Dates', TW: '日期', CN: '日期', JA: '日程', KO: '일정'},
    'start': {EN: 'Start', TW: '開始', CN: '开始', JA: '開始', KO: '시작'},
    'maint': {EN: 'Update maintenance', TW: '更新維護', CN: '更新维护', JA: 'アップデートメンテナンス', KO: '업데이트 점검'},
    'release': {EN: 'Release', TW: '正式上線', CN: '正式上线', JA: '正式リリース', KO: '정식 출시'},
    'newRes': {EN: 'New Resonators', TW: '新共鳴者', CN: '新共鸣者', JA: '新しい共鳴者', KO: '신규 공명자'},
    'newWeapons': {EN: 'New weapons', TW: '新武器', CN: '新武器', JA: '新しい武器', KO: '신규 무기'},
    'newEchoes': {EN: 'New Echoes', TW: '新聲骸', CN: '新声骸', JA: '新しい音骸', KO: '신규 에코'},
    'newSonatas': {EN: 'New Sonata sets', TW: '新合鳴', CN: '新合鸣', JA: '新しいハーモニー', KO: '신규 화음'},
    'newStories': {EN: 'New story quests', TW: '新劇情任務', CN: '新剧情任务', JA: '新しいストーリー任務', KO: '신규 스토리 임무'},
    'newAreas': {EN: 'New areas', TW: '新區域', CN: '新区域', JA: '新しいエリア', KO: '신규 지역'},
    'banners': {EN: 'Featured Convene banners', TW: '活動喚取', CN: '活动唤取', JA: 'ピックアップ集音', KO: '픽업 튜닝'},
    'resBanners': {EN: 'Resonator banners', TW: '共鳴者喚取', CN: '共鸣者唤取', JA: '共鳴者の集音', KO: '공명자 튜닝'},
    'weaponBanners': {EN: 'Weapon banners', TW: '武器喚取', CN: '武器唤取', JA: '武器の集音', KO: '무기 튜닝'},
    'phase': {EN: 'Phase', TW: '期', CN: '期', JA: 'フェーズ', KO: '페이즈'},
    'banner': {EN: 'Banner', TW: '喚取', CN: '唤取', JA: '集音', KO: '튜닝'},
    'five': {EN: '5★', TW: '5★', CN: '5★', JA: '★5', KO: '5★'},
    'four': {EN: '4★', TW: '4★', CN: '4★', JA: '★4', KO: '4★'},
    'period': {EN: 'Period', TW: '期間', CN: '期间', JA: '期間', KO: '기간'},
    'title': {EN: 'Title', TW: '標題', CN: '标题', JA: 'タイトル', KO: '제목'},
    'serverTime': {EN: 'server time', TW: '伺服器時間', CN: '服务器时间', JA: 'サーバー時間', KO: '서버 시간'},
    'afterUpdate': {EN: 'Version {} update', TW: '{} 版更新後', CN: '{} 版本更新后', JA: 'バージョン{}アップデート後', KO: '{} 버전 업데이트 이후'},
    'versionCell': {EN: 'Version {}', TW: '{} 版', CN: '{} 版本', JA: 'バージョン{}', KO: '{} 버전'},
    'droppedBy': {EN: 'Dropped by', TW: '掉落自', CN: '掉落自', JA: 'ドロップする敵', KO: '드롭하는 적'},
    'echoDropped': {EN: 'Echo dropped', TW: '掉落聲骸', CN: '掉落声骸', JA: 'ドロップする音骸', KO: '드롭 에코'},
    'raisedRes': {EN: 'Raised resistance (enemy notice)', TW: '抗性提高（敵人公告）', CN: '抗性提高（敌人公告）', JA: '耐性上昇（敵の告知）', KO: '저항 증가(적 공지)'},
    'bossMats': {EN: 'Challenge materials', TW: '挑戰獲得材料', CN: '挑战获得材料', JA: '挑戦で得られる素材', KO: '도전 획득 재료'},
    'enemies': {EN: 'Enemies', TW: '敵人', CN: '敌人', JA: '敵', KO: '적'},
    'usedBy': {EN: 'Used by', TW: '使用者', CN: '使用者', JA: '使用する共鳴者・武器', KO: '사용처'},
    'howObtained': {EN: 'Ways to obtain', TW: '取得途徑', CN: '获取途径', JA: '入手経路', KO: '획득 경로'},
    'group': {EN: 'Group', TW: '分類', CN: '分类', JA: '分類', KO: '분류'},
    'enemyDrop': {EN: 'Dropped by enemies', TW: '敵人掉落', CN: '敌人掉落', JA: '敵がドロップする素材', KO: '적이 드롭하는 재료'},
    'notEnemyDrop': {EN: 'Not dropped by enemies', TW: '非敵人掉落', CN: '非敌人掉落', JA: '敵がドロップしない素材', KO: '적이 드롭하지 않는 재료'},
}
PHASE = {EN: 'Phase {}', TW: '第 {} 期', CN: '第 {} 期', JA: 'フェーズ{}', KO: '{}페이즈'}
WEAPON_EN = {1: 'a Broadblade', 2: 'a Sword', 3: 'Pistols', 4: 'Gauntlets', 5: 'a Rectifier'}
WEAPON_SLUG = {1: 'broadblades', 2: 'swords', 3: 'pistols', 4: 'gauntlets', 5: 'rectifiers'}
CLOCK = {'server time': 'server', '伺服器時間': 'server', '서버 시간': 'server'}
VNAME = {EN: 'Version {}', TW: '{} 版', CN: '{} 版本', JA: 'バージョン{}', KO: '{} 버전'}


def fallback(names, lang):
    """A name in the page's language, else in the first edition that has it."""
    for k in (lang, EN, TW, JA, KO, CN):
        if names.get(k):
            return names[k]
    return None


# ---------------------------------------------------------------- records joined

def release_of(ids, kind):
    entries = [RELEASED[kind][str(i)] for i in ids if str(i) in RELEASED[kind]]
    if not entries:
        raise SystemExit(f'not in released.json: {kind} {ids}')
    return min(entries, key=lambda e: (e['date'], vkey(e['version'])))


for r in RES:
    r['release'] = release_of(r['ids'], 'resonators')
    r['order'] = (r['release']['date'], min(r['ids']))
RES.sort(key=lambda r: r['order'])
RES_BY = {r['slug']: r for r in RES}
for w in WEAPONS:
    w['release'] = release_of([w['id']], 'weapons')
for e in ECHOES:
    e['release'] = release_of([e['id']], 'echoes')
for s in SONATAS:
    s['release'] = release_of([s['id']], 'sonatas')
WEAPONS.sort(key=lambda w: (w['release']['date'], w['id']))
ECHOES.sort(key=lambda e: (e['release']['date'], e['id']))
SONATAS.sort(key=lambda s: s['id'])


def name_index(records, extra=lambda r: []):
    idx = {}
    for r in records:
        for names in [r['names']] + extra(r):
            for lang in LANGS:
                if names.get(lang):
                    idx.setdefault((lang, norm(names[lang])), r)
    return idx


IDX = {
    'resonator': name_index(RES, lambda r: [f['names'] for f in r.get('forms', [])]),
    'weapon': name_index(WEAPONS),
    'echo': name_index(ECHOES),
    'sonata': name_index(SONATAS),
}


def match(kind, names):
    for lang in LANGS:
        if names and names.get(lang):
            hit = IDX[kind].get((lang, norm(names[lang])))
            if hit:
                return hit
    return None


def vstart(v):
    return VBY[v]['start']


def banner_start_date(b):
    s = b.get('start')
    if not s:
        return vstart(b['version'])[:10]
    if 'after_update' in s:
        return vstart(s['after_update'])[:10]
    return s['at'][:10]


FEATURED = sorted(BANNERS['featured'], key=lambda b: (banner_start_date(b), vkey(b['version']), b['phase'] or 0))
for b in FEATURED:
    kind = 'resonator' if b['kind'] == 'resonator' else 'weapon'
    b['five'] = [match(kind, x) for x in b['five_star']]
    b['four'] = [match(kind, x) for x in b['four_star']]
BEGINNER = next(s for s in BANNERS['standard'] if s['role'] == "beginner's choice")
BEGINNER_FIVE = {id(match('resonator', x)) for x in BEGINNER['selectable_five_star']}


def obtain(r):
    """How the resonator is obtained, from the banner records; None where they hold nothing."""
    if r['slug'] == 'rover-spectro':
        return {'kind': 'main'}
    if r['slug'].startswith('rover-'):
        return None
    if r['rarity'] == 5:
        own = [b for b in FEATURED if b['kind'] == 'resonator' and any(x is r for x in b['five'])]
        if own:
            return {'kind': 'featured5', 'banner': own[0]}
        if id(r) in BEGINNER_FIVE:
            return {'kind': 'beginner'}
        # no Convene notice yet: the patch notes name the Convene and the update content notice dates it;
        # a Resonator dated only by its version has no known start, so the row is left out
        dated = r['release']['notice'] == UPDATE_CONTENT.get(r['release']['version'])
        for x in VBY[r['release']['version']]['new']['resonators'] if dated else []:
            if match('resonator', x['names']) is r and all(x.get('convene', {}).get(k) for k in LANGS):
                return {'kind': 'featured5', 'banner': {'version': r['release']['version'], 'name': x['convene'], 'start': {'at': r['release']['date']}}}
        return None
    four = [b for b in FEATURED if b['kind'] == 'resonator' and any(x is r for x in b['four'])]
    if four:
        return {'kind': 'featured4', 'banner': four[0]}
    return None


# ---------------------------------------------------------------- sources

def notice_url(lang, ids_by_lang):
    """The notice in the page language's edition, else the English one."""
    for k in (lang, EN):
        v = ids_by_lang.get(k)
        if isinstance(v, list):
            v = v[0] if v else None
        if v:
            return NOTICE[k].format(v)
    for k in (TW, JA, KO, CN):
        v = ids_by_lang.get(k)
        if isinstance(v, list):
            v = v[0] if v else None
        if v:
            return NOTICE[k].format(v)
    return None


# A version's update content notice (pictures), where records/released-extra.json dates a Resonator by it.
UPDATE_CONTENT = {'4.0': NOTICE[EN].format(6015)}
SRC_T = {
    'notes': {EN: 'Version {} patch notes', TW: '{} 版本更新說明', CN: '{} 版本更新说明', JA: 'バージョン{}アップデート内容', KO: '{} 버전 업데이트 내용'},
    'launch': {EN: 'Pre-download notice with the release time (Version 1.0)', TW: '預先下載與公測時間公告（1.0 版）', CN: '预下载与公测时间公告（1.0 版本）',
               JA: '事前ダウンロードと正式リリース日時のお知らせ（バージョン1.0）', KO: '사전 다운로드 및 정식 런칭 일시 공지(1.0 버전)'},
    'maint': {EN: 'Version {} update maintenance notice', TW: '{} 版本更新維護公告', CN: '{} 版本更新维护公告', JA: 'バージョン{}アップデートメンテナンスのお知らせ', KO: '{} 버전 업데이트 점검 공지'},
    'standard': {EN: 'Convene Details (standard and Beginner\'s Choice Convene)', TW: '喚取說明（常駐與新手自選喚取）', CN: '唤取说明（常驻与新手自选唤取）',
                 JA: '集音詳細（恒常・初心者応援セレクト集音）', KO: '튜닝 상세 정보(레귤러, 초보자 자유 선택 튜닝)'},
    'content': {EN: 'Version {} update content notice', TW: '{} 版本資訊公告', CN: '{} 版本资讯公告', JA: 'バージョン{}アップデート情報', KO: '{} 버전 업데이트 정보 공지'},
    'banner': {EN: 'Convene notice: {}', TW: '喚取公告：{}', CN: '唤取公告：{}', JA: '集音のお知らせ：{}', KO: '튜닝 공지: {}'},
    'bindata': {EN: 'Arikatsu/WutheringWaves_Data, game tables (BinData), client {}', TW: 'Arikatsu/WutheringWaves_Data 遊戲資料表（BinData），客戶端 {}',
                CN: 'Arikatsu/WutheringWaves_Data 游戏数据表（BinData），客户端 {}', JA: 'Arikatsu/WutheringWaves_Data ゲームデータテーブル（BinData）、クライアント{}',
                KO: 'Arikatsu/WutheringWaves_Data 게임 데이터 테이블(BinData), 클라이언트 {}'},
    'textmaps': {EN: 'Arikatsu/WutheringWaves_Data, game text (Textmaps), client {}', TW: 'Arikatsu/WutheringWaves_Data 遊戲文字（Textmaps），客戶端 {}',
                 CN: 'Arikatsu/WutheringWaves_Data 游戏文本（Textmaps），客户端 {}', JA: 'Arikatsu/WutheringWaves_Data ゲームテキスト（Textmaps）、クライアント{}',
                 KO: 'Arikatsu/WutheringWaves_Data 게임 텍스트(Textmaps), 클라이언트 {}'},
}


def client_sources(lang):
    base = f"https://github.com/Arikatsu/WutheringWaves_Data/tree/{PIN['commit']}"
    gv = f"{PIN['game_version']} ({PIN['res_version']})" if lang in (EN, KO) else f"{PIN['game_version']}（{PIN['res_version']}）"
    return [{'title': SRC_T['bindata'][lang].format(gv), 'url': f'{base}/BinData'},
            {'title': SRC_T['textmaps'][lang].format(gv), 'url': f'{base}/Textmaps'}]


def version_source(v, lang):
    """The notice that dates what a version added: its patch notes, or for 1.0 the release notice."""
    vn = VNOTICES[v]
    if v == '1.0':
        return {'title': SRC_T['launch'][lang], 'url': notice_url(lang, vn['launch'])}
    return {'title': SRC_T['notes'][lang].format(v), 'url': notice_url(lang, vn['notes'])}


def banner_source(b, lang):
    url = notice_url(lang, b.get('notices') or {})
    if not url:
        return None
    return {'title': SRC_T['banner'][lang].format(bname(b, lang)), 'url': url}


def dedupe(sources):
    seen, out = set(), []
    for s in sources:
        if s and s['url'] not in seen:
            seen.add(s['url'])
            out.append(s)
    return out


def applies(lang, what):
    gv, rv, v = PIN['game_version'], PIN['res_version'], max((x['version'] for x in VERSIONS), key=vkey)
    text = {
        'skills': {EN: f'Wuthering Waves global service, version {v}; skill text and values from the game client {gv} (resources {rv})',
                   TW: f'《鳴潮》國際服，{v} 版；技能文字與數值出自遊戲客戶端 {gv}（資源 {rv}）',
                   CN: f'《鸣潮》国际服，{v} 版本；技能文本与数值来自游戏客户端 {gv}（资源 {rv}）',
                   JA: f'『鳴潮』グローバル版、バージョン{v}。スキルのテキストと数値はゲームクライアント{gv}（リソース{rv}）のものである',
                   KO: f'명조: 워더링 웨이브 글로벌 서비스 {v} 버전. 스킬 텍스트와 수치는 게임 클라이언트 {gv}(리소스 {rv}) 기준이다'},
        'profile': {EN: f'Wuthering Waves global service, version {v}; archive text from the game client {gv} (resources {rv})',
                    TW: f'《鳴潮》國際服，{v} 版；檔案文字出自遊戲客戶端 {gv}（資源 {rv}）',
                    CN: f'《鸣潮》国际服，{v} 版本；档案文本来自游戏客户端 {gv}（资源 {rv}）',
                    JA: f'『鳴潮』グローバル版、バージョン{v}。プロフィールのテキストはゲームクライアント{gv}（リソース{rv}）のものである',
                    KO: f'명조: 워더링 웨이브 글로벌 서비스 {v} 버전. 프로필 텍스트는 게임 클라이언트 {gv}(리소스 {rv}) 기준이다'},
        'gear': {EN: f'Wuthering Waves global service, version {v}; stats and effect text from the game client {gv} (resources {rv})',
                 TW: f'《鳴潮》國際服，{v} 版；數值與效果文字出自遊戲客戶端 {gv}（資源 {rv}）',
                 CN: f'《鸣潮》国际服，{v} 版本；数值与效果文本来自游戏客户端 {gv}（资源 {rv}）',
                 JA: f'『鳴潮』グローバル版、バージョン{v}。数値と効果のテキストはゲームクライアント{gv}（リソース{rv}）のものである',
                 KO: f'명조: 워더링 웨이브 글로벌 서비스 {v} 버전. 수치와 효과 텍스트는 게임 클라이언트 {gv}(리소스 {rv}) 기준이다'},
        'terms': {EN: f'Wuthering Waves global service, version {v}; term explanations and combat roles from the game client {gv} (resources {rv})',
                  TW: f'《鳴潮》國際服，{v} 版；名詞說明與戰鬥定位出自遊戲客戶端 {gv}（資源 {rv}）',
                  CN: f'《鸣潮》国际服，{v} 版本；名词说明与战斗定位来自游戏客户端 {gv}（资源 {rv}）',
                  JA: f'『鳴潮』グローバル版、バージョン{v}。用語の説明と戦闘での役割はゲームクライアント{gv}（リソース{rv}）のものである',
                  KO: f'명조: 워더링 웨이브 글로벌 서비스 {v} 버전. 용어 설명과 전투 역할은 게임 클라이언트 {gv}(리소스 {rv}) 기준이다'},
        'story': {EN: f'Wuthering Waves global service, version {v}; story text from the game client {gv} (resources {rv}), in the order of the in-game story review',
                  TW: f'《鳴潮》國際服，{v} 版；劇情文字出自遊戲客戶端 {gv}（資源 {rv}），依遊戲內劇情回顧的順序',
                  CN: f'《鸣潮》国际服，{v} 版本；剧情文本来自游戏客户端 {gv}（资源 {rv}），按游戏内剧情回顾的顺序',
                  JA: f'『鳴潮』グローバル版、バージョン{v}。ストーリーのテキストはゲームクライアント{gv}（リソース{rv}）のもので、ゲーム内のストーリー回想の順に並ぶ',
                  KO: f'명조: 워더링 웨이브 글로벌 서비스 {v} 버전. 스토리 텍스트는 게임 클라이언트 {gv}(리소스 {rv}) 기준이며 게임 내 스토리 회상 순서를 따른다'},
        'enemies': {EN: f'Wuthering Waves global service, version {v}; enemies, their attributes and drops from the game client {gv} (resources {rv})',
                    TW: f'《鳴潮》國際服，{v} 版；敵人、屬性與掉落出自遊戲客戶端 {gv}（資源 {rv}）',
                    CN: f'《鸣潮》国际服，{v} 版本；敌人、属性与掉落来自游戏客户端 {gv}（资源 {rv}）',
                    JA: f'『鳴潮』グローバル版、バージョン{v}。敵とその属性、ドロップはゲームクライアント{gv}（リソース{rv}）のものである',
                    KO: f'명조: 워더링 웨이브 글로벌 서비스 {v} 버전. 적과 그 속성, 드롭은 게임 클라이언트 {gv}(리소스 {rv}) 기준이다'},
        'materials': {EN: f'Wuthering Waves global service, version {v}; materials, their users and ways to obtain them from the game client {gv} (resources {rv})',
                      TW: f'《鳴潮》國際服，{v} 版；材料、使用者與取得途徑出自遊戲客戶端 {gv}（資源 {rv}）',
                      CN: f'《鸣潮》国际服，{v} 版本；材料、使用者与获取途径来自游戏客户端 {gv}（资源 {rv}）',
                      JA: f'『鳴潮』グローバル版、バージョン{v}。素材とその使い道、入手経路はゲームクライアント{gv}（リソース{rv}）のものである',
                      KO: f'명조: 워더링 웨이브 글로벌 서비스 {v} 버전. 재료와 사용처, 획득 경로는 게임 클라이언트 {gv}(리소스 {rv}) 기준이다'},
        'versions': {EN: f'Wuthering Waves global service, Versions 1.0 to {v}; dates and new content from the official notices',
                     TW: f'《鳴潮》國際服，1.0 至 {v} 版；日期與新內容出自官方公告',
                     CN: f'《鸣潮》国际服，1.0 至 {v} 版本；日期与新内容来自官方公告',
                     JA: f'『鳴潮』グローバル版、バージョン1.0～{v}。日程と新コンテンツは公式のお知らせによる',
                     KO: f'명조: 워더링 웨이브 글로벌 서비스 1.0~{v} 버전. 일정과 신규 콘텐츠는 공식 공지 기준이다'},
    }
    return text[what][lang]


# ---------------------------------------------------------------- shared bits

def bname(b, lang):
    """A banner's name in the page's language. A weapon banner that the record names only in
    another edition carries its five-star weapon's name there; it then takes that weapon's name."""
    if b['name'].get(lang):
        return b['name'][lang]
    if b.get('kind') == 'weapon' and len(b.get('five') or []) == 1 and b['five'][0] is not None:
        other = next(k for k in LANGS if b['name'].get(k))
        if b['name'][other] == b['five_star'][0].get(other):
            return b['five'][0]['names'][lang]
    return fallback(b['name'], lang) or '—'


def rname(r, lang):
    return r['names'][lang]


def table(header, rows):
    out = ['| ' + ' | '.join(header) + ' |', '|' + ' --- |' * len(header)]
    out += ['| ' + ' | '.join(row) + ' |' for row in rows]
    return '\n'.join(out)


def mats(materials, lang):
    return sep(lang).join(f"{material_cell(m, lang)} ×{m['count']:,}" for m in materials)


def text_of(t, lang):
    """A game text in one language: (label or None, text) pairs, both genders where they differ,
    each value the player set (a team name picked from a choice) after the choice it comes from."""
    if 'male' in t and 'female' in t:
        m, f = t['male'][lang], t['female'][lang]
        if m == f:
            return [(None, m)]
        return [(L['male'][lang], m), (L['female'][lang], f)]
    if 'forms' in t:
        return [(L['chosen'][lang].format(f['when'][lang]), f['text'][lang]) for f in t['forms']]
    return [(None, t[lang])]


def quote_block(t, lang):
    parts = []
    for label, text in text_of(t, lang):
        if label:
            parts.append(label + '\n\n' + quoted(text))
        else:
            parts.append(quoted(text))
    return '\n\n'.join(parts)


def aliases_of(all_titles, own):
    out = []
    for a in all_titles:
        if a and a != own and a not in out:
            out.append(a)
    return out


def point(p, lang):
    """One end of a banner in our words: a version update, or a time with its clock."""
    if 'after_update' in p:
        return L['afterUpdate'][lang].format(p['after_update']), None
    clock = L['serverTime'][lang] if CLOCK.get(p['clock']) == 'server' else p['clock']
    return p['at'], clock


def paren(text, lang):
    return f' ({text})' if lang in (EN, KO) else f'（{text}）'


_CLOCK_LABEL = re.compile(r'[（(](server time|伺服器時間|服务器时间|サーバー時間|日本標準時|서버 시간|한국 시간)[）)]\s*$')


def agrees(text, b):
    """Whether a schedule text gives the same days and times as the banner's start and end."""
    found = ['{}-{:02d}-{:02d} {}'.format(y, int(mo), int(d), t) for y, mo, d, t in
             re.findall(r'(20\d\d)[/年-](\d{1,2})[/月-](\d{1,2})日?(?:（.）)?\s*(\d\d:\d\d)', text)]
    want = [p['at'] for p in (b.get('start'), b.get('end')) if p and 'at' in p]
    return found == want


def schedule(b, lang):
    """The banner's period: the record's text in the page's language where it names its clock (and,
    for the Simplified Chinese edition, of the mainland service, where it gives the global days);
    else built from start and end."""
    s = (b.get('schedule') or {}).get(lang)
    if s and _CLOCK_LABEL.search(s) and (lang != CN or agrees(s, b)):
        return cell(s)
    start, end = b.get('start'), b.get('end')
    if not start:
        first = L['versionCell'][lang].format(b['version']) + paren(vstart(b['version'])[:10], lang)
        return cell({EN: f'From {first}', TW: f'{first}起', CN: f'{first}起', JA: f'{first}から', KO: f'{first}부터'}[lang])
    (a, ca), (z, cz) = point(start, lang), point(end, lang)
    if ca and ca == cz:
        return cell(f'{a} – {z}{paren(cz, lang)}')
    return cell(f"{a}{paren(ca, lang) if ca else ''} – {z}{paren(cz, lang) if cz else ''}")


# ---------------------------------------------------------------- anchors on the list pages

ANCHOR = {}  # (kind, id, lang) -> (page, anchor)


# ---------------------------------------------------------------- writing

WRITTEN = set()


PENDING = {}


def write(lang, rel, fm, body):
    """Hold a page until every language has it: flush() gives each the same sources."""
    PENDING.setdefault(rel, {})[lang] = (fm, body)


def flush():
    """Write the held pages. A page lists the same sources in every language (the root AGENTS.md,
    Languages): the sources of all its languages, in the order of LANGS, without repeats."""
    for rel, by in PENDING.items():
        merged = dedupe([x for lang in LANGS if lang in by for x in by[lang][0]['sources']])
        for lang, (fm, body) in by.items():
            _write(lang, rel, dict(fm, sources=merged), body)
    PENDING.clear()


def _write(lang, rel, fm, body):
    path = os.path.join(DOCS, FOLDER[lang], rel) if FOLDER[lang] else os.path.join(DOCS, rel)
    desc = fm['description']
    if len(desc) > MAX_DESC[lang]:
        raise SystemExit(f'description too long ({len(desc)} > {MAX_DESC[lang]}) in {lang}/{rel}: {desc}')
    old = open(path, encoding='utf8').read() if os.path.exists(path) else None
    previous = re.search(r'^lastVerified: (\d{4}-\d{2}-\d{2})$', old or '', re.M)
    fm['lastVerified'] = VERIFIED_ON or (previous[1] if previous else date.today().isoformat())
    text = frontmatter(fm) + '\n' + body.strip('\n') + '\n'
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if old != text:
        with open(path, 'w', encoding='utf8') as f:
            f.write(text)
    WRITTEN.add(os.path.abspath(path))


def remove_stale():
    for lang in LANGS:
        base = os.path.join(DOCS, FOLDER[lang]) if FOLDER[lang] else DOCS
        for g in GENERATED:
            p = os.path.join(base, g)
            files = [p] if p.endswith('.md') else glob.glob(os.path.join(p, '**', '*.md'), recursive=True)
            for f in files:
                if os.path.exists(f) and os.path.abspath(f) not in WRITTEN:
                    os.remove(f)
                    print('removed', os.path.relpath(f, ROOT))


def write_json(rel, data):
    path = os.path.join(ROOT, 'records', rel)
    text = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
    old = open(path, encoding='utf8').read() if os.path.exists(path) else None
    if old != text:
        with open(path, 'w', encoding='utf8') as f:
            f.write(text)


# ---------------------------------------------------------------- weapons

STAT_CAVEAT = {
    EN: 'Stats are shown as the game displays them: flat values rounded down, percentages cut to one decimal.',
    TW: '數值依遊戲的顯示方式：固定值無條件捨去，百分比只取到小數點後一位。',
    CN: '数值按游戏的显示方式：固定值向下取整，百分比只取到小数点后一位。',
    JA: '数値はゲームの表示どおりで、固定値は切り捨て、百分率は小数第1位までで切り捨てである。',
    KO: '수치는 게임 표시 방식을 따른다. 고정값은 내림이고, 백분율은 소수점 첫째 자리까지만 남긴다.',
}


def weapon_type_name(t, lang):
    return TERMS['weaponTypes'][str(t)]['names'][lang]


def rarity_name(r, lang):
    return TERMS['rarity'][str(r)]['names'][lang]


def version_sources(versions, lang):
    return [version_source(v, lang) for v in sorted(set(versions), key=vkey)]


def weapon_page(t, lang):
    ws = [w for w in WEAPONS if w['type']['id'] == t]
    name = weapon_type_name(t, lang)
    n, n5 = len(ws), sum(1 for w in ws if w['rarity'] == 5)
    desc = {EN: f'The {name} weapon type has {n} weapons, {n5} of them five-star.',
            TW: f'{name}類武器共有 {n} 把，其中五星 {n5} 把。', CN: f'{name}类武器共有 {n} 把，其中五星 {n5} 把。',
            JA: f'{name}の武器は{n}種で、そのうち星5は{n5}種である。', KO: f'{name} 무기는 {n}종이며, 그중 5성은 {n5}종이다.'}[lang]
    parts, order = [], []
    for rar in sorted({w['rarity'] for w in ws}, reverse=True):
        group = [w for w in ws if w['rarity'] == rar]
        parts.append(f'## {rarity_name(rar, lang)}')
        rows = []
        for w in group:
            ms, ss = w['mainStat']['levels'], w['secondaryStat']['levels']
            assert ms[0]['level'] == 1 and ms[-1]['level'] == 90 and ss[-1]['level'] == 90, w['id']
            rows.append([cell(w['names'][lang]), f"{ms[0]['shown']} → {ms[-1]['shown']}", cell(w['secondaryStat']['names'][lang]),
                         f"{ss[0]['shown']} → {ss[-1]['shown']}", w['release']['version']])
        parts.append(table([L['name'][lang], f"{L['baseAtk'][lang]} ({L['lv1to90'][lang]})" if lang in (EN, KO) else f"{L['baseAtk'][lang]}（{L['lv1to90'][lang]}）",
                            L['secondary'][lang], L['lv1to90'][lang], L['version'][lang]], rows))
        for w in group:
            order.append(w)
            parts.append(f"### {cell(w['names'][lang])}")
            p = w['passive']
            ranks = p['ranks']
            pname = cell(p['name'][lang])
            first, last = ranks[0], ranks[-1]
            if len(ranks) == 1 or first['text'][lang] == last['text'][lang]:
                parts.append(L['passiveOnly'][lang].format(pname) + '\n\n' + quoted(first['text'][lang]))
            else:
                parts.append(L['syntonize'][lang].format(pname, first['rank']) + '\n\n' + quoted(first['text'][lang]))
                parts.append(L['syntonizeOnly'][lang].format(last['rank']) + '\n\n' + quoted(last['text'][lang]))
    body = '\n\n'.join(parts)
    h3 = [h for h in headings(body) if h[0] == 3]
    for w, h in zip(order, h3):
        ANCHOR[('weapon', w['id'], lang)] = (f'weapons/{WEAPON_SLUG[t]}', h[2])
    fm = {'title': name, 'description': desc, 'appliesTo': applies(lang, 'gear'), 'caveat': STAT_CAVEAT[lang],
          'aliases': aliases_of([weapon_type_name(t, x) for x in LANGS], name),
          'sources': dedupe(version_sources([w['release']['version'] for w in ws], lang) + client_sources(lang))}
    write(lang, f'weapons/{WEAPON_SLUG[t]}.md', fm, body)


WEAPONS_TITLE = {EN: 'Weapons', TW: '武器', CN: '武器', JA: '武器', KO: '무기'}


def weapons_index(lang):
    types = sorted({w['type']['id'] for w in WEAPONS})
    n = len(WEAPONS)
    names = [weapon_type_name(t, lang) for t in types]
    listed = {EN: ', '.join(names[:-1]) + ' and ' + names[-1], TW: '、'.join(names), CN: '、'.join(names),
              JA: '・'.join(names), KO: ', '.join(names)}[lang]
    desc = {EN: f'Wuthering Waves has {n} weapons in five types: {listed}.',
            TW: f'{GAME[TW]}共有 {n} 把武器，分為{listed}五類。', CN: f'{GAME[CN]}共有 {n} 把武器，分为{listed}五类。',
            JA: f'{GAME[JA]}の武器は{n}種で、{listed}の5タイプに分かれる。', KO: f'{GAME[KO]}의 무기는 {n}종이며, {listed} 5가지 유형으로 나뉜다.'}[lang]
    rars = sorted({w['rarity'] for w in WEAPONS}, reverse=True)
    rows = []
    for t in types:
        ws = [w for w in WEAPONS if w['type']['id'] == t]
        rows.append([link(lang, cell(weapon_type_name(t, lang)), f'weapons/{WEAPON_SLUG[t]}'), str(len(ws))] +
                    [str(sum(1 for w in ws if w['rarity'] == r)) for r in rars])
    body = table([L['type'][lang], L['count'][lang]] + [rarity_name(r, lang) for r in rars], rows)
    fm = {'title': WEAPONS_TITLE[lang], 'description': desc, 'appliesTo': applies(lang, 'gear'), 'caveat': STAT_CAVEAT[lang],
          'aliases': aliases_of([WEAPONS_TITLE[x] for x in LANGS] + ['Weapon list'], WEAPONS_TITLE[lang]),
          'sources': client_sources(lang)}
    write(lang, 'weapons/index.md', fm, body)


# ---------------------------------------------------------------- echoes and Sonata sets

COSTS = {4: (2, 3), 3: (1,), 1: (0,)}
ECHO_CAVEAT = {
    EN: 'An Echo Skill has five levels, whose texts differ only in their numbers.',
    TW: '聲骸技能有五個等級，各等級的文字只有數值不同。',
    CN: '声骸技能有五个等级，各等级的文本只有数值不同。',
    JA: '音骸スキルにはレベルが5つあり、テキストは数値だけが異なる。',
    KO: '에코 어빌리티에는 레벨이 5개 있으며, 레벨마다 텍스트는 수치만 다르다.',
}


def class_name(c, lang):
    return TERMS['echoClasses'][str(c)]['names'][lang]


def echo_title(c, lang):
    return {EN: f'COST {c} Echoes', TW: f'COST {c} 聲骸', CN: f'COST {c} 声骸', JA: f'COST{c}の音骸', KO: f'COST {c} 에코'}[lang]


def echo_page(c, lang):
    classes = COSTS[c]
    es = [e for cl in classes for e in ECHOES if e['cost'] == c and e['class']['id'] == cl]
    assert len(es) == sum(1 for e in ECHOES if e['cost'] == c), c
    n = len(es)
    cls = [class_name(cl, lang) for cl in classes]
    joined = {EN: ' and '.join(cls), TW: '與'.join(cls), CN: '与'.join(cls), JA: 'と'.join(cls), KO: ', '.join(cls)}[lang]
    desc = {EN: f'COST {c} Echoes are the {n} Echoes of the {joined}.',
            TW: f'COST {c} 聲骸共 {n} 種，屬於{joined}。', CN: f'COST {c} 声骸共 {n} 种，属于{joined}。',
            JA: f'COST{c}の音骸は{joined}の{n}種である。', KO: f'COST {c} 에코는 {joined}의 {n}종이다.'}[lang]
    rows = [[cell(e['names'][lang]), cell(e['class']['names'][lang]), sep(lang).join(cell(s['names'][lang]) for s in e['sonatas']),
             L['seconds'][lang].format(f"{e['skill']['cooldown']:g}"),
             sep(lang).join(enemy_link(en, lang) for en in ENEMIES if e['id'] in en['echoes'])] for e in es]
    parts = [table([L['name'][lang], L['class'][lang], L['sonata'][lang], L['cooldown'][lang], L['droppedBy'][lang]], rows)]
    for cl in classes:
        parts.append(f'## {class_name(cl, lang)}')
        for e in es:
            if e['class']['id'] != cl:
                continue
            parts.append(f"### {cell(e['names'][lang])}")
            lv = e['skill']['levels']
            first, last = lv[0], lv[-1]
            if first['text'][lang] == last['text'][lang]:
                parts.append(L['echoSkill'][lang] + '\n\n' + quoted(first['text'][lang]))
            else:
                parts.append(L['echoSkillLv'][lang].format(first['level']) + '\n\n' + quoted(first['text'][lang]))
                parts.append(L['echoSkillLv'][lang].format(last['level']) + '\n\n' + quoted(last['text'][lang]))
    body = '\n\n'.join(parts)
    h3 = [h for h in headings(body) if h[0] == 3]
    for e, h in zip(es, h3):
        ANCHOR[('echo', e['id'], lang)] = (f'echoes/cost-{c}', h[2])
    fm = {'title': echo_title(c, lang), 'description': desc, 'appliesTo': applies(lang, 'gear'), 'caveat': ECHO_CAVEAT[lang],
          'aliases': aliases_of([echo_title(c, x) for x in LANGS], echo_title(c, lang)), 'sources': client_sources(lang)}
    write(lang, f'echoes/cost-{c}.md', fm, body)


ECHOES_TITLE = {lang: ui('echo', lang) for lang in LANGS}
ECHOES_TITLE[EN] = 'Echoes'


def echoes_index(lang):
    counts = {c: sum(1 for e in ECHOES if e['cost'] == c) for c in COSTS}
    n = len(ECHOES)
    desc = {EN: f'Wuthering Waves has {n} Echoes: {counts[4]} at COST 4, {counts[3]} at COST 3 and {counts[1]} at COST 1.',
            TW: f'{GAME[TW]}共有 {n} 種聲骸：COST 4 有 {counts[4]} 種，COST 3 有 {counts[3]} 種，COST 1 有 {counts[1]} 種。',
            CN: f'{GAME[CN]}共有 {n} 种声骸：COST 4 有 {counts[4]} 种，COST 3 有 {counts[3]} 种，COST 1 有 {counts[1]} 种。',
            JA: f'{GAME[JA]}の音骸は{n}種で、COST4が{counts[4]}種、COST3が{counts[3]}種、COST1が{counts[1]}種である。',
            KO: f'{GAME[KO]}의 에코는 {n}종으로, COST 4가 {counts[4]}종, COST 3이 {counts[3]}종, COST 1이 {counts[1]}종이다.'}[lang]
    rows = [[link(lang, echo_title(c, lang), f'echoes/cost-{c}'), sep(lang).join(class_name(cl, lang) for cl in COSTS[c]), str(counts[c])] for c in COSTS]
    body = table([L['cost'][lang], L['class'][lang], L['count'][lang]], rows)
    body += '\n\n' + link(lang, SONATA_TITLE[lang], 'sonatas')
    body += '\n\n' + link(lang, MAIN_STATS_TITLE[lang], 'echoes/main-stats')
    fm = {'title': ECHOES_TITLE[lang], 'description': desc, 'appliesTo': applies(lang, 'gear'), 'caveat': ECHO_CAVEAT[lang],
          'aliases': aliases_of([ECHOES_TITLE[x] for x in LANGS] + ['Echo list'], ECHOES_TITLE[lang]), 'sources': client_sources(lang)}
    write(lang, 'echoes/index.md', fm, body)


MAIN_STATS_TITLE = {EN: 'Echo Main Stats', TW: '聲骸主要屬性', CN: '声骸主要属性', JA: '音骸のメインステ', KO: '에코 주요 속성'}
MAIN_STATS_CAVEAT = {
    EN: 'The main stat values are those of a 5-Star Echo; an Echo of lower quality has lower values and a lower level cap.',
    TW: '主要屬性的數值是五星聲骸的數值；品質較低的聲骸，數值與等級上限都較低。',
    CN: '主要属性的数值是五星声骸的数值；品质较低的声骸，数值与等级上限都较低。',
    JA: 'メインステの数値は星5の音骸のもので、品質の低い音骸は数値もレベル上限も低い。',
    KO: '주요 속성 수치는 5성 에코의 수치이며, 품질이 낮은 에코는 수치와 레벨 상한이 모두 더 낮다.',
}
STAT_L = {
    'fixed': {EN: '{} (every COST {} Echo)', TW: '{}（所有 COST {} 聲骸）', CN: '{}（所有 COST {} 声骸）', JA: '{}（COST{}の音骸すべて）', KO: '{}(모든 COST {} 에코)'},
    'growth': {EN: 'Both main stats grow by the same step at every level: at Lv. n they are (1 + {} × n) times their Lv. 0 value, up to the level cap of the Echo\'s quality.',
               TW: '兩項主要屬性每升一級增加的幅度相同：等級 n 時為等級 0 數值的（1 + {} × n）倍，直到該品質的等級上限。',
               CN: '两项主要属性每升一级增加的幅度相同：等级 n 时为等级 0 数值的（1 + {} × n）倍，直到该品质的等级上限。',
               JA: '2つのメインステはどちらもレベルごとに同じ幅で上がり、Lv.nではLv.0の値の（1 + {} × n）倍になる。上限はその品質のレベル上限である。',
               KO: '두 주요 속성은 모두 레벨마다 같은 폭으로 오르며, Lv.n에서는 Lv.0 수치의 (1 + {} × n)배가 된다. 상한은 해당 품질의 레벨 상한이다.'},
    'caps': {EN: 'Level cap and {}s', TW: '等級上限與{}', CN: '等级上限与{}', JA: 'レベル上限と{}', KO: '레벨 상한과 {}'},
    'cap': {EN: 'Level cap', TW: '等級上限', CN: '等级上限', JA: 'レベル上限', KO: '레벨 상한'},
    'slots': {EN: '{} slots', TW: '{}欄位', CN: '{}栏位', JA: '{}枠', KO: '{} 슬롯'},
    'opens': {EN: 'A slot opens at', TW: '欄位開啟等級', CN: '栏位开启等级', JA: '枠が開くレベル', KO: '슬롯 개방 레벨'},
}


def stat_value(st, level):
    (v,) = [x['value'] for x in st['levels'] if x['level'] == level]
    return f'{v:g}%' if st['kind'] == 'percent' else f'{v:g}'


def main_stats_page(lang):
    title = MAIN_STATS_TITLE[lang]
    desc = {EN: "An Echo's main stats are one stat from its COST's list and one stat that every Echo of that COST has.",
            TW: '聲骸的主要屬性是取自其 COST 清單的一項屬性，加上同 COST 聲骸皆有的一項屬性。',
            CN: '声骸的主要属性是取自其 COST 列表的一项属性，加上同 COST 声骸都有的一项属性。',
            JA: '音骸のメインステは、COSTごとの一覧から1つと、同じCOSTの音骸すべてに付く1つである。',
            KO: '에코의 주요 속성은 COST별 목록 중 하나와, 같은 COST의 모든 에코에 붙는 속성 하나다.'}[lang]
    (curve,) = ECHO_STATS['growth']
    ratios = {x['level']: x['ratio'] for x in curve['levels']}
    step = ratios[1] - ratios[0]
    assert ratios[0] == 1 and all(abs(r - (1 + step * lv)) < 1e-9 for lv, r in ratios.items()), 'growth is not linear'
    top = max(q['quality'] for q in ECHO_STATS['qualities'])
    cap = next(q['maxLevel'] for q in ECHO_STATS['qualities'] if q['quality'] == top)
    head = [ECHO_STATS['labels']['mainStats']['names'][lang]] + [rarity_name(top, lang) + (', ' if lang in (EN, KO) else '，' if lang in (TW, CN) else '、') + L['lv'][lang].format(lv)
                                      for lv in (0, cap)]
    parts = [f"## {ECHO_STATS['labels']['mainStats']['names'][lang]}", STAT_L['growth'][lang].format(f'{step:g}')]
    for c in ECHO_STATS['costs']:
        assert c['cost'] in COSTS and tuple(c['classes']) == COSTS[c['cost']], c['cost']
        (q,) = [x for x in c['qualities'] if x['quality'] == top]
        for st in q['main'] + [q['fixed']]:
            assert st['kind'] == 'percent' or all(x['value'] == int(x['value']) for x in st['levels']), st  # flat values shown as given
        rows = [[cell(st['names'][lang]), stat_value(st, 0), stat_value(st, cap)] for st in q['main']]
        f = q['fixed']
        rows.append([STAT_L['fixed'][lang].format(cell(f['names'][lang]), c['cost']), stat_value(f, 0), stat_value(f, cap)])
        parts.append(f"### COST {c['cost']}")
        parts.append(table(head, rows))
    sub = ECHO_STATS['labels']['substat']['names'][lang]
    parts.append(f"## {STAT_L['caps'][lang].format(sub.lower() if lang == EN else sub)}")
    rows = [[rarity_name(q['quality'], lang), str(q['maxLevel']), str(len(q['substatSlotLevels'])),
             sep(lang).join(L['lv'][lang].format(lv) for lv in q['substatSlotLevels']) or '—'] for q in ECHO_STATS['qualities']]
    parts.append(table([L['rarity'][lang], STAT_L['cap'][lang], STAT_L['slots'][lang].format(sub), STAT_L['opens'][lang]], rows))
    body = '\n\n'.join(parts)
    extra = ['Echo main stat', 'Echo stats', '聲骸主屬性', '声骸主属性', '声骸主词条', '音骸 メインステータス', '에코 주 속성']
    fm = {'title': title, 'description': desc, 'appliesTo': applies(lang, 'gear'), 'caveat': MAIN_STATS_CAVEAT[lang],
          'aliases': aliases_of([MAIN_STATS_TITLE[x] for x in LANGS] + extra, title), 'sources': client_sources(lang)}
    write(lang, 'echoes/main-stats.md', fm, body)


SONATA_TITLE = {EN: 'Sonata Effects', TW: ui('sonataEffect', TW), CN: ui('sonataEffect', CN), JA: ui('sonataEffect', JA), KO: ui('sonataEffect', KO)}


def sonatas_page(lang):
    n = len(SONATAS)
    shapes = [tuple(f['pieces'] for f in s['effects']) for s in SONATAS]
    two_five = sum(1 for x in shapes if x == (2, 5))
    others = sorted({x for x in shapes if x != (2, 5)})
    desc = {EN: f'Wuthering Waves has {n} Sonata sets; {two_five} of them have a 2-piece and a 5-piece effect.',
            TW: f'{GAME[TW]}共有 {n} 種合鳴，其中 {two_five} 種有 2 件與 5 件效果。',
            CN: f'{GAME[CN]}共有 {n} 种合鸣，其中 {two_five} 种有 2 件与 5 件效果。',
            JA: f'{GAME[JA]}のハーモニーは{n}種で、うち{two_five}種に2セットと5セットの効果がある。',
            KO: f'{GAME[KO]}의 화음은 {n}종이며, 그중 {two_five}종은 2세트와 5세트 효과가 있다.'}[lang]
    # Counts, not names: the caveat comes before the answer in the full HTML text, which has to stay within 5,000 characters.
    other_txt = []
    for shape in others:
        k = sum(1 for y in shapes if y == shape)
        p = ' + '.join(str(x) for x in shape)
        other_txt.append({EN: f"{k} {'set has' if k == 1 else 'sets have'} a {p}-piece effect only", TW: f'{k} 種只有 {p} 件效果',
                          CN: f'{k} 种只有 {p} 件效果', JA: f'{k}種は{p}セット効果のみ', KO: f'{k}종은 {p}세트 효과만'}[lang])
    caveat = {EN: 'Not every set has 2-piece and 5-piece effects: ' + ', '.join(other_txt) + '.',
              TW: '不是每種合鳴都有 2 件與 5 件效果：' + '，'.join(other_txt) + '。',
              CN: '不是每种合鸣都有 2 件与 5 件效果：' + '，'.join(other_txt) + '。',
              JA: 'すべてのハーモニーに2セットと5セットの効果があるわけではない。' + '、'.join(other_txt) + '。',
              KO: '모든 화음에 2세트와 5세트 효과가 있는 것은 아니다. ' + ', '.join(other_txt) + ' 있다.'}[lang]
    parts = []
    for s in SONATAS:
        parts.append(f"## {cell(s['names'][lang])}")
        for f in s['effects']:
            parts.append(L['pieces'][lang].format(f['pieces']) + '\n\n' + quoted(f['text'][lang]))
        carriers = [e for e in ECHOES if any(x['id'] == s['id'] for x in e['sonatas'])]
        carriers.sort(key=lambda e: (-e['cost'], e['release']['date'], e['id']))
        links = [link(lang, cell(e['names'][lang]), *ANCHOR[('echo', e['id'], lang)]) for e in carriers]
        parts.append(L['carriedBy'][lang] + ' ' + sep(lang).join(links))
    body = '\n\n'.join(parts)
    for s, h in zip(SONATAS, [h for h in headings(body) if h[0] == 2]):
        ANCHOR[('sonata', s['id'], lang)] = ('sonatas', h[2])
    fm = {'title': SONATA_TITLE[lang], 'description': desc, 'appliesTo': applies(lang, 'gear'), 'caveat': caveat,
          'aliases': aliases_of([SONATA_TITLE[x] for x in LANGS] + ['Sonata sets', 'Echo sets'], SONATA_TITLE[lang]),
          'sources': client_sources(lang),
          # The table of contents would repeat all set names twice (desktop and mobile) before the
          # answer line, past the first 5,000 characters of the full HTML text.
          'tableOfContents': False}
    write(lang, 'sonatas.md', fm, body)


# ---------------------------------------------------------------- enemies

ENEMY_SLUG = {c: TERMS['echoClasses'][str(c)]['names'][EN].lower().replace(' ', '-') for c in range(4)}
ENEMY_CAVEAT = {
    EN: "The attribute column gives each enemy's own attribute, not its resistances.",
    TW: '屬性欄是敵人自身的屬性，不是它的抗性。',
    CN: '属性栏是敌人自身的属性，不是它的抗性。',
    JA: '属性の欄は敵自身の属性で、耐性ではない。',
    KO: '속성 열은 적 자신의 속성이며, 저항이 아니다.',
}
ECHO_BY_ID = {e['id']: e for e in ECHOES}
RES_ORDER = {r['slug']: k for k, r in enumerate(RES)}
WEAPON_BY_ID = {w['id']: w for w in WEAPONS}
ENEMY_BY_ID = {e['id']: e for e in ENEMIES}


def enemy_title(c, lang):
    n = class_name(c, lang)
    return {EN: f'{n} enemies', TW: f'{n}敵人', CN: f'{n}敌人', JA: f'{n}の敵', KO: f'{n} 적'}[lang]


def enemy_link(en, lang):
    return link(lang, cell(en['names'][lang]), f"enemies/{ENEMY_SLUG[en['class']['id']]}")


def enemy_page(c, lang):
    es = [e for e in ENEMIES if e['class']['id'] == c]
    n, k = len(es), sum(1 for e in es if e['echoes'])
    cls = class_name(c, lang)
    desc = {EN: f'{cls} enemies are {n} enemies of Wuthering Waves; {k} of them drop an Echo.',
            TW: f'{cls}敵人共 {n} 種，其中 {k} 種會掉落聲骸。', CN: f'{cls}敌人共 {n} 种，其中 {k} 种会掉落声骸。',
            JA: f'{cls}の敵は{n}種で、そのうち{k}種が音骸をドロップする。', KO: f'{cls} 적은 {n}종이며, 그중 {k}종이 에코를 드롭한다.'}[lang]
    if k == n:
        desc = {EN: f'{cls} enemies are {n} enemies of Wuthering Waves, each of which drops an Echo.',
                TW: f'{cls}敵人共 {n} 種，每種都會掉落聲骸。', CN: f'{cls}敌人共 {n} 种，每种都会掉落声骸。',
                JA: f'{cls}の敵は{n}種で、どれも音骸をドロップする。', KO: f'{cls} 적은 {n}종이며, 모두 에코를 드롭한다.'}[lang]
    mats_col = any(e['materials'] for e in es)
    res_col = any(e.get('raisedResistance') for e in es)
    rows = []
    for e in es:
        echoes = [ECHO_BY_ID[i] for i in e['echoes']]
        sonatas = []
        for x in echoes:
            for so in x['sonatas']:
                if so['id'] not in [y['id'] for y in sonatas]:
                    sonatas.append(so)
        row = [cell(e['names'][lang]), sep(lang).join(cell(a['names'][lang]) for a in e['attributes']),
               sep(lang).join(link(lang, cell(x['names'][lang]), *ANCHOR[('echo', x['id'], lang)]) for x in echoes) or '—',
               sep(lang).join(link(lang, cell(so['names'][lang]), *ANCHOR[('sonata', so['id'], lang)]) for so in sonatas) or '—']
        if res_col:
            rr = e.get('raisedResistance')
            row.append(sep(lang).join(cell(a['names'][lang]) for a in rr['attributes']) if rr else '—')
        if mats_col:
            ms = [MAT_BY_ID[i] for i in e['materials']]
            row.append(sep(lang).join(link(lang, cell(m['names'][lang]), MAT_PAGE[m['id']]) for m in ms) or '—')
        rows.append(row)
    header = [L['name'][lang], L['attribute'][lang], L['echoDropped'][lang], L['sonata'][lang]] + \
        ([L['raisedRes'][lang]] if res_col else []) + ([L['bossMats'][lang]] if mats_col else [])
    body = table(header, rows)
    echo_versions = [ECHO_BY_ID[i]['release']['version'] for e in es for i in e['echoes']]
    fm = {'title': enemy_title(c, lang), 'description': desc, 'appliesTo': applies(lang, 'enemies'), 'caveat': ENEMY_CAVEAT[lang],
          'aliases': aliases_of([enemy_title(c, x) for x in LANGS] + [class_name(c, x) for x in LANGS], enemy_title(c, lang)),
          'sources': dedupe(version_sources(echo_versions, lang) + client_sources(lang) +
                            [{'title': e['raisedResistance']['title'], 'url': e['raisedResistance']['notice']} for e in es if e.get('raisedResistance')])}
    write(lang, f'enemies/{ENEMY_SLUG[c]}.md', fm, body)


def enemies_index(lang):
    classes = sorted({e['class']['id'] for e in ENEMIES})
    n = len(ENEMIES)
    names = [class_name(c, lang) for c in classes]
    listed = {EN: ', '.join(names[:-1]) + ' and ' + names[-1], TW: '、'.join(names), CN: '、'.join(names),
              JA: '・'.join(names), KO: ', '.join(names)}[lang]
    desc = {EN: f'Wuthering Waves has {n} enemies in four classes: {listed}.',
            TW: f'{GAME[TW]}共有 {n} 種敵人，分為{listed}四級。', CN: f'{GAME[CN]}共有 {n} 种敌人，分为{listed}四级。',
            JA: f'{GAME[JA]}の敵は{n}種で、{listed}の4級に分かれる。', KO: f'{GAME[KO]}의 적은 {n}종이며, {listed} 4등급으로 나뉜다.'}[lang]
    rows = [[link(lang, enemy_title(c, lang), f'enemies/{ENEMY_SLUG[c]}'), str(sum(1 for e in ENEMIES if e['class']['id'] == c)),
             str(sum(1 for e in ENEMIES if e['class']['id'] == c and e['echoes']))] for c in classes]
    body = table([L['class'][lang], L['count'][lang], L['echoDropped'][lang]], rows)
    fm = {'title': L['enemies'][lang], 'description': desc, 'appliesTo': applies(lang, 'enemies'), 'caveat': ENEMY_CAVEAT[lang],
          'aliases': aliases_of([L['enemies'][x] for x in LANGS] + ['Enemy list', 'Bosses', 'Boss', '首領', 'ボス', '보스'], L['enemies'][lang]),
          'sources': client_sources(lang)}
    write(lang, 'enemies/index.md', fm, body)


# ---------------------------------------------------------------- materials

def _group_key(m):
    return m['group']['names'][EN]


CURRENCY = [m for m in MATERIALS if m['group']['id'] == 2]
MAT_GROUPS = []  # (slug, names, [materials]) in the client's group order
for _m in sorted((m for m in MATERIALS if m['group']['id'] != 2), key=lambda m: m['group']['id']):
    _slug = _group_key(_m).lower().replace(' ', '-') + 's'
    if not MAT_GROUPS or all(g[0] != _slug for g in MAT_GROUPS):
        MAT_GROUPS.append((_slug, _m['group']['names'], []))
    next(g for g in MAT_GROUPS if g[0] == _slug)[2].append(_m)
for _g in MAT_GROUPS:
    _g[2].sort(key=lambda m: (m['sort'], m['id']))
MAT_BY_ID = {m['id']: m for m in MATERIALS}
MAT_PAGE = {m['id']: f'materials/{g[0]}' for g in MAT_GROUPS for m in g[2]}
for _m in CURRENCY:
    MAT_PAGE[_m['id']] = 'materials'
MAT_CAVEAT = {
    EN: 'The game client lists some ways to obtain a material before they open in the game.',
    TW: '遊戲客戶端會在部分取得途徑開放之前就列出它們。',
    CN: '游戏客户端会在部分获取途径开放之前就列出它们。',
    JA: 'ゲームクライアントは、一部の入手経路をゲーム内で開放される前から載せている。',
    KO: '게임 클라이언트는 일부 획득 경로를 게임에서 개방되기 전부터 싣고 있다.',
}


def material_cell(m, lang):
    return link(lang, cell(m['names'][lang]), MAT_PAGE[m['id']])


def used_by(m, lang):
    """The Resonators (each linked) and the weapons (by type, the type page linked once) that use a material."""
    res = sorted((RES_BY[x] for x in m['usedBy']['resonators']), key=lambda r: RES_ORDER[r['slug']])
    rcell = sep(lang).join(link(lang, cell(rname(r, lang)), f"resonators/{r['slug']}") for r in res) or '—'
    groups = []
    for t in sorted({WEAPON_BY_ID[i]['type']['id'] for i in m['usedBy']['weapons']}):
        ws = sorted((WEAPON_BY_ID[i] for i in m['usedBy']['weapons'] if WEAPON_BY_ID[i]['type']['id'] == t), key=lambda w: (-w['rarity'], w['id']))
        groups.append(link(lang, cell(weapon_type_name(t, lang)), f'weapons/{WEAPON_SLUG[t]}') + L['colon'][lang] + sep(lang).join(cell(w['names'][lang]) for w in ws))
    wcell = ('; ' if lang in (EN, KO) else '；').join(groups) or '—'
    return rcell, wcell


def obtain_ways(m, lang):
    out = []
    for o in m['obtain']:
        t = cell(o['text'][lang])
        out.append(enemy_link_text(o['enemy'], t, lang) if o.get('enemy') else t)
    return sep(lang).join(out) or '—'


def enemy_link_text(eid, text, lang):
    return link(lang, text, f"enemies/{ENEMY_SLUG[ENEMY_BY_ID[eid]['class']['id']]}")


def material_page(g, lang):
    slug, names, ms = g
    title = names[lang]
    nr = len({r for m in ms for r in m['usedBy']['resonators']})
    nw = len({w for m in ms for w in m['usedBy']['weapons']})
    desc = {EN: f'{title}s are {len(ms)} materials of Wuthering Waves, used by {nr} Resonators and {nw} weapons.',
            TW: f'{title}共 {len(ms)} 種，{nr} 位共鳴者與 {nw} 把武器會用到。', CN: f'{title}共 {len(ms)} 种，{nr} 位共鸣者与 {nw} 把武器会用到。',
            JA: f'{title}は{len(ms)}種で、共鳴者{nr}人と武器{nw}種が使う。', KO: f'{title}는 {len(ms)}종이며, 공명자 {nr}명과 무기 {nw}종이 사용한다.'}[lang]
    header = [L['name'][lang], L['resonators'][lang], L['weapon'][lang], L['howObtained'][lang]]
    rows = lambda sub: table(header, [[cell(m['names'][lang]), *used_by(m, lang), obtain_ways(m, lang)] for m in sub])
    drop = [m for m in ms if any(o['kind'] == 'drop' for o in m['obtain'])]
    rest = [m for m in ms if m not in drop]
    # One long table is read by Readability-style extractors as the whole article, without the
    # answer line; a group that mixes enemy drops with other materials gets a section for each.
    if drop and rest:
        body = f"## {L['enemyDrop'][lang]}\n\n{rows(drop)}\n\n## {L['notEnemyDrop'][lang]}\n\n{rows(rest)}"
    else:
        body = rows(ms)
    versions = [RES_BY[r]['release']['version'] for m in ms for r in m['usedBy']['resonators']] + \
               [WEAPON_BY_ID[w]['release']['version'] for m in ms for w in m['usedBy']['weapons']]
    fm = {'title': title, 'description': desc, 'appliesTo': applies(lang, 'materials'), 'caveat': MAT_CAVEAT[lang],
          'aliases': aliases_of([names[x] for x in LANGS], title),
          'sources': dedupe(version_sources(versions, lang) + client_sources(lang))}
    write(lang, f'{MAT_PAGE[ms[0]["id"]]}.md', fm, body)


def materials_index(lang):
    n = sum(len(g[2]) for g in MAT_GROUPS)
    desc = {EN: f'Wuthering Waves Resonators and weapons use {n} materials in {len(MAT_GROUPS)} groups, besides Shell Credit.',
            TW: f'{GAME[TW]}的共鳴者與武器共用到 {n} 種材料，分 {len(MAT_GROUPS)} 類，另有貝幣。',
            CN: f'{GAME[CN]}的共鸣者与武器共用到 {n} 种材料，分 {len(MAT_GROUPS)} 类，另有贝币。',
            JA: f'{GAME[JA]}の共鳴者と武器が使う素材は{n}種で、{len(MAT_GROUPS)}分類に分かれ、ほかにシェルコインがある。',
            KO: f'{GAME[KO]}의 공명자와 무기가 쓰는 재료는 {n}종으로 {len(MAT_GROUPS)}분류이며, 이 밖에 클램 코인이 있다.'}[lang]
    if lang == TW or lang == CN:
        desc = desc.replace('貝幣', CURRENCY[0]['names'][TW]).replace('贝币', CURRENCY[0]['names'][CN])
    rows = [[link(lang, cell(names[lang]), f'materials/{slug}'), str(len(ms))] for slug, names, ms in MAT_GROUPS]
    body = table([L['group'][lang], L['count'][lang]], rows)
    nr, nw = len(RES), len(WEAPONS)
    for m in CURRENCY:
        users = {EN: f'{len(m["usedBy"]["resonators"])} of {nr} Resonators, {len(m["usedBy"]["weapons"])} of {nw} weapons',
                 TW: f'{nr} 位共鳴者中 {len(m["usedBy"]["resonators"])} 位，{nw} 把武器中 {len(m["usedBy"]["weapons"])} 把',
                 CN: f'{nr} 位共鸣者中 {len(m["usedBy"]["resonators"])} 位，{nw} 把武器中 {len(m["usedBy"]["weapons"])} 把',
                 JA: f'共鳴者{nr}人中{len(m["usedBy"]["resonators"])}人、武器{nw}種中{len(m["usedBy"]["weapons"])}種',
                 KO: f'공명자 {nr}명 중 {len(m["usedBy"]["resonators"])}명, 무기 {nw}종 중 {len(m["usedBy"]["weapons"])}종'}[lang]
        body += f"\n\n## {cell(m['group']['names'][lang])}\n\n" + table(
            [L['name'][lang], L['usedBy'][lang], L['howObtained'][lang]], [[cell(m['names'][lang]), users, obtain_ways(m, lang)]])
    fm = {'title': L['materials'][lang], 'description': desc, 'appliesTo': applies(lang, 'materials'), 'caveat': MAT_CAVEAT[lang],
          'aliases': aliases_of([L['materials'][x] for x in LANGS] + ['Material list', 'Ascension materials', '養成材料', '养成材料', '育成素材', '육성 재료'], L['materials'][lang]),
          'sources': client_sources(lang)}
    write(lang, 'materials/index.md', fm, body)


# ---------------------------------------------------------------- combat mechanics

# The page's sections: the term whose explanation opens the section, the role tags (role/roletag)
# that name it, then the terms explained under it. Ids are the client's term ids (Term/termconfig).
COMBAT = [
    (850180, (28, 29, 27, 26, 25, 24), (150811, 850008, 850012, 850011, 850010, 850013, 850009, 150806, 110809)),
    (100001, (33, 36, 40, 38, 34, 35), (100002, 100004, 100003, 100005, 100006, 100007, 121304, 151101, 151104)),
    (131110, (39,), (131112, 131111)),
]
COMBAT_TITLE = {EN: 'Combat mechanics', TW: '戰鬥機制', CN: '战斗机制', JA: '戦闘システム', KO: '전투 시스템'}


def term_name(i, lang):
    """A term's name as a label: the client's title without the brackets some languages put round it."""
    n = GLOSSARY[i]['names'][lang].strip()
    return n[1:-1] if n[:1] + n[-1:] in ('【】', '「」') else n


def combat_page(lang):
    missing = [i for sec in COMBAT for i in (sec[0],) + sec[2] if i not in GLOSSARY]
    if missing:
        raise SystemExit(f'combat page: terms not in records/glossary.json: {missing}')
    tags = {}
    for r in RES:
        for t in r['tags']:
            tags.setdefault(t['id'], (t, []))[1].append(r)
    nb, tb, un = (term_name(i, lang) for i in (850180, 100001, 131110))
    count = len(COMBAT[0][1])
    desc = {EN: f'Combat has {count} Negative Statuses, Tune Break at full Off-Tune Level and Unison; damage is 8 factors multiplied.',
            TW: f'戰鬥有 {count} 種{nb}、【偏諧值】滿時的{tb}與{un}；傷害由 8 個乘區相乘得出。',
            CN: f'战斗有 {count} 种{nb}、【偏谐值】满时的{tb}与{un}；伤害由 8 个乘区相乘得出。',
            JA: f'戦闘には{count}種の{nb}、【不協和値】最大時の{tb}、{un}がある。ダメージは8項目の積で決まる。',
            KO: f'전투에는 {count}가지 {nb}, 「부조화 수치」가 가득 찼을 때의 {tb}, {josa(un, SUBJ)} 있으며 피해는 8개 항목의 곱이다.'}[lang]
    resp, boon = term_name(131112, lang), term_name(131111, lang)
    caveat = {EN: f'{resp} does not take effect in Co-op Mode, and only Resonators who can trigger {resp} gain {boon}.',
              TW: f'{resp}在多人遊戲中不會生效，而且只有能{resp}的角色才能獲得{boon}。',
              CN: f'{resp}在联机状态下不会生效，而且只有能{resp}的角色才能获得{boon}。',
              JA: f'{resp}はマルチプレイ中は無効で、{boon}を得られるのは{resp}できるキャラだけである。',
              KO: f'{josa(resp, TOPIC)} 멀티플레이 상태에서는 적용되지 않으며, {josa(boon, TOPIC)} {resp}할 수 있는 캐릭터만 획득한다.'}[lang]
    parts = []
    for head, tag_ids, terms in COMBAT:
        parts.append(f'## {cell(term_name(head, lang))}')
        parts.append(quote_block(GLOSSARY[head]['text'], lang))
        rows = []
        for t in tag_ids:
            tag, rs = tags[t]
            rows.append([cell(tag['names'][lang]), sep(lang).join(link(lang, cell(rname(r, lang)), f"resonators/{r['slug']}") for r in rs)])
        parts.append(table([L['roles'][lang], L['resonators'][lang]], rows))
        for i in terms:
            parts.append(f'### {cell(term_name(i, lang))}')
            parts.append(quote_block(GLOSSARY[i]['text'], lang))
    names = [term_name(sec[0], x) for x in LANGS for sec in COMBAT]
    extra = ['Negative Status', 'Tune Break', 'Off-Tune Level', 'Unison', 'Electro Flare', 'Electro Rage',
             'Damage formula', 'Damage calculation', '傷害公式', '伤害公式', '傷害乘區', '伤害乘区', 'ダメージ計算式', '피해 공식', '데미지 공식']
    parts.append(damage.sections(lang))
    fm = {'title': COMBAT_TITLE[lang], 'description': desc, 'appliesTo': applies(lang, 'terms'), 'caveat': caveat,
          'aliases': aliases_of([COMBAT_TITLE[x] for x in LANGS] + names + extra, COMBAT_TITLE[lang]),
          'sources': client_sources(lang) + damage.sources(PIN['commit'], f"{PIN['game_version']} ({PIN['res_version']})")}
    body = '\n\n'.join(parts)
    order = [i for sec in COMBAT for i in (sec[0],) + sec[2]]
    for i, h in zip(order, [h for h in headings(body) if h[0] in (2, 3)]):
        ANCHOR[('term', i, lang)] = ('systems/combat', h[2])
    write(lang, 'systems/combat.md', fm, body)


# ---------------------------------------------------------------- resonators

def profile_title(r, lang):
    n = rname(r, lang)
    return {EN: f'{n}: Profile', TW: f'{n}的檔案', CN: f'{n}的档案', JA: f'{n}のプロフィール', KO: f'{n} 프로필'}[lang]


def describe(r, lang):
    n, rar, v = rname(r, lang), r['rarity'], r['release']['version']
    attr, wt = r['attribute']['names'][lang], r['weaponType']['names'][lang]
    return {EN: f"{n} is a {rar}-star {attr} Resonator who uses {WEAPON_EN[r['weaponType']['id']]}, added in Version {v}.",
            TW: f'{n}是 {rar} 星{attr}共鳴者，使用{wt}，{v} 版加入。',
            CN: f'{n}是 {rar} 星{attr}共鸣者，使用{wt}，{v} 版本加入。',
            JA: f'{n}は{wt}を使う星{rar}・{attr}の共鳴者で、バージョン{v}で追加された。',
            KO: f'{josa(n, TOPIC)} {josa(wt, OBJ)} 사용하는 {rar}성 {attr} 공명자로, {v} 버전에 추가되었다.'}[lang]


def caveat_of(r, ob, lang):
    n = rname(r, lang)
    if r['slug'].startswith('rover-'):
        return {EN: f'{n} has a female and a male form with the same stats, skills and Resonance Chain.',
                TW: f'{n}有女性與男性兩種形態，屬性、技能與共鳴鏈相同。',
                CN: f'{n}有女性与男性两种形态，属性、技能与共鸣链相同。',
                JA: f'{n}には女性と男性の2つの姿があり、ステータス・スキル・共鳴チェーンは同じである。',
                KO: f'{n}에게는 여성과 남성 두 가지 모습이 있으며, 스탯·스킬·공명 체인은 같다.'}[lang]
    if ob and ob['kind'] == 'featured5':
        cat = BEGINNER['category'][lang]
        return {EN: f"{n} is obtained from featured Resonator Convene banners, which run on set dates; the {cat} does not offer {n}.",
                TW: f'{n}在開放期間固定的活動喚取中取得；{cat}不提供{n}。',
                CN: f'{n}在开放期间固定的活动唤取中获得；{cat}不提供{n}。',
                JA: f'{n}は開催期間が決まったピックアップ集音で入手でき、{cat}では選べない。',
                KO: f'{josa(n, TOPIC)} 기간이 정해진 픽업 튜닝에서 얻을 수 있으며, {cat}에서는 선택할 수 없다.'}[lang]
    items = {tuple((m['id'], m['count']) for m in c['materials']) for c in r['chain']}
    assert len(items) == 1 and len(r['chain']) == 6 and r['chain'][0]['materials'][0]['count'] == 1, r['slug']
    item = r['chain'][0]['materials'][0]['names'][lang]
    return {EN: f'Each of the six Resonance Chain nodes of {n} costs one {item}.',
            TW: f'{n}的共鳴鏈六個節點各消耗 1 個「{item}」。',
            CN: f'{n}的共鸣链六个节点各消耗 1 个「{item}」。',
            JA: f'{n}の共鳴チェーンは6つのノードそれぞれに「{item}」を1つ消費する。',
            KO: f'{n}의 공명 체인은 노드 6개가 각각 「{item}」 1개를 소모한다.'}[lang]


def obtain_cell(ob, lang):
    if ob['kind'] == 'main':
        return L['mainStory'][lang]
    if ob['kind'] == 'beginner':
        return {EN: f"Selectable in the {BEGINNER['category'][EN]}", TW: f"{BEGINNER['category'][TW]}可選",
                CN: f"{BEGINNER['category'][CN]}可选", JA: f"{BEGINNER['category'][JA]}で選択可能",
                KO: f"{BEGINNER['category'][KO]}에서 선택 가능"}[lang]
    b = ob['banner']
    name, date = cell(bname(b, lang)), banner_start_date(b)
    if ob['kind'] == 'featured5':
        return {EN: f'Featured five-star of the Convene “{name}”, first from {date}', TW: f'「{name}」喚取的 5 星角色，首次於 {date} 開始',
                CN: f'「{name}」唤取的 5 星角色，首次于 {date} 开始', JA: f'「{name}」の★5ピックアップ対象（初回は{date}から）',
                KO: f'「{name}」 튜닝의 5성 픽업 대상(첫 회 {date}부터)'}[lang]
    return {EN: f'Featured four-star of the Convene “{name}”, first from {date}', TW: f'「{name}」喚取的 4 星角色，首次於 {date} 開始',
            CN: f'「{name}」唤取的 4 星角色，首次于 {date} 开始', JA: f'「{name}」の★4ピックアップ対象（初回は{date}から）',
            KO: f'「{name}」 튜닝의 4성 픽업 대상(첫 회 {date}부터)'}[lang]


VA_ORDER = ('zh', 'ja', 'ko', 'en')


def basic_rows(r, ob, lang):
    prof = r['archives'][0]['profile']
    v = r['release']['version']
    rows = [
        [L['rarity'][lang], f"{r['rarity']}★"],
        [L['attribute'][lang], cell(r['attribute']['names'][lang])],
        [L['weapon'][lang], cell(r['weaponType']['names'][lang])],
        [L['roles'][lang], sep(lang).join(cell(t['names'][lang]) for t in r['tags'])],
        [L['version'][lang], f"{link(lang, v, f'versions/{vslug(v)}')} ({r['release']['date']})" if lang in (EN, KO)
         else f"{link(lang, v, f'versions/{vslug(v)}')}（{r['release']['date']}）"],
    ]
    if ob:
        rows.append([L['obtain'][lang], obtain_cell(ob, lang)])
    for key in ('birthday', 'birthplace', 'affiliation'):
        rows.append([L[key][lang], ' / '.join(cell(t) for _, t in text_of(prof[key], lang))])
    for va in VA_ORDER:
        if va not in prof['voiceActors']:
            continue
        if len(r['archives']) > 1:
            # The Rover: each form has its own voice actors; the form's gender as the game writes it.
            value = ' / '.join(f"{cell(a['profile']['voiceActors'][va][lang])}{paren(cell(a['profile']['gender'][lang]), lang)}"
                               for a in r['archives'] if va in a['profile']['voiceActors'])
        else:
            value = cell(prof['voiceActors'][va][lang])
        rows.append([L['va'][va][lang], value])
    rows.append([L['archives'][lang], link(lang, cell(profile_title(r, lang)), f"resonators/{r['slug']}/profile")])
    return rows


def skill_heading(s, lang):
    t, n = s['typeNames'][lang], s['name'][lang]
    if n.startswith(t):
        return n
    return f'{t}: {n}' if lang in (EN, KO) else f'{t}：{n}'


def level_value(v, lang):
    return v[lang] if isinstance(v, dict) else v


def skill_mats(r):
    total, names = {}, {}
    for s in r['skills']:
        for up in s.get('upgrade') or []:
            for m in up['materials']:
                total[m['id']] = total.get(m['id'], 0) + m['count']
                names[m['id']] = m['names']
    for node in r['statNodes']:
        for m in node['materials']:
            total[m['id']] = total.get(m['id'], 0) + m['count']
            names[m['id']] = m['names']
    order = [i for i in total if i != 2] + ([2] if 2 in total else [])
    return [(i, names[i], total[i]) for i in order]


def terms_section(ids, lang):
    """A section 注釋: a link to systems/combat for each term explained there, then the client's
    explanation of each other term, in the order given."""
    block = [f"## {L['terms'][lang]}"]
    shared = [i for i in ids if ('term', i, lang) in ANCHOR]
    if shared:
        block.append(f'{COMBAT_TITLE[lang]}{L["colon"][lang]}' + sep(lang).join(
            link(lang, cell(term_name(i, lang)), *ANCHOR[('term', i, lang)]) for i in shared))
    for i in ids:
        if i not in shared:
            block.append(f'### {cell(term_name(i, lang))}\n\n' + quote_block(GLOSSARY[i]['text'], lang))
    return '\n\n'.join(block)


# Where the client's editions of one skill text disagree on a value a player acts on, the page says
# so below the text (../AGENTS.md: editions are separate sources). Keyed by (resonator slug, skill
# id); `holds` lists, per record text, the strings that make the disagreement: the build stops when
# the record no longer holds one of them, so a new pin that changes the text gets read again.
EDITION_NOTES = {
    # Forte Circuit, Heavy Attack: Primordial Chi Spiral. Checked at the pinned client: the English
    # text key Skill_1001907_SkillDescribe itself writes "3" for Outer (not a parameter).
    ('jianxin', 1001907): {
        'holds': [
            ('skill', EN, 'Major Zhoutian - Inner: Gain Zhoutian Progress 3 shield'),
            ('skill', EN, 'Major Zhoutian - Outer: Gain Zhoutian Progress 3 shield'),
            ('skill', TW, '大周天·外：獲得運氣4層的護盾'),
            ('skill', CN, '大周天·外：获得运气4层的护盾'),
            ('skill', JA, '大周天・外：レベル4のシールド'),
            ('skill', KO, '대주천 · 외: 4스택의'),
            ('chain6', EN, 'Obtain a Zhoutian Progress 4 Shield'),
            ('chain6', TW, '達到大周天·外階段的護盾'),
            ('chain6', CN, '达到大周天·外阶段的护盾'),
            ('chain6', JA, '大周天・外のシールド'),
            ('chain6', KO, '외단계에 도달하는 실드'),
            ('chainName', EN, 'Truth from Within'), ('chainName', TW, '向己而生'), ('chainName', CN, '向己而生'),
            ('chainName', JA, '己がための命'), ('chainName', KO, '자신을 위하여'),
        ],
        'note': {
            EN: 'In the English text, “Major Zhoutian - Outer” gives a “Zhoutian Progress 3 shield”, the same level as '
                '“Major Zhoutian - Inner”; the Chinese, Japanese and Korean texts give it a level 4 shield. '
                'In Resonance Chain node 6, “Truth from Within”, the English text names a “Zhoutian Progress 4 Shield” '
                'where the other languages name the shield of Major Zhoutian - Outer.',
            TW: '英文文字中，「Major Zhoutian - Outer」（大周天·外）獲得「Zhoutian Progress 3 shield」，與大周天·內同層；'
                '中文、日文與韓文文字為 4 層護盾。共鳴鏈第 6 節點「向己而生」的英文文字寫「Zhoutian Progress 4 Shield」，'
                '其他語言寫達到大周天·外階段的護盾。',
            CN: '英文文本中，「Major Zhoutian - Outer」（大周天·外）获得「Zhoutian Progress 3 shield」，与大周天·内同层；'
                '中文、日文与韩文文本为 4 层护盾。共鸣链第 6 节点「向己而生」的英文文本写「Zhoutian Progress 4 Shield」，'
                '其他语言写达到大周天·外阶段的护盾。',
            JA: '英語のテキストでは「Major Zhoutian - Outer」（大周天・外）で「Zhoutian Progress 3 shield」を獲得し、'
                '大周天・内と同じレベルである。中国語・日本語・韓国語のテキストではレベル4のシールドである。'
                '共鳴チェーン6「己がための命」の英語のテキストは「Zhoutian Progress 4 Shield」とし、'
                'ほかの言語は大周天・外のシールドとしている。',
            KO: '영어 텍스트에서는 「Major Zhoutian - Outer」(대주천 · 외)에서 「Zhoutian Progress 3 shield」를 획득하며, '
                '대주천 · 내와 같은 단계다. 중국어·일본어·한국어 텍스트에서는 4스택 실드다. '
                '공명 체인 6 「자신을 위하여」의 영어 텍스트는 「Zhoutian Progress 4 Shield」라고 쓰고, '
                '다른 언어는 대주천 · 외 단계의 실드라고 쓴다.',
        },
    },
}


def edition_note(r, s, lang):
    """The note on a skill text whose editions disagree, or None; stops the build when the record
    no longer holds the text the note was written from."""
    note = EDITION_NOTES.get((r['slug'], s['id']))
    if not note:
        return None
    texts = {'skill': s['text'], 'chain6': r['chain'][5]['text'], 'chainName': r['chain'][5]['name']}
    for where, lg, part in note['holds']:
        if part not in texts[where][lg]:
            sys.exit(f"EDITION_NOTES {r['slug']} {s['id']}: the {where} text ({lg}) no longer holds {part!r}; "
                     'read the editions again and change or remove the note')
    return note['note'][lang]


def resonator_page(r, lang):
    ob = obtain(r)
    n = rname(r, lang)
    imgs = ART_FILES.get(r['slug'], [])
    alt = lambda e: cell(n) + (f" ({ART['form'][e['form']][lang]})" if e.get('form') else '')
    parts = [' '.join(f"![{alt(e)}](/art/resonators/{e['file']}.webp)" for e in imgs)] if imgs else []
    parts.append(f"## {L['basic'][lang]}\n\n" + table([L['item'][lang], L['value'][lang]], basic_rows(r, ob, lang)))
    # base stats
    lab = r['stats']['labels']
    flat = ['LifeMax', 'Atk', 'Def']
    pct = [k for k in lab if lab[k]['kind'] == 'percent']
    rows = [[str(lv['level']), str(lv['rank'])] + [lv['values'][k]['shown'] for k in flat] for lv in r['stats']['levels']]
    first = r['stats']['levels'][0]['values']
    assert all(lv['values'][k]['value'] == first[k]['value'] for lv in r['stats']['levels'] for k in pct), r['slug']
    parts.append(f"## {L['stats'][lang]}\n\n" + table([L['level'][lang], L['ascension'][lang]] + [lab[k]['names'][lang] for k in flat], rows)
                 + '\n\n' + table([L['item'][lang], L['value'][lang]], [[lab[k]['names'][lang], f"{first[k]['value']:g}%"] for k in pct]))
    # skills
    parts.append(f"## {L['skills'][lang]}")
    for s in r['skills']:
        block = [f'### {cell(skill_heading(s, lang))}', quote_block(s['text'], lang)]
        if edition_note(r, s, lang):
            block.append(edition_note(r, s, lang))
        if s.get('coopText'):
            block.append(L['coop'][lang] + '\n\n' + quote_block(s['coopText'], lang))
        if s.get('levels'):
            top = s['maxLevel']
            cols = [1] + ([top] if top > 1 else [])
            rows = [[cell(row['label'][lang])] + [cell(level_value(row['values'][c - 1], lang)) for c in cols] for row in s['levels']]
            block.append(table([L['item'][lang]] + [L['lv'][lang].format(c) for c in cols], rows))
        parts.append('\n\n'.join(block))
    if r['statNodes']:
        rows = [[cell(x['name'][lang]), cell(x['text'][lang])] for x in r['statNodes']]
        parts.append(f"## {L['statNodes'][lang]}\n\n" + table([L['name'][lang], L['bonus'][lang]], rows))
    # Resonance Chain
    parts.append(f"## {L['chain'][lang]}")
    for c in r['chain']:
        parts.append(f"### {c['index']}. {cell(c['name'][lang])}\n\n" + quote_block(c['text'], lang))
    # the terms these texts link: the client's explanation of each, or a link to the combat page
    if r.get('terms'):
        parts.append(terms_section(r['terms'], lang))
    # materials
    rows = [[str(a['rank']), str(a['atLevel']), str(a['maxLevel']), mats(a['materials'], lang)] for a in r['ascension']]
    parts.append(f"## {L['ascMat'][lang]}\n\n" + table([L['rank'][lang], L['atLevel'][lang], L['maxLevel'][lang], L['materials'][lang]], rows))
    rows = [[material_cell({'id': i, 'names': names}, lang), f'{count:,}'] for i, names, count in skill_mats(r)]
    parts.append(f"## {L['skillMat'][lang]}\n\n" + table([L['material'][lang], L['skillMatCount'][lang]], rows))
    body = '\n\n'.join(parts)

    all_names = [r['names'][x] for x in LANGS] + [f['names'][x] for f in r.get('forms', []) for x in LANGS]
    sources = [version_source(r['release']['version'], lang)]
    if ob and ob.get('banner'):
        sources.append(banner_source(ob['banner'], lang))
    if r['release']['notice'] == UPDATE_CONTENT.get(r['release']['version']):  # the release date's own source
        sources.append({'title': SRC_T['content'][lang].format(r['release']['version']), 'url': r['release']['notice']})
    sources += client_sources(lang)
    fm = {'title': n, 'description': describe(r, lang), 'appliesTo': applies(lang, 'skills'), 'caveat': caveat_of(r, ob, lang),
          'effectiveDate': r['release']['date'], 'aliases': aliases_of(all_names, n),
          'art': [{'title': ART['title'][lang], 'url': ART['url']}] + [{'title': ART['file'][lang] + (f" ({ART['form'][e['form']][lang]})" if e.get('form') else ''), 'url': e['url']} for e in ART_FILES.get(r['slug'], [])], 'sources': dedupe(sources)}
    if not ART_FILES.get(r['slug']):  # the official roster has no art of the Resonator: nothing to credit
        del fm['art']
    write(lang, f"resonators/{r['slug']}.md", fm, body)


def has_gender(o):
    if isinstance(o, dict):
        return ('male' in o and 'female' in o) or any(has_gender(v) for v in o.values())
    if isinstance(o, list):
        return any(has_gender(v) for v in o)
    return False


def profile_page(r, lang):
    a = r['archives'][0]
    prof = a['profile']
    n = rname(r, lang)
    rows = [[L[k][lang], ' / '.join(cell(t) for _, t in text_of(prof[f], lang))]
            for k, f in (('birthday', 'birthday'), ('gender', 'gender'), ('birthplace', 'birthplace'),
                         ('affiliation', 'affiliation'), ('ability', 'resonanceAbility'))]
    many = len(r['archives']) > 1
    form = lambda x: paren(cell(x['profile']['gender'][lang]), lang) if many else ''
    rows += [[L['va'][va][lang], ' / '.join(f"{cell(x['profile']['voiceActors'][va][lang])}{form(x)}"
                                             for x in r['archives'] if va in x['profile']['voiceActors'])]
             for va in VA_ORDER if va in prof['voiceActors']]
    parts = [f"## {L['profile'][lang]}\n\n" + table([L['item'][lang], L['value'][lang]], rows)]
    for key, field in (('intro', 'introduction'), ('rer', 'resonanceEvaluationReport'), ('odr', 'overclockDiagnosticReport')):
        parts.append(f"## {L[key][lang]}\n\n" + quote_block(prof[field], lang))
    for key, items in (('stories', a['stories']), ('cherished', a['cherishedItems'])):
        if items:
            parts.append(f"## {L[key][lang]}")
            parts += [f"### {cell(x['title'][lang])}\n\n" + quote_block(x['text'], lang) for x in items]
    # The Rover: each form has its own voice actors and voice lines; each form's lines are given.
    for x, kind in [(x, kind) for x in r['archives'] for kind in ('personal', 'battle')]:
        lines = [v for v in x['voiceLines'] if v['type'] == kind]
        if lines:
            parts.append(f"## {L[kind][lang]}{form(x)}")
            parts += [f"### {cell(x['title'][lang])}\n\n" + quote_block(x['text'], lang) for x in lines]
    if r.get('profileTerms'):
        parts.append(terms_section(r['profileTerms'], lang))
    body = '\n\n'.join(parts)
    counts = [(k, x) for k, x in (('s', len(a['stories'])), ('c', len(a['cherishedItems'])), ('v', sum(len(x['voiceLines']) for x in r['archives']))) if x]
    word = {'s': {EN: '{} stories', TW: '{} 篇故事', CN: '{} 篇故事', JA: 'ストーリー{}編', KO: '스토리 {}편'},
            'c': {EN: '{} Cherished Items', TW: '{} 件珍貴之物', CN: '{} 件珍贵之物', JA: '大切な物{}点', KO: '소중한 물건 {}개'},
            'v': {EN: '{} voice lines', TW: '{} 條語音', CN: '{} 条语音', JA: 'ボイス{}件', KO: '음성 {}개'}}
    held = [word[k][lang].format(x) for k, x in counts]
    joined = {EN: ', '.join(held[:-1]) + (' and ' if len(held) > 1 else '') + held[-1],
              TW: '、'.join(held[:-1]) + ('與 ' if len(held) > 1 else '') + held[-1],
              CN: '、'.join(held[:-1]) + ('和 ' if len(held) > 1 else '') + held[-1],
              JA: '、'.join(held), KO: ', '.join(held)}[lang]
    desc = {EN: f"{n}'s archive holds {joined}.", TW: f'{n}的共鳴者檔案有 {joined}。', CN: f'{n}的共鸣者档案有 {joined}。',
            JA: f'{n}のプロフィールには{joined}がある。', KO: f'{n}의 캐릭터 프로필에는 {joined}가 있다.'}[lang]
    if r.get('forms'):
        caveat = {EN: f"{n} has a female and a male form, with different voice actors and voice lines.",
                  TW: f"{n}有女性與男性兩種形態，配音員與語音各不相同。",
                  CN: f"{n}有女性与男性两种形态，配音演员与语音各不相同。",
                  JA: f"{n}には女性と男性の姿があり、声優とボイスはそれぞれ異なる。",
                  KO: f"{n}에게는 여성과 남성 모습이 있으며, 성우와 음성이 서로 다르다."}[lang]
    elif has_gender(a):
        caveat = {EN: "Some of these texts differ for a female and a male Rover.",
                  TW: '部分文字隨漂泊者是女性或男性而不同。', CN: '部分文本随漂泊者是女性或男性而不同。',
                  JA: '一部のテキストは漂泊者が女性か男性かによって異なる。',
                  KO: '일부 텍스트는 방랑자가 여성인지 남성인지에 따라 다르다.'}[lang]
    else:
        caveat = {EN: 'Each voice language has its own voice actor: Chinese, Japanese, Korean and English.',
                  TW: '中文、日文、韓文、英文四種語音各有不同的配音員。', CN: '中文、日语、韩语、英语四种语音各有不同的配音演员。',
                  JA: '中国語・日本語・韓国語・英語の各ボイスにそれぞれ声優がいる。', KO: '중국어, 일본어, 한국어, 영어 음성마다 성우가 따로 있다.'}[lang]
    title = profile_title(r, lang)
    fm = {'title': title, 'description': desc, 'appliesTo': applies(lang, 'profile'), 'caveat': caveat,
          'aliases': aliases_of([profile_title(r, x) for x in LANGS], title), 'sources': client_sources(lang)}
    write(lang, f"resonators/{r['slug']}/profile.md", fm, body)


def attr_slug(a):
    return a['names'][EN].lower()


def attributes():
    seen = {}
    for r in RES:
        seen.setdefault(r['attribute']['id'], r['attribute'])
    return [seen[k] for k in sorted(seen)]


def attr_title(a, lang):
    n = a['names'][lang]
    return {EN: f'{n} Resonators', TW: f'{n}共鳴者', CN: f'{n}共鸣者', JA: f'{n}の共鳴者', KO: f'{n} 공명자'}[lang]


def attribute_index(a, lang):
    """One attribute's Resonators, each with its page and its archive. The full list of 61 does not
    fit in the first 5,000 characters a fetch returns, so the home page links these pages, which
    together list every resonator and archive page (the root AGENTS.md, Content contract)."""
    rs = [r for r in RES if r['attribute']['id'] == a['id']]
    n, an = len(rs), a['names'][lang]
    five = sum(1 for r in rs if r['rarity'] == 5)
    desc = {EN: f'{n} Resonators of Wuthering Waves have the {an} attribute: {five} five-star and {n - five} four-star.',
            TW: f'{GAME[TW]}的{an}共鳴者有 {n} 名：五星 {five} 名、四星 {n - five} 名。',
            CN: f'{GAME[CN]}的{an}共鸣者有 {n} 名：五星 {five} 名、四星 {n - five} 名。',
            JA: f'{GAME[JA]}の{an}属性の共鳴者は{n}人で、星5が{five}人、星4が{n - five}人。',
            KO: f'{GAME[KO]}의 {an} 속성 공명자는 {n}명으로, 5성 {five}명, 4성 {n - five}명이다.'}[lang]
    caveat = {EN: "Each Rover attribute is one entry; the Rover's female and male forms share its stats and skills.",
              TW: '漂泊者每種屬性算一名；同屬性的女性與男性形態數值與技能相同。',
              CN: '漂泊者每种属性算一名；同属性的女性与男性形态数值与技能相同。',
              JA: '漂泊者は属性ごとに1人と数え、同じ属性の女性と男性の姿はステータスとスキルが同じである。',
              KO: '방랑자는 속성마다 한 명으로 센다. 같은 속성의 여성과 남성 모습은 스탯과 스킬이 같다.'}[lang]
    if not any(r['slug'].startswith('rover') for r in rs):
        v = max((x['version'] for x in VERSIONS), key=vkey)
        caveat = {EN: f'The Rover has no {an} form up to Version {v}; its forms are Resonators of other attributes.',
                  TW: f'到 {v} 版為止，漂泊者沒有{an}形態；漂泊者的各形態屬於其他屬性。',
                  CN: f'到 {v} 版本为止，漂泊者没有{an}形态；漂泊者的各形态属于其他属性。',
                  JA: f'バージョン{v}までに漂泊者には{an}の姿がなく、漂泊者の姿はいずれもほかの属性に属する。',
                  KO: f'{v} 버전까지 방랑자의 {an} 속성은 없으며, 방랑자의 각 속성은 다른 속성에 속한다.'}[lang]
    rows = [[link(lang, cell(rname(r, lang)), f"resonators/{r['slug']}"), f"{r['rarity']}★", cell(r['weaponType']['names'][lang]),
             link(lang, L['profile'][lang], f"resonators/{r['slug']}/profile")] for r in rs]
    body = table([L['name'][lang], L['rarity'][lang], L['weapon'][lang], L['archives'][lang]], rows)
    title = attr_title(a, lang)
    vs = sorted({r['release']['version'] for r in rs}, key=vkey)
    fm = {'title': title, 'description': desc, 'appliesTo': applies(lang, 'skills'), 'caveat': caveat,
          'aliases': aliases_of([attr_title(a, x) for x in LANGS] + [f"{a['names'][EN]} characters"], title),
          'sources': dedupe(version_sources([vs[0], vs[-1]], lang) + client_sources(lang))}
    write(lang, f'resonators/{attr_slug(a)}.md', fm, body)


RES_TITLE = {EN: 'Resonators', TW: ui('resonator', TW), CN: ui('resonator', CN), JA: ui('resonator', JA), KO: ui('resonator', KO)}


def resonators_index(lang):
    n = len(RES)
    vs = sorted({r['release']['version'] for r in RES}, key=vkey)
    desc = {EN: f'Wuthering Waves has {n} Resonators, added from Version {vs[0]} to {vs[-1]}.',
            TW: f'{GAME[TW]}共有 {n} 名共鳴者，於 {vs[0]} 至 {vs[-1]} 版加入。',
            CN: f'{GAME[CN]}共有 {n} 名共鸣者，于 {vs[0]} 至 {vs[-1]} 版本加入。',
            JA: f'{GAME[JA]}の共鳴者は{n}人で、バージョン{vs[0]}～{vs[-1]}に追加された。',
            KO: f'{GAME[KO]}의 공명자는 {n}명이며, {vs[0]}~{vs[-1]} 버전에 추가되었다.'}[lang]
    caveat = {EN: "Each Rover attribute is one entry; the Rover's female and male forms share its stats and skills.",
              TW: '漂泊者每種屬性各算一名；同一屬性的女性與男性形態屬性與技能相同。',
              CN: '漂泊者每种属性各算一名；同一属性的女性与男性形态属性与技能相同。',
              JA: '漂泊者は属性ごとに1人と数え、同じ属性の女性と男性の姿はステータスとスキルが同じである。',
              KO: '방랑자는 속성마다 한 명으로 센다. 같은 속성의 여성과 남성 모습은 스탯과 스킬이 같다.'}[lang]
    # No version column: the list must fit in the first 5,000 characters a fetch returns; each
    # resonator's page and the version pages give the version.
    rows = [[link(lang, cell(rname(r, lang)), f"resonators/{r['slug']}"), f"{r['rarity']}★", cell(r['attribute']['names'][lang]),
             cell(r['weaponType']['names'][lang])] for r in RES]
    body = table([L['name'][lang], L['rarity'][lang], L['attribute'][lang], L['weapon'][lang]], rows)
    fm = {'title': RES_TITLE[lang], 'description': desc, 'appliesTo': applies(lang, 'skills'), 'caveat': caveat,
          'aliases': aliases_of([RES_TITLE[x] for x in LANGS] + ['Characters', 'Character list'], RES_TITLE[lang]),
          'sources': dedupe(version_sources([vs[0], vs[-1]], lang) + client_sources(lang))}
    write(lang, 'resonators/index.md', fm, body)


# ---------------------------------------------------------------- versions

def utc8(iso):
    m = re.fullmatch(r'(\d{4}-\d\d-\d\d)T(\d\d:\d\d)\+08:00', iso)
    return f'{m.group(1)} {m.group(2)} (UTC+8)'


def maint_span(v):
    en = (v.get('maintenance') or {}).get(EN, '')
    m = re.search(r'(\d{4}-\d\d-\d\d \d\d:\d\d) ?- ?(\d{4}-\d\d-\d\d) (\d\d:\d\d) \(UTC\+8\)', en)
    if not m:
        return None
    return f'{m.group(1)} – {m.group(2)} {m.group(3)} (UTC+8)'


def vtitle(v, lang):
    return VNAME[lang].format(v)


def new_items(v, kind, rkind, records):
    """(display names, record or None) for what a version added: the notes' list, then for
    resonators any released record of that version the list lacks (a Rover attribute that a notice
    states outside the list, records/released-extra.json). Weapons, Echoes and Sonata sets follow
    the list alone: released.json dates a Sonata set by its first carrier, which can differ from
    the notes (Wishes of Quiet Snowfall: 3.0 by carrier, new in the 3.3 notes)."""
    out, seen = [], set()
    for item in VBY[v]['new'].get(kind, []):
        rec = match(rkind, item['names'])
        out.append((item, rec))
        if rec is not None:
            seen.add(id(rec))
    for rec in records if kind == 'resonators' else []:
        if rec['release']['version'] == v and id(rec) not in seen and v != '1.0':
            out.append(({'names': rec['names']}, rec))
    return out


def shown_name(item, rec, lang):
    return item['names'].get(lang) or (rec['names'][lang] if rec else fallback(item['names'], lang))


def banner_names(b, key, kind, lang):
    out = []
    for item, rec in zip(b[key + '_star'], b[key]):
        if rec is None:
            out.append(cell(fallback(item, lang) or '—'))
        elif kind == 'resonator':
            out.append(link(lang, cell(rec['names'][lang]), f"resonators/{rec['slug']}"))
        else:
            out.append(link(lang, cell(rec['names'][lang]), *ANCHOR[('weapon', rec['id'], lang)]))
    return sep(lang).join(out)


def unnamed_count(v):
    u = VBY[v]['new'].get('echoes_unnamed')
    if not u:
        return None
    m = re.search(r'(\d+)個全新COST ?(\d)', ''.join(u.get(TW, [])))
    if not m:
        raise SystemExit(f'echoes_unnamed of {v}: count not read')
    return int(m.group(1)), int(m.group(2))


def version_page(v, lang):
    rec = VBY[v]
    date = rec['start'][:10]
    title = (rec['title'] or {}).get(lang) or (rec['title'] or {}).get(EN)
    if v == '1.0':
        desc = {EN: f'Version 1.0 is the release version of the game, which began on {date}.',
                TW: f'1.0 版是公測版本，於 {date} 開始。', CN: f'1.0 版本是公测版本，于 {date} 开始。',
                JA: f'バージョン1.0は正式リリース時のバージョンで、{date}に始まった。',
                KO: f'1.0 버전은 정식 출시 버전으로, {date}에 시작되었다.'}[lang]
    else:
        desc = {EN: f'Version {v}, “{title}”, began on {date}.', TW: f'{v} 版「{title}」於 {date} 開始。',
                CN: f'{v} 版本「{title}」于 {date} 开始。', JA: f'バージョン{v}「{title}」は{date}に始まった。',
                KO: f'{v} 버전 「{title}」{josa(title, TOPIC)[-1]} {date}에 시작되었다.'}[lang]
    parts = []
    rows = [[L['release' if v == '1.0' else 'start'][lang], utc8(rec['start'])]]
    span = maint_span(rec)
    if span:
        rows.append([L['maint'][lang], span])
    if title:
        rows.insert(0, [L['title'][lang], cell(title)])
    parts.append(f"## {L['dates'][lang]}\n\n" + table([L['item'][lang], L['value'][lang]], rows))
    sources = [version_source(v, lang)]
    vn = VNOTICES[v]
    if vn.get('maint') and notice_url(lang, vn['maint']):
        sources.append({'title': SRC_T['maint'][lang].format(v), 'url': notice_url(lang, vn['maint'])})

    res = new_items(v, 'resonators', 'resonator', RES)
    if res:
        rows = []
        for item, r in res:
            nm = cell(shown_name(item, r, lang))
            if r:
                rows.append([link(lang, nm, f"resonators/{r['slug']}"), f"{r['rarity']}★", cell(r['attribute']['names'][lang]), cell(r['weaponType']['names'][lang])])
            else:
                rows.append([nm, f"{item['rarity']}★", cell(fallback(item.get('attribute') or {}, lang) or '—'), cell(fallback(item.get('weapon') or {}, lang) or '—')])
        parts.append(f"## {L['newRes'][lang]}\n\n" + table([L['name'][lang], L['rarity'][lang], L['attribute'][lang], L['weapon'][lang]], rows))
    ws = new_items(v, 'weapons', 'weapon', WEAPONS)
    if ws:
        rows = []
        for item, w in ws:
            nm = cell(shown_name(item, w, lang))
            if w:
                rows.append([link(lang, nm, *ANCHOR[('weapon', w['id'], lang)]), f"{w['rarity']}★", cell(w['type']['names'][lang])])
            else:
                rows.append([nm, f"{item['rarity']}★", cell(fallback(item.get('type') or {}, lang) or '—')])
        parts.append(f"## {L['newWeapons'][lang]}\n\n" + table([L['name'][lang], L['rarity'][lang], L['type'][lang]], rows))
    es = new_items(v, 'echoes', 'echo', ECHOES)
    extra = unnamed_count(v)
    if es or extra:
        block = []
        if es:
            rows = []
            for item, e in es:
                nm = cell(shown_name(item, e, lang))
                if e:
                    rows.append([link(lang, nm, *ANCHOR[('echo', e['id'], lang)]), str(e['cost']), cell(e['class']['names'][lang])])
                else:
                    rows.append([nm, '—', '—'])
            block.append(table([L['name'][lang], L['cost'][lang], L['class'][lang]], rows))
        if extra:
            k, c = extra
            block.append({EN: f"Also new: {k} more COST {c} Echo{'es' if k > 1 else ''}.", TW: f'另有 {k} 個全新 COST {c} 聲骸。',
                          CN: f'另有 {k} 个全新 COST {c} 声骸。', JA: f'ほかに新しいCOST{c}の音骸が{k}種ある。',
                          KO: f'그 밖에 신규 COST {c} 에코 {k}종이 있다.'}[lang])
        parts.append(f"## {L['newEchoes'][lang]}\n\n" + '\n\n'.join(block))
    ss = new_items(v, 'sonatas', 'sonata', SONATAS)
    if ss:
        lines = []
        for item, s in ss:
            nm = cell(shown_name(item, s, lang))
            lines.append('- ' + (link(lang, nm, *ANCHOR[('sonata', s['id'], lang)]) if s else nm))
        parts.append(f"## {L['newSonatas'][lang]}\n\n" + '\n'.join(lines))
    for key, label in (('stories', 'newStories'), ('areas', 'newAreas')):
        items = rec['new'].get(key) or []
        if items:
            parts.append(f"## {L[label][lang]}\n\n" + '\n'.join('- ' + cell(fallback(x['names'], lang)) for x in items))

    bs = [b for b in FEATURED if b['version'] == v]
    if bs:
        block = [f"## {L['banners'][lang]}"]
        for kind, label in (('resonator', 'resBanners'), ('weapon', 'weaponBanners')):
            group = [b for b in bs if b['kind'] == kind]
            if not group:
                continue
            rows = [[PHASE[lang].format(b['phase']) if b['phase'] else '—', cell(bname(b, lang)), banner_names(b, 'five', kind, lang),
                     banner_names(b, 'four', kind, lang), schedule(b, lang)] for b in group]
            block.append(f"### {L[label][lang]}\n\n" + table([L['phase'][lang], L['banner'][lang], L['five'][lang], L['four'][lang], L['period'][lang]], rows))
            sources += [banner_source(b, lang) for b in group]
        parts.append('\n\n'.join(block))
    body = '\n\n'.join(parts)
    at = utc8(rec['start'])
    if v == '1.0':
        began = {EN: f'Version 1.0 began at the release time, {at}', TW: f'1.0 版從公測時間 {at} 開始',
                 CN: f'1.0 版本从公测时间 {at} 开始', JA: f'バージョン1.0は正式リリース日時の{at}に始まった',
                 KO: f'1.0 버전은 정식 출시 시각인 {at}에 시작되었다'}[lang]
    else:
        began = {EN: f'Version {v} began at the end of the update maintenance, {at}', TW: f'{v} 版於更新維護結束時 {at} 開始',
                 CN: f'{v} 版本于更新维护结束时 {at} 开始', JA: f'バージョン{v}はアップデートメンテナンス終了時の{at}に始まった',
                 KO: f'{v} 버전은 업데이트 점검이 끝난 {at}에 시작되었다'}[lang]
    clocks = {EN: '; banner times are server time.', TW: '；喚取時間為伺服器時間。', CN: '；唤取时间为服务器时间。',
              JA: '。集音の日時は各欄に記した時間（サーバー時間または日本標準時）である。',
              KO: '. 튜닝 기간은 각 칸에 적힌 시간(서버 시간 또는 한국 시간) 기준이다.'}
    caveat = began + (clocks[lang] if bs else {EN: '.', TW: '。', CN: '。', JA: '。', KO: '.'}[lang])
    t = vtitle(v, lang)
    aliases = aliases_of([vtitle(v, x) for x in LANGS] + [(rec['title'] or {}).get(x) for x in LANGS], t)
    fm = {'title': t, 'description': desc, 'appliesTo': applies(lang, 'versions'), 'caveat': caveat, 'effectiveDate': date,
          'aliases': aliases, 'sources': dedupe(sources + client_sources(lang))}
    write(lang, f'versions/{vslug(v)}.md', fm, body)


VERSIONS_TITLE = {EN: 'Versions', TW: '版本列表', CN: '版本列表', JA: 'バージョン一覧', KO: '버전 목록'}


def versions_index(lang):
    vs = sorted(VBY, key=vkey, reverse=True)
    n, first, last = len(vs), VBY[vs[-1]], VBY[vs[0]]
    desc = {EN: f'Wuthering Waves has had {n} versions, from 1.0 on {first["start"][:10]} to {vs[0]} on {last["start"][:10]}.',
            TW: f'{GAME[TW]}共有 {n} 個版本，從 {first["start"][:10]} 的 1.0 版到 {last["start"][:10]} 的 {vs[0]} 版。',
            CN: f'{GAME[CN]}共有 {n} 个版本，从 {first["start"][:10]} 的 1.0 版本到 {last["start"][:10]} 的 {vs[0]} 版本。',
            JA: f'{GAME[JA]}のバージョンは{n}個で、{first["start"][:10]}の1.0から{last["start"][:10]}の{vs[0]}まである。',
            KO: f'{GAME[KO]}의 버전은 {n}개로, {first["start"][:10]}의 1.0부터 {last["start"][:10]}의 {vs[0]}까지다.'}[lang]
    caveat = {EN: 'Start times are the end of each update maintenance in UTC+8; for Version 1.0, the release time.',
              TW: '開始時間是各版本更新維護結束的時間（UTC+8）；1.0 版為公測時間。',
              CN: '开始时间是各版本更新维护结束的时间（UTC+8）；1.0 版本为公测时间。',
              JA: '開始日時は各アップデートメンテナンスの終了日時（UTC+8）で、バージョン1.0は正式リリース日時である。',
              KO: '시작 시각은 각 업데이트 점검이 끝난 시각(UTC+8)이며, 1.0 버전은 정식 출시 시각이다.'}[lang]
    rows = [[link(lang, v, f'versions/{vslug(v)}'), cell((VBY[v]['title'] or {}).get(lang) or (VBY[v]['title'] or {}).get(EN) or '—'), utc8(VBY[v]['start'])] for v in vs]
    body = table([{EN: 'Version', TW: '版本', CN: '版本', JA: 'バージョン', KO: '버전'}[lang], L['title'][lang], L['start'][lang]], rows)
    fm = {'title': VERSIONS_TITLE[lang], 'description': desc, 'appliesTo': applies(lang, 'versions'), 'caveat': caveat,
          'aliases': aliases_of([VERSIONS_TITLE[x] for x in LANGS] + ['Version history', 'Patch history'], VERSIONS_TITLE[lang]),
          'sources': dedupe(version_sources(vs, lang))}
    write(lang, 'versions/index.md', fm, body)


# ---------------------------------------------------------------- main

# ---------------------------------------------------------------- story

STORY_ALL = sorted((json.load(open(p, encoding='utf8')) for p in glob.glob(os.path.join(ROOT, 'records', 'story', '*.json'))),
                   key=lambda r: (r['type']['tree'], r['order']))
# the main story (quest tree type 1), one page per act
STORY = [r for r in STORY_ALL if r['type']['tree'] == 1]
# the other story sections (companion stories, type 2): quest tree type -> its records in order
SIDE = {}
for _r in STORY_ALL:
    if _r['type']['tree'] != 1:
        SIDE.setdefault(_r['type']['tree'], []).append(_r)
STORY_TITLE = {EN: 'Main Quests', TW: '潮汐任務', CN: '潮汐任务', JA: '潮汐任務', KO: '조수 임무'}
SIDE_L = {
    'prev': {EN: 'Previous', TW: '上一個', CN: '上一个', JA: '前へ', KO: '이전'},
    'next': {EN: 'Next', TW: '下一個', CN: '下一个', JA: '次へ', KO: '다음'},
    'type': {EN: 'Quest type', TW: '任務類型', CN: '任务类型', JA: '任務の種類', KO: '임무 유형'},
    'titles': {EN: 'Titles', TW: '各任務名稱', CN: '各任务名称', JA: '各任務のタイトル', KO: '임무 제목'},
}


def section_path(t):
    """A story section beyond the main story: story/<its type's English name>, companion-stories."""
    return 'story/' + re.sub(r'[^a-z0-9]+', '-', SIDE[t][0]['type']['names'][EN].lower()).strip('-')


def story_path(r):
    if r['type']['tree'] != 1:
        return f"{section_path(r['type']['tree'])}/{r['slug']}"
    return f"story/chapter-{r['chapter']['id']}/{r['slug']}"


def notes_names(r):
    """The names the version notes give a node (the item that dates it), in every language."""
    for v in VERSIONS:
        for item in (v.get('new') or {}).get('stories', []):
            if item['names'].get(TW) == r['release'].get('evidence'):
                return [item['names'][x] for x in LANGS if item['names'].get(x)]
    return []


def plain(t, lang):
    """A short game text (a name, a title) as one string: both forms joined where they differ."""
    return ' / '.join(x for _, x in text_of(t, lang))


def said(line, lang):
    """One line of dialogue as Markdown: a list with one entry per form of the text (both where
    it differs for a female and a male Rover, each after its label), each entry the lines of the
    text, the first after the speaker in bold; a hard line break kept with a backslash."""
    who = f"**{cell(plain(line['speaker'], lang))}**{L['colon'][lang]}" if line.get('speaker') else ''
    out = []
    for label, text in text_of(line['text'], lang):
        q = [x[2:] for x in quoted(text).split('\n') if x != '>']
        q[0] = (f"*{cell(label)}* " if label else '') + who + q[0]
        out.append(q)
    return out


def option_lines(o, lang, pad, mark=''):
    """An option as list items: one per form of its text, a gendered form after its label; an
    option of more than one line keeps its line breaks, as a line of dialogue does."""
    out = []
    for label, x in text_of(o['text'], lang):
        head = f"> {pad}- {mark}" + (f"*{cell(label)}* " if label else '')
        if '\n' not in x.strip('\n'):
            out.append(head + cell(x))
            continue
        q = [y[2:] for y in quoted(x).split('\n') if y != '>']
        out.append(head + q[0])
        out += [f'> {pad}  {y}' for y in q[1:]]
    return out


def branch(lines, lang, depth):
    """The lines of a branch as list items nested under its option."""
    pad = '  ' * depth
    out = []
    for ln in lines:
        if 'options' in ln:
            for o in ln['options']:
                out += option_lines(o, lang, pad, f'*{L["choice"][lang]}* ')
                out += branch(o['lines'], lang, depth + 1)
        elif 'movie' in ln:
            out.append(f'> {pad}- *{L["cutscene"][lang]}*')
            out += [f'> {pad}  - ' + (f'*{cell(label)}* ' if label else '') + cell(x) for c in ln['captions'] for label, x in text_of(c, lang)]
        else:
            for form in said(ln, lang):
                out.append(f'> {pad}- {form[0]}')
                out += [f'> {pad}  {x}' for x in form[1:]]
    return out


def dialogue(lines, lang):
    """A flow's lines as Markdown blocks: runs of speech as block quotes, a line nobody speaks as a
    block quote of its own; a choice as its label and
    a quoted list of the options, each with its branch nested; a cutscene as its label and its
    captions."""
    blocks, run = [], []

    def close():
        if run:
            blocks.append('\n>\n'.join(run))
            run.clear()
    for ln in lines:
        if 'options' in ln:
            close()
            items = []
            for o in ln['options']:
                items += option_lines(o, lang, '')
                items += branch(o['lines'], lang, 1)
            blocks.append(L['choice'][lang] + '\n\n' + '\n'.join(items))
        elif 'movie' in ln:
            close()
            caps = '\n>\n'.join('> ' + (f'*{cell(label)}* ' if label else '') + quoted(x)[2:] for c in ln['captions'] for label, x in text_of(c, lang))
            blocks.append(L['cutscene'][lang] + ('\n\n' + caps if caps else ''))
        elif not ln.get('speaker'):
            # a line nobody speaks (narration, a recap) stands alone: a long run of it in one
            # quote outweighs the page for a readability-style extractor, which then drops the
            # answer line
            close()
            blocks += ['\n'.join('> ' + x for x in form) for form in said(ln, lang)]
        else:
            run += ['\n'.join('> ' + x for x in form) for form in said(ln, lang)]
    close()
    return blocks


def walk_lines(lines):
    for ln in lines:
        yield ln
        for o in ln.get('options', []):
            yield from walk_lines(o['lines'])


def act_lines(r):
    for q in r['quests']:
        for st in q['steps'] + q['other']:
            yield from walk_lines(st.get('lines', []))


def speaker_res(sp):
    """The Resonator a speaker is: the one whose English and zh-tw names both match."""
    return next((res for res in RES if res['names'][EN] == plain(sp, EN) and res['names'][TW] == plain(sp, TW)), None)


def speaker_cell(sp, lang):
    name, res = cell(plain(sp, lang)), speaker_res(sp)
    return link(lang, name, f"resonators/{res['slug']}") if res else name


def act_page(r, k, lang):
    """A page of the story: an act of the main story, or a node of another story section (a
    companion story), with the same parts."""
    main = r['type']['tree'] == 1
    seq = STORY if main else SIDE[r['type']['tree']]
    title = plain(r['names'], lang)
    v = r['release']['version']
    nq = len(r['quests'])
    if main:
        label = plain(r['label'], lang)
        desc = {EN: f"{title} is {L['mainQuest'][EN]} {label}, with {nq} quest{'s' if nq > 1 else ''}, added in Version {v}.",
                TW: f"{title}是{L['mainQuest'][TW]}{label}，共 {nq} 個任務，{v} 版加入。",
                CN: f"{title}是{L['mainQuest'][CN]}{label}，共 {nq} 个任务，{v} 版本加入。",
                JA: f"{title}は{L['mainQuest'][JA]}{label}で、任務は{nq}個、バージョン{v}で追加された。",
                KO: f"{josa(title, TOPIC)} {L['mainQuest'][KO]} {label}에 해당하며, 임무 {nq}개로 이루어져 있고 {v} 버전에 추가되었다."}[lang]
    else:
        tn = plain(r['type']['names'], lang)
        desc = {EN: f"{title} is one of the {tn}, with {nq} quest{'s' if nq > 1 else ''}, added in Version {v}.",
                TW: f"{title}是{tn}之一，共 {nq} 個任務，{v} 版加入。",
                CN: f"{title}是{tn}之一，共 {nq} 个任务，{v} 版本加入。",
                JA: f"{title}は{tn}の一つで、任務は{nq}個、バージョン{v}で追加された。",
                KO: f"{josa(title, TOPIC)} {tn} 중 하나로, 임무 {nq}개로 이루어져 있고 {v} 버전에 추가되었다."}[lang]
    gendered = any('male' in ln.get('text', {}) for ln in act_lines(r))
    player = {EN: 'Rover', TW: '漂泊者', CN: '漂泊者', JA: '漂泊者', KO: '방랑자'}[lang]
    caveat = {EN: f"The player names the Rover; the lines write the name as {player}" + ("; some lines differ for a female and a male Rover." if gendered else "."),
              TW: f"漂泊者的名字由玩家自訂，台詞中寫作「{player}」" + ("；部分台詞隨漂泊者的性別而不同。" if gendered else "。"),
              CN: f"漂泊者的名字由玩家自定，台词中写作「{player}」" + ("；部分台词随漂泊者的性别而不同。" if gendered else "。"),
              JA: f"漂泊者の名前はプレイヤーが決め、台詞では「{player}」と書く" + ("。一部の台詞は漂泊者の性別によって異なる。" if gendered else "。"),
              KO: f"방랑자의 이름은 플레이어가 정하며, 대사에서는 「{player}」로 쓴다" + (". 일부 대사는 방랑자의 성별에 따라 다르다." if gendered else ".")}[lang]
    # the speakers in the order of their first line, one per name in this language; of speakers
    # that share a name here, the one with a Resonator page, so every language links the same pages
    first = {}
    for ln in act_lines(r):
        sp = ln.get('speaker')
        if sp:
            name = plain(sp, lang)
            if name not in first or (not speaker_res(first[name]) and speaker_res(sp)):
                first[name] = sp
    speakers = list(first.values())
    parts = []
    qhead = [f"## {cell(plain(q['names'], lang))}" for q in r['quests']]
    ids = [h[2] for h in headings('\n\n'.join(qhead))]
    if main:
        rows = [[L['chapterName'][lang], cell(plain(r['chapter']['names'], lang))],
                [L['act'][lang], cell(label)]]
    else:
        chapter = cell(plain(r['chapter']['names'], lang))
        rows = [[SIDE_L['type'][lang], link(lang, cell(plain(r['type']['names'], lang)), section_path(r['type']['tree']))],
                [L['chapterName'][lang], link(lang, chapter, chapter_path(r['chapter']['id'])) if any(a['chapter']['id'] == r['chapter']['id'] for a in STORY) else chapter]]
    rows += [[L['quests'][lang], sep(lang).join(link(lang, cell(plain(q['names'], lang)), story_path(r), i) for q, i in zip(r['quests'], ids))],
             [L['speakers'][lang], sep(lang).join(speaker_cell(sp, lang) for sp in speakers)],
             [L['version'][lang], f"{link(lang, v, f'versions/{vslug(v)}')}{paren(r['release']['date'], lang)}"]]
    # no link across an act that is not written (PARTIAL_CHAPTERS): the two are not next to each other
    def beside(a, b):
        return a['chapter']['id'] == b['chapter']['id'] or b['chapter']['id'] not in PARTIAL_CHAPTERS
    if k > 0 and beside(seq[k - 1], r):
        p = seq[k - 1]
        rows.append([(L['prevAct'] if main else SIDE_L['prev'])[lang], link(lang, cell(plain(p['names'], lang)), story_path(p))])
    if k + 1 < len(seq) and beside(r, seq[k + 1]):
        n = seq[k + 1]
        rows.append([(L['nextAct'] if main else SIDE_L['next'])[lang], link(lang, cell(plain(n['names'], lang)), story_path(n))])
    parts.append(table([L['item'][lang], L['value'][lang]], rows))
    for q, h in zip(r['quests'], qhead):
        parts.append(h)
        last_tip = None
        for st in q['steps']:
            if 'tip' in st:
                t = tuple(plain(st['tip'], x) for x in LANGS)  # repeated in all languages: once
                if t != last_tip:
                    parts.append(f"### {cell(plain(st['tip'], lang))}")
                last_tip = t
            else:
                parts += dialogue(st['lines'], lang)
                last_tip = None
        if q['other']:
            parts.append(f"### {L['otherDialogue'][lang]}")
            for st in q['other']:
                parts += dialogue(st['lines'], lang)
    body = '\n\n'.join(parts)
    if main:
        all_titles = [plain(r['names'], x) for x in LANGS] + [f"{plain(r['label'], x)} {plain(r['names'], x)}" for x in LANGS]
    else:
        all_titles = [plain(r['names'], x) for x in LANGS] + notes_names(r)
    fm = {'title': title, 'description': desc, 'appliesTo': applies(lang, 'story'), 'caveat': caveat,
          'effectiveDate': r['release']['date'], 'aliases': aliases_of(all_titles, title),
          'sources': dedupe([version_source(v, lang)] + client_sources(lang))}
    write(lang, f'{story_path(r)}.md', fm, body)


CHAPTER_LABEL = {EN: r'^Chapter [IVXLC]+', TW: r'^第.+?章', CN: r'^第.+?章', JA: r'^第.+?章', KO: r'^제\d+장'}


def chapters():
    """The chapters in order, each with its acts."""
    return [(cid, [r for r in STORY if r['chapter']['id'] == cid]) for cid in sorted({r['chapter']['id'] for r in STORY})]


def chapter_label(acts, lang):
    """第一章, Chapter I: the chapter part of the first act label that has one."""
    for r in acts:
        m = re.match(CHAPTER_LABEL[lang], plain(r['label'], lang))
        if m:
            return m.group(0)
    raise SystemExit(f'no chapter label in the acts of chapter {acts[0]["chapter"]["id"]} ({lang})')


def vrange(vs, lang):
    a, b = vs[0], vs[-1]
    if a == b:
        return a
    return {EN: f'{a} to {b}', TW: f'{a} 至 {b}', CN: f'{a} 至 {b}', JA: f'{a}～{b}', KO: f'{a}~{b}'}[lang]


def story_caveat(lang):
    player = {EN: 'Rover', TW: '漂泊者', CN: '漂泊者', JA: '漂泊者', KO: '방랑자'}[lang]
    return {EN: f"The player names the Rover; the story's lines write the name as {player}.",
            TW: f"漂泊者的名字由玩家自訂，劇情台詞中寫作「{player}」。", CN: f"漂泊者的名字由玩家自定，剧情台词中写作「{player}」。",
            JA: f"漂泊者の名前はプレイヤーが決め、ストーリーの台詞では「{player}」と書く。",
            KO: f"방랑자의 이름은 플레이어가 정하며, 스토리 대사에서는 「{player}」로 쓴다."}[lang]


def chapter_path(cid):
    return f'story/chapter-{cid}'


# Chapters with an act the version's notes name that is not written (records/released.json does not date
# it): their pages give no number of acts. Chapter V: the notes of 4.0 name its Prologue without a title.
PARTIAL_CHAPTERS = {5}


def chapter_index(cid, acts, lang):
    name = plain(acts[0]['chapter']['names'], lang)
    label = chapter_label(acts, lang)
    vs = sorted({r['release']['version'] for r in acts}, key=vkey)
    n, vr = len(acts), vrange(vs, lang)
    desc = {EN: f"{name} is {L['mainQuest'][EN]} {label}, with {n} act{'s' if n > 1 else ''} added in Version{'s' if len(vs) > 1 else ''} {vr}.",
            TW: f"{name}是{L['mainQuest'][TW]}{label}，共 {n} 幕，{vr} 版推出。",
            CN: f"{name}是{L['mainQuest'][CN]}{label}，共 {n} 幕，{vr} 版本推出。",
            JA: f"{name}は{L['mainQuest'][JA]}{label}で、全{n}幕、バージョン{vr}で追加された。",
            KO: f"{josa(name, TOPIC)} {L['mainQuest'][KO]} {label}이며, {n}개의 막으로 이루어져 있고 {vr} 버전에 추가되었다."}[lang]
    if cid in PARTIAL_CHAPTERS:
        desc = {EN: f"{name} is {L['mainQuest'][EN]} {label}, added in Version {vr}.",
                TW: f"{name}是{L['mainQuest'][TW]}{label}，{vr} 版推出。",
                CN: f"{name}是{L['mainQuest'][CN]}{label}，{vr} 版本推出。",
                JA: f"{name}は{L['mainQuest'][JA]}{label}で、バージョン{vr}で追加された。",
                KO: f"{josa(name, TOPIC)} {L['mainQuest'][KO]} {label}으로, {vr} 버전에 추가되었다."}[lang]
    rows = [[cell(plain(r['label'], lang)), link(lang, cell(plain(r['names'], lang)), story_path(r)), str(len(r['quests'])), r['release']['version']] for r in acts]
    body = table([L['act'][lang], L['title'][lang], L['quests'][lang], L['version'][lang]], rows)
    fm = {'title': name, 'description': desc, 'appliesTo': applies(lang, 'story'), 'caveat': story_caveat(lang),
          'aliases': aliases_of([plain(acts[0]['chapter']['names'], x) for x in LANGS] + [f"{chapter_label(acts, x)} {plain(acts[0]['chapter']['names'], x)}" for x in LANGS], name),
          'sources': dedupe(version_sources([r['release']['version'] for r in acts], lang) + client_sources(lang))}
    write(lang, f'{chapter_path(cid)}/index.md', fm, body)


def section_index(t, lang):
    """The index of a story section beyond the main story (companion stories): its pages in order."""
    recs = SIDE[t]
    name = plain(recs[0]['type']['names'], lang)
    first = min((r['release']['version'] for r in recs), key=vkey)
    desc = {EN: f"{name} are story quests of Wuthering Waves, first added in Version {first}.",
            TW: f"{name}是{GAME[TW]}的劇情任務，{first} 版起推出。",
            CN: f"{name}是{GAME[CN]}的剧情任务，{first} 版本起推出。",
            JA: f"{name}は{GAME[JA]}のストーリー任務で、バージョン{first}から追加されている。",
            KO: f"{josa(name, TOPIC)} {GAME[KO]}의 스토리 임무로, {first} 버전부터 추가되었다."}[lang]
    rows = []
    for r in recs:
        chapter = cell(plain(r['chapter']['names'], lang))
        rows.append([link(lang, cell(plain(r['names'], lang)), story_path(r)),
                     link(lang, chapter, chapter_path(r['chapter']['id'])) if any(a['chapter']['id'] == r['chapter']['id'] for a in STORY) else chapter,
                     str(len(r['quests'])), link(lang, r['release']['version'], f"versions/{vslug(r['release']['version'])}")])
    body = table([L['title'][lang], L['chapterName'][lang], L['quests'][lang], L['version'][lang]], rows)
    fm = {'title': name, 'description': desc, 'appliesTo': applies(lang, 'story'), 'caveat': story_caveat(lang),
          'aliases': aliases_of([plain(recs[0]['type']['names'], x) for x in LANGS], name),
          'sources': dedupe(version_sources([r['release']['version'] for r in recs], lang) + client_sources(lang))}
    write(lang, f'{section_path(t)}/index.md', fm, body)


def story_index(lang):
    vs = sorted({r['release']['version'] for r in STORY}, key=vkey)
    desc = {EN: f"The Main Quests are the main story of Wuthering Waves, told in chapters and acts from Version {vs[0]} to {vs[-1]}.",
            TW: f"潮汐任務是{GAME[TW]}的主線劇情，分章與幕，於 {vs[0]} 至 {vs[-1]} 版推出。",
            CN: f"潮汐任务是{GAME[CN]}的主线剧情，分章与幕，于 {vs[0]} 至 {vs[-1]} 版本推出。",
            JA: f"潮汐任務は{GAME[JA]}のメインストーリーで、章と幕に分かれ、バージョン{vs[0]}～{vs[-1]}に追加された。",
            KO: f"조수 임무는 {GAME[KO]}의 메인 스토리로, 장과 막으로 나뉘며 {vs[0]}~{vs[-1]} 버전에 추가되었다."}[lang]
    rows = []
    for cid, acts in chapters():
        cvs = sorted({r['release']['version'] for r in acts}, key=vkey)
        rows.append([chapter_label(acts, lang), link(lang, cell(plain(acts[0]['chapter']['names'], lang)), chapter_path(cid)), '—' if cid in PARTIAL_CHAPTERS else str(len(acts)), vrange(cvs, lang),
                     sep(lang).join(cell(plain(r['names'], lang)) for r in acts)])
    body = table([L['chapterName'][lang], L['name'][lang], L['acts'][lang], L['versionsAdded'][lang], L['actTitles'][lang]], rows)
    # the other story sections, each with its pages, so that every page is one step from this one
    for t, recs in sorted(SIDE.items()):
        name = cell(plain(recs[0]['type']['names'], lang))
        svs = sorted({r['release']['version'] for r in recs}, key=vkey)
        body += f"\n\n## {name}\n\n" + table(
            [L['name'][lang], L['versionsAdded'][lang], SIDE_L['titles'][lang]],
            [[link(lang, name, section_path(t)), vrange(svs, lang), sep(lang).join(link(lang, cell(plain(r['names'], lang)), story_path(r)) for r in recs)]])
        vs = sorted(set(vs) | set(svs), key=vkey)
    fm = {'title': STORY_TITLE[lang], 'description': desc, 'appliesTo': applies(lang, 'story'), 'caveat': story_caveat(lang),
          'aliases': aliases_of([STORY_TITLE[x] for x in LANGS] + ['Main Story', 'Story', '主線劇情', '主线剧情', 'メインストーリー', '메인 스토리'], STORY_TITLE[lang]),
          'sources': dedupe(version_sources(vs, lang) + client_sources(lang))}
    write(lang, 'story/index.md', fm, body)


def main():
    counts = {}
    types = sorted({w['type']['id'] for w in WEAPONS})
    for lang in LANGS:
        for t in types:
            weapon_page(t, lang)
        weapons_index(lang)
        for c in COSTS:
            echo_page(c, lang)
        echoes_index(lang)
        main_stats_page(lang)
        sonatas_page(lang)
        for c in ENEMY_SLUG:
            enemy_page(c, lang)
        enemies_index(lang)
        for g in MAT_GROUPS:
            material_page(g, lang)
        materials_index(lang)
        combat_page(lang)
        for r in RES:
            resonator_page(r, lang)
            profile_page(r, lang)
        resonators_index(lang)
        for v in VBY:
            version_page(v, lang)
        versions_index(lang)
        for a in attributes():
            attribute_index(a, lang)
        for k, r in enumerate(STORY):
            act_page(r, k, lang)
        for t, recs in SIDE.items():
            for k, r in enumerate(recs):
                act_page(r, k, lang)
            section_index(t, lang)
        if STORY:
            story_index(lang)
            for cid, acts in chapters():
                chapter_index(cid, acts, lang)
    flush()
    remove_stale()
    write_json('resonator-order.json', [r['slug'] for r in RES])
    write_json('sidebar.json', {'versions': [vslug(v) for v in sorted(VBY, key=vkey, reverse=True)],
                                'weaponTypes': [WEAPON_SLUG[t] for t in types],
                                'echoPages': [f'cost-{c}' for c in COSTS] + ['main-stats'],
                                'enemyPages': [ENEMY_SLUG[c] for c in ENEMY_SLUG],
                                'materialPages': [g[0] for g in MAT_GROUPS],
                                'story': [x for cid, acts in chapters() for x in [chapter_path(cid)] + [story_path(r) for r in acts]]
                                + [section_path(t) for t in sorted(SIDE)]})
    for p in sorted(WRITTEN):
        rel = os.path.relpath(p, DOCS).split(os.sep)
        lang = rel[0] if rel[0] in FOLDER.values() and rel[0] else 'en'
        kind = rel[1 if lang != 'en' else 0] if len(rel) > 1 else rel[-1]
        rest = rel[1:] if lang != 'en' else rel
        kind = rest[0] if len(rest) > 1 else rest[0]
        if kind == 'resonators' and rest[-1] == 'profile.md':
            kind = 'resonators/profile'
        counts.setdefault(kind, {}).setdefault(lang, 0)
        counts[kind][lang] += 1
    for kind, by in sorted(counts.items()):
        print(f'{kind:22}', ' '.join(f'{k}={v}' for k, v in by.items()))
    print('pages written:', len(WRITTEN))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--verified-on', type=date.fromisoformat, help='date of a full recheck of the generated pages')
    VERIFIED_ON = parser.parse_args().verified_on
    main()
