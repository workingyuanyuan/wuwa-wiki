"""Write src/content/docs/<lang>/systems/{convene,servers-and-time}.md in five languages: python3 -I pipeline/write_systems.py .  (hand-written content kept in one script so the languages stay in step)."""
import sys
from pathlib import Path

D = Path(sys.argv[1]) / 'src' / 'content' / 'docs'
N = 'https://wutheringwaves.kurogames.com/{}/main/news/detail/{}'
en = lambda i: N.format('en', i)
tw = lambda i: N.format('zh-tw', i)
jp = lambda i: N.format('jp', i)
kr = lambda i: N.format('kr', i)
q = lambda x: '"' + x.replace('\\', '\\\\').replace('"', '\\"') + '"'


def write(path, fm, body):
	lines = ['---', f"title: {q(fm['title'])}", f"description: {q(fm['description'])}", f"appliesTo: {q(fm['appliesTo'])}",
		f"caveat: {q(fm['caveat'])}", 'lastVerified: 2026-12-08', 'aliases:'] + [f'  - {q(a)}' for a in fm['aliases']] + ['sources:']
	for t, u in fm['sources']:
		lines += [f'  - title: {q(t)}', f'    url: {u}']
	lines += ['---', '']
	path.parent.mkdir(parents=True, exist_ok=True)
	path.write_text('\n'.join(lines) + body.strip() + '\n', encoding='utf-8')


def table(head, rows):
	return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + ' --- |' * len(head)] + ['| ' + ' | '.join(r) + ' |' for r in rows])


CONVENE_ALIASES = {
	'en': ['Convene', 'Gacha', 'Banner', '喚取', '唤取', '集音', '튜닝'],
	'zh-tw': ['喚取', 'Convene', '抽卡', '卡池', '唤取', '集音', '튜닝'],
	'zh-cn': ['唤取', 'Convene', '抽卡', '卡池', '喚取', '集音', '튜닝'],
	'ja': ['集音', 'Convene', 'ガチャ', '喚取', '唤取', '튜닝'],
	'ko': ['튜닝', 'Convene', '뽑기', '喚取', '唤取', '集音'],
}
SERVER_ALIASES = {
	'en': ['Servers', 'Server time', 'Daily reset', '伺服器', '服务器', 'サーバー', '서버'],
	'zh-tw': ['伺服器與時間', 'Servers', '伺服器時間', '每日重置', '服务器', 'サーバー', '서버'],
	'zh-cn': ['服务器与时间', 'Servers', '服务器时间', '每日重置', '伺服器', 'サーバー', '서버'],
	'ja': ['サーバーと時間', 'Servers', 'サーバー時間', 'デイリーリセット', '伺服器', '服务器', '서버'],
	'ko': ['서버와 시간', 'Servers', '서버 시간', '일일 초기화', '伺服器', '服务器', 'サーバー'],
}

C = {
'en': dict(
	title='Convene', description='Convene is the banner draw for resonators and weapons; each banner guarantees a 5-star within 80 Convenes.',
	appliesTo='Wuthering Waves global service; rules of the Convene Details notice (2024-05-23) and the version 3.8 banners',
	caveat='Featured resonator banners give the featured 5-star only half the time; the 5-star after a miss is the featured one. Featured weapon banners always give the featured weapon.',
	sources=[('Convene Details', en(758)), ('[Version 3.8 Featured Resonator/Weapon Convene: Phase Ⅱ]', en(5830))],
	h_types='Banner types', head=['Banner', 'Currency', '5-star rate', 'Average with guarantee', '5-star guaranteed within', 'Which 5-star', 'Guarantee count'],
	rows=[
		['Featured Resonator Convene', 'Radiant Tide', '0.8%', '1.8%', '80 Convenes', '50% the featured resonator; after a miss, the next is', 'Shared by all featured resonator banners, carried over until a 5-star'],
		['Featured Weapon Convene', 'Forging Tide', '0.8%', '1.8%', '80 Convenes', 'Always the featured weapon', 'Shared by all featured weapon banners, carried over until a 5-star'],
		["Standard Resonator Convene", 'Lustrous Tide', '0.8%', '1.8%', '80 Convenes', 'Any 5-star of the pool', 'Its own'],
		["Standard Weapon Convene", 'Lustrous Tide', '0.8%', '1.8%', '80 Convenes', 'The target weapon you choose', 'Its own'],
		["Beginner's Choice Convene", 'Lustrous Tide', '0.8%', '1.8%', '80 Convenes (at most 80; closes after a 5-star)', 'The target you choose: Verina, Encore, Calcharo, Lingyang or Jianxin', 'Its own'],
		['Utterance of Marvels (new players)', 'Lustrous Tide', '0.8%', '2.4%', '50 Convenes (at most 50; closes after a 5-star)', 'Any 5-star resonator', 'Its own'],
	],
	h_four='Four-star and three-star', four=[
		['4-star resonator or weapon', '6.0% base, 12.0% on average with the guarantee (11.8% in Utterance of Marvels); at least one 4-star or higher every 10 Convenes'],
		['Featured 4-stars', 'In a featured banner, each 4-star is one of the three featured 4-stars half the time; after a miss the next 4-star is one of them, each equally likely'],
		['3-star weapon', '93.2%'],
	], four_head=['Item', 'Rule'],
	h_extra='Corals from duplicates', extra_head=['Obtained', 'Reward'], extra=[
		['5-star resonator, first time', '15 Afterglow Coral'],
		['5-star resonator, 2nd to 7th time', '1 Waveband of that resonator and 15 Afterglow Coral'],
		['5-star resonator, 8th time on', '40 Afterglow Coral'],
		['4-star resonator, first time', '3 Afterglow Coral'],
		['4-star resonator, 2nd to 7th time', '1 Waveband of that resonator and 3 Afterglow Coral'],
		['4-star resonator, 8th time on', '8 Afterglow Coral'],
		['5-star weapon (weapon banners)', '15 Afterglow Coral'],
		['4-star weapon', '3 Afterglow Coral'],
		['3-star weapon', '15 Oscillated Coral'],
		['A 5-star that is not the featured resonator', '30 Afterglow Coral more'],
	],
	h_store='Afterglow Coral store', store=[
		'Up to 2 Wavebands of each 5-star resonator can be bought with Afterglow Coral.',
		"While a featured resonator's banner runs, that resonator's Waveband is in the store, limited to 2, and leaves it when the banner ends.",
		'A featured 5-star resonator or weapon of a version 3.8 banner is not available by other means once its banner ends.',
	]),
'zh-tw': dict(
	title='喚取', description='喚取是抽取共鳴者與武器的卡池，每個卡池 80 次內必得 5 星。',
	appliesTo='《鳴潮》國際服；規則取自「喚取詳情」公告（2024-05-23）與 3.8 版卡池',
	caveat='角色活動喚取的 5 星只有一半機率是當期 5 星，歪了之後下一個 5 星必為當期；武器活動喚取的 5 星必為當期武器。',
	sources=[('喚取詳情', tw(764)), ('【3.8版本】[角色/武器活動喚取・第二期]', tw(5850))],
	h_types='卡池種類', head=['卡池', '消耗', '5 星機率', '含保底的綜合機率', '5 星保底', '哪個 5 星', '保底計數'],
	rows=[
		['角色活動喚取', '浮金波紋', '0.8%', '1.8%', '80 次', '50% 為當期共鳴者；未中時下一個必為當期', '所有角色活動喚取共用，延續到出 5 星為止'],
		['武器活動喚取', '鑄潮波紋', '0.8%', '1.8%', '80 次', '必為當期武器', '所有武器活動喚取共用，延續到出 5 星為止'],
		['角色常駐喚取', '喚聲渦紋', '0.8%', '1.8%', '80 次', '卡池中任一 5 星', '獨立計算'],
		['武器常駐喚取', '喚聲渦紋', '0.8%', '1.8%', '80 次', '自選的定向武器', '獨立計算'],
		['新手自選喚取', '喚聲渦紋', '0.8%', '1.8%', '80 次（最多 80 次；出 5 星後關閉）', '自選：維里奈、安可、卡卡羅、凌陽或鑒心', '獨立計算'],
		['萬象新聲（新手）', '喚聲渦紋', '0.8%', '2.4%', '50 次（最多 50 次；出 5 星後關閉）', '任一 5 星共鳴者', '獨立計算'],
	],
	h_four='4 星與 3 星', four=[
		['4 星共鳴者或武器', '基礎 6.0%，含保底綜合 12.0%（萬象新聲為 11.8%）；每 10 次至少 1 個 4 星以上'],
		['當期 4 星', '活動卡池中每個 4 星有一半機率是三個當期 4 星之一；未中時下一個 4 星必為其中之一，機率均等'],
		['3 星武器', '93.2%'],
	], four_head=['項目', '規則'],
	h_extra='重複取得的珊瑚', extra_head=['取得', '獎勵'], extra=[
		['5 星共鳴者，首次', '15 個餘波珊瑚'],
		['5 星共鳴者，第 2 至 7 次', '該共鳴者的回音頻段 1 個與 15 個餘波珊瑚'],
		['5 星共鳴者，第 8 次起', '40 個餘波珊瑚'],
		['4 星共鳴者，首次', '3 個餘波珊瑚'],
		['4 星共鳴者，第 2 至 7 次', '該共鳴者的回音頻段 1 個與 3 個餘波珊瑚'],
		['4 星共鳴者，第 8 次起', '8 個餘波珊瑚'],
		['5 星武器（武器卡池）', '15 個餘波珊瑚'],
		['4 星武器', '3 個餘波珊瑚'],
		['3 星武器', '15 個殘振珊瑚'],
		['5 星不是當期共鳴者時', '另得 30 個餘波珊瑚'],
	],
	h_store='餘波珊瑚商店', store=[
		'每名 5 星共鳴者的回音頻段最多可用餘波珊瑚兌換 2 個。',
		'當期共鳴者的卡池期間，其回音頻段同時在商店上架，限購 2 個，卡池結束時下架。',
		'3.8 版卡池的當期 5 星共鳴者與武器，卡池結束後無法以其他方式取得。',
	]),
'zh-cn': dict(
	title='唤取', description='唤取是抽取共鸣者与武器的卡池，每个卡池 80 次内必得 5 星。',
	appliesTo='《鸣潮》国际服；规则取自「唤取详情」公告（2024-05-23）与 3.8 版卡池',
	caveat='角色活动唤取的 5 星只有一半概率是当期 5 星，歪了之后下一个 5 星必为当期；武器活动唤取的 5 星必为当期武器。',
	sources=[('Convene Details', en(758)), ('[Version 3.8 Featured Resonator/Weapon Convene: Phase Ⅱ]', en(5830))],
	h_types='卡池种类', head=['卡池', '消耗', '5 星概率', '含保底的综合概率', '5 星保底', '哪个 5 星', '保底计数'],
	rows=[
		['角色活动唤取', '浮金波纹', '0.8%', '1.8%', '80 次', '50% 为当期共鸣者；未中时下一个必为当期', '所有角色活动唤取共用，延续到出 5 星为止'],
		['武器活动唤取', '铸潮波纹', '0.8%', '1.8%', '80 次', '必为当期武器', '所有武器活动唤取共用，延续到出 5 星为止'],
		['角色常驻唤取', '唤声涡纹', '0.8%', '1.8%', '80 次', '卡池中任一 5 星', '独立计算'],
		['武器常驻唤取', '唤声涡纹', '0.8%', '1.8%', '80 次', '自选的定向武器', '独立计算'],
		['新手自选唤取', '唤声涡纹', '0.8%', '1.8%', '80 次（最多 80 次；出 5 星后关闭）', '自选：维里奈、安可、卡卡罗、凌阳或鉴心', '独立计算'],
		['万象新声（新手）', '唤声涡纹', '0.8%', '2.4%', '50 次（最多 50 次；出 5 星后关闭）', '任一 5 星共鸣者', '独立计算'],
	],
	h_four='4 星与 3 星', four=[
		['4 星共鸣者或武器', '基础 6.0%，含保底综合 12.0%（万象新声为 11.8%）；每 10 次至少 1 个 4 星以上'],
		['当期 4 星', '活动卡池中每个 4 星有一半概率是三个当期 4 星之一；未中时下一个 4 星必为其中之一，概率均等'],
		['3 星武器', '93.2%'],
	], four_head=['项目', '规则'],
	h_extra='重复获得的珊瑚', extra_head=['获得', '奖励'], extra=[
		['5 星共鸣者，首次', '15 个余波珊瑚'],
		['5 星共鸣者，第 2 至 7 次', '该共鸣者的回音频段 1 个与 15 个余波珊瑚'],
		['5 星共鸣者，第 8 次起', '40 个余波珊瑚'],
		['4 星共鸣者，首次', '3 个余波珊瑚'],
		['4 星共鸣者，第 2 至 7 次', '该共鸣者的回音频段 1 个与 3 个余波珊瑚'],
		['4 星共鸣者，第 8 次起', '8 个余波珊瑚'],
		['5 星武器（武器卡池）', '15 个余波珊瑚'],
		['4 星武器', '3 个余波珊瑚'],
		['3 星武器', '15 个残振珊瑚'],
		['5 星不是当期共鸣者时', '另得 30 个余波珊瑚'],
	],
	h_store='余波珊瑚商店', store=[
		'每名 5 星共鸣者的回音频段最多可用余波珊瑚兑换 2 个。',
		'当期共鸣者的卡池期间，其回音频段同时在商店上架，限购 2 个，卡池结束时下架。',
		'3.8 版卡池的当期 5 星共鸣者与武器，卡池结束后无法以其他方式获得。',
	]),
'ja': dict(
	title='集音', description='集音は共鳴者と武器を引くガチャで、どの集音も 80 回以内に★5 が確定する。',
	appliesTo='『鳴潮』グローバル版。「集音詳細」のお知らせ（2024-05-23）とバージョン 3.8 の集音の規則',
	caveat='共鳴者集音（イベント）の★5 がピックアップ対象になるのは半分の確率で、外れた次の★5 は必ず対象になる。武器集音（イベント）の★5 は必ず対象武器になる。',
	sources=[('集音詳細', jp(762)), ('『鳴潮』Ver.3.8 共鳴者・武器集音（イベント）第二期', jp(5859))],
	h_types='集音の種類', head=['集音', '消費', '★5 の確率', '確定込みの平均', '★5 確定', 'どの★5 か', '確定カウント'],
	rows=[
		['共鳴者集音（イベント）', '金髓の波模様', '0.8%', '1.8%', '80 回以内', '50% で対象共鳴者、外れた次は必ず対象', '全ての共鳴者集音（イベント）で共通、★5 が出るまで引き継ぐ'],
		['武器集音（イベント）', '鍛潮の波模様', '0.8%', '1.8%', '80 回以内', '必ず対象武器', '全ての武器集音（イベント）で共通、★5 が出るまで引き継ぐ'],
		['共鳴者集音（恒常）', '唱喚の渦模様', '0.8%', '1.8%', '80 回以内', 'プールの★5 のいずれか', '独立'],
		['武器集音（恒常）', '唱喚の渦模様', '0.8%', '1.8%', '80 回以内', '選んだ対象武器', '独立'],
		['初心者応援セレクト集音', '唱喚の渦模様', '0.8%', '1.8%', '80 回以内（最大 80 回、★5 入手で終了）', '選択：ヴェリーナ、アンコ、カカロ、凌陽、鑑心', '独立'],
		['とある漂泊する音の始まり（初心者）', '唱喚の渦模様', '0.8%', '2.4%', '50 回以内（最大 50 回、★5 入手で終了）', '★5 共鳴者のいずれか', '独立'],
	],
	h_four='★4 と★3', four=[
		['★4 共鳴者または武器', '基本 6.0%、確定込みの平均 12.0%（とある漂泊する音の始まりは 11.8%）。10 回ごとに★4 以上が 1 つ以上'],
		['ピックアップ★4', 'イベント集音では★4 の半分が 3 体の対象★4 のいずれかになる。外れた次の★4 は必ずそのいずれかで、確率は均等'],
		['★3 武器', '93.2%'],
	], four_head=['項目', '規則'],
	h_extra='重複入手の珊瑚', extra_head=['入手', '報酬'], extra=[
		['★5 共鳴者、初回', '余波珊瑚 15 個'],
		['★5 共鳴者、2〜7 回目', 'その共鳴者の反響の周波帯 1 個と余波珊瑚 15 個'],
		['★5 共鳴者、8 回目以降', '余波珊瑚 40 個'],
		['★4 共鳴者、初回', '余波珊瑚 3 個'],
		['★4 共鳴者、2〜7 回目', 'その共鳴者の反響の周波帯 1 個と余波珊瑚 3 個'],
		['★4 共鳴者、8 回目以降', '余波珊瑚 8 個'],
		['★5 武器（武器集音）', '余波珊瑚 15 個'],
		['★4 武器', '余波珊瑚 3 個'],
		['★3 武器', '残振珊瑚 15 個'],
		['★5 が対象共鳴者でない場合', '余波珊瑚 30 個を追加'],
	],
	h_store='余波珊瑚ショップ', store=[
		'各★5 共鳴者の反響の周波帯は、余波珊瑚で最大 2 個まで交換できる。',
		'対象共鳴者の集音の期間中、その反響の周波帯がショップに並び（購入上限 2）、集音終了とともに外れる。',
		'バージョン 3.8 の集音の対象★5 共鳴者と武器は、集音終了後はほかの方法で入手できない。',
	]),
'ko': dict(
	title='튜닝', description='튜닝은 공명자와 무기를 뽑는 배너로, 어느 배너든 80회 안에 5성이 확정된다.',
	appliesTo='《명조:워더링 웨이브》 글로벌 서비스. 「튜닝 상세정보」 공지(2024-05-23)와 버전 3.8 배너의 규칙',
	caveat='캐릭터 이벤트 튜닝의 5성이 픽업 대상일 확률은 절반이며, 빗나간 다음 5성은 반드시 대상이다. 무기 이벤트 튜닝의 5성은 반드시 대상 무기다.',
	sources=[('튜닝 상세정보', kr(763)), ('[Version 3.8 Featured Resonator/Weapon Convene: Phase Ⅱ]', en(5830))],
	h_types='튜닝 종류', head=['튜닝', '소모', '5성 확률', '확정 포함 평균', '5성 확정', '어떤 5성', '확정 횟수'],
	rows=[
		['캐릭터 이벤트 튜닝', '금빛 파도의 무늬', '0.8%', '1.8%', '80회 이내', '50%로 대상 공명자, 빗나가면 다음은 반드시 대상', '모든 캐릭터 이벤트 튜닝이 공유, 5성이 나올 때까지 이어짐'],
		['무기 이벤트 튜닝', '울린 조수의 무늬', '0.8%', '1.8%', '80회 이내', '반드시 대상 무기', '모든 무기 이벤트 튜닝이 공유, 5성이 나올 때까지 이어짐'],
		['캐릭터 레귤러 튜닝', '회오리의 무늬', '0.8%', '1.8%', '80회 이내', '풀의 5성 중 하나', '별도'],
		['무기 레귤러 튜닝', '회오리의 무늬', '0.8%', '1.8%', '80회 이내', '직접 고른 대상 무기', '별도'],
		['초보자 자유 선택 튜닝', '회오리의 무늬', '0.8%', '1.8%', '80회 이내(최대 80회, 5성 획득 시 종료)', '선택: 벨리나, 앙코, 카카루, 능양, 감심', '별도'],
		['새로운 소리(초보자)', '회오리의 무늬', '0.8%', '2.4%', '50회 이내(최대 50회, 5성 획득 시 종료)', '5성 공명자 중 하나', '별도'],
	],
	h_four='4성과 3성', four=[
		['4성 공명자 또는 무기', '기본 6.0%, 확정 포함 평균 12.0%(새로운 소리는 11.8%). 10회마다 4성 이상 1개 이상'],
		['픽업 4성', '이벤트 튜닝에서 4성의 절반은 픽업 4성 3종 중 하나다. 빗나가면 다음 4성은 반드시 그중 하나이며 확률은 같다'],
		['3성 무기', '93.2%'],
	], four_head=['항목', '규칙'],
	h_extra='중복 획득 산호', extra_head=['획득', '보상'], extra=[
		['5성 공명자, 처음', '여파의 산호 15개'],
		['5성 공명자, 2~7번째', '그 공명자의 울림 주파수 대역 1개와 여파의 산호 15개'],
		['5성 공명자, 8번째부터', '여파의 산호 40개'],
		['4성 공명자, 처음', '여파의 산호 3개'],
		['4성 공명자, 2~7번째', '그 공명자의 울림 주파수 대역 1개와 여파의 산호 3개'],
		['4성 공명자, 8번째부터', '여파의 산호 8개'],
		['5성 무기(무기 튜닝)', '여파의 산호 15개'],
		['4성 무기', '여파의 산호 3개'],
		['3성 무기', '잔진의 산호 15개'],
		['5성이 대상 공명자가 아닐 때', '여파의 산호 30개 추가'],
	],
	h_store='여파의 산호 상점', store=[
		'5성 공명자마다 울림 주파수 대역을 여파의 산호로 최대 2개까지 교환할 수 있다.',
		'대상 공명자의 튜닝 기간에는 그 울림 주파수 대역이 상점에 올라오며(구매 한도 2), 튜닝이 끝나면 내려간다.',
		'버전 3.8 튜닝의 대상 5성 공명자와 무기는 튜닝이 끝난 뒤 다른 방법으로 얻을 수 없다.',
	]),
}

S = {
'en': dict(
	title='Servers and time', description='The global service has five servers: Asia, America, Europe, SEA and HMT; progress stays on one server.',
	appliesTo='Wuthering Waves global service, as of version 3.8',
	caveat='Version maintenance is one interval in UTC+8 on every server, while times marked server time follow each server\'s own clock.',
	sources=[('FAQ – PlayStation®5', en(1858)), ('FAQ – Xbox', en(5113)), ('Patch Notes for Wuthering Waves Version 3.7: Prism\'s Illusion, Heart\'s Illumination', en(5571)), ('Patch Notes for Version 3.1: For You Who Walk in Snow', en(4188)), ('Patch Notes for Version 3.8: Lilies in a Dying Dream', en(5783))],
	head=['Server', 'Region'], rows=[['Asia', 'East Asia'], ['America', 'North, Central and South America'], ['Europe', 'Europe, Africa and the Middle East'], ['SEA', 'South Asia, Southeast Asia and Oceania'], ['HMT', 'Hong Kong, Macau and Taiwan']],
	h_time='Times', time_head=['Time', 'Clock'], times=[
		['Version update maintenance', 'UTC+8, the same interval on every server (3.8: 2026-11-12 04:00 to 11:00)'],
		['Event start and end marked server time', "Each server's own clock"],
		['Daily refreshes of events', '04:00 server time'],
		['Weekly limits (Targeted Merge)', 'Mondays at 04:00 server time'],
	],
	h_prog='Progress across platforms', prog=[
		'Progress is shared across PC, Android, iOS, PlayStation 5 and Xbox on the same server, and is not shared between servers.',
		'On PlayStation 5 the server follows the region of the PSN account.',
	],
	link='Every version\'s maintenance window is on [the version list](/versions/).'),
'zh-tw': dict(
	title='伺服器與時間', description='國際服有 Asia、America、Europe、SEA、HMT 五個伺服器，進度只留在同一伺服器。',
	appliesTo='《鳴潮》國際服，3.8 版時',
	caveat='版本更新維護以 UTC+8 寫成，各伺服器同一時段；標為伺服器時間的時刻則依各伺服器自己的時鐘。',
	sources=[('常見問題FAQ - PlayStation®5', tw(1857)), ('常見問題FAQ - Xbox', tw(5112)), ('Patch Notes for Wuthering Waves Version 3.7: Prism\'s Illusion, Heart\'s Illumination', en(5571)), ('Patch Notes for Version 3.1: For You Who Walk in Snow', en(4188)), ('「舊夢凋零的百合」3.8版本內容說明', tw(5775))],
	head=['伺服器', '地區'], rows=[['Asia（亞服）', '東亞'], ['America（美服）', '北美、中美與南美'], ['Europe（歐服）', '歐洲、非洲與中東'], ['SEA（東南亞服）', '南亞、東南亞與大洋洲'], ['HMT（港澳台服）', '香港、澳門與台灣']],
	h_time='時間', time_head=['時刻', '時鐘'], times=[
		['版本更新維護', 'UTC+8，各伺服器同一時段（3.8：2026-11-12 04:00 至 11:00）'],
		['標為伺服器時間的活動開始與結束', '各伺服器自己的時鐘'],
		['活動的每日刷新', '伺服器時間 04:00'],
		['每週上限（定向融合）', '每週一伺服器時間 04:00'],
	],
	h_prog='跨平台進度', prog=[
		'同一伺服器內，PC、Android、iOS、PlayStation 5 與 Xbox 共用進度；不同伺服器之間不共用。',
		'PlayStation 5 版的伺服器依 PSN 帳號所在地區決定。',
	],
	link='各版本的維護時段見[版本列表](/zh-tw/versions/)。'),
'zh-cn': dict(
	title='服务器与时间', description='国际服有 Asia、America、Europe、SEA、HMT 五个服务器，进度只留在同一服务器。',
	appliesTo='《鸣潮》国际服，3.8 版时',
	caveat='版本更新维护以 UTC+8 写成，各服务器同一时段；标为服务器时间的时刻则依各服务器自己的时钟。',
	sources=[('FAQ – PlayStation®5', en(1858)), ('FAQ – Xbox', en(5113)), ('Patch Notes for Wuthering Waves Version 3.7: Prism\'s Illusion, Heart\'s Illumination', en(5571)), ('Patch Notes for Version 3.1: For You Who Walk in Snow', en(4188)), ('Patch Notes for Version 3.8: Lilies in a Dying Dream', en(5783))],
	head=['服务器', '地区'], rows=[['Asia（亚服）', '东亚'], ['America（美服）', '北美、中美与南美'], ['Europe（欧服）', '欧洲、非洲与中东'], ['SEA（东南亚服）', '南亚、东南亚与大洋洲'], ['HMT（港澳台服）', '香港、澳门与台湾']],
	h_time='时间', time_head=['时刻', '时钟'], times=[
		['版本更新维护', 'UTC+8，各服务器同一时段（3.8：2026-11-12 04:00 至 11:00）'],
		['标为服务器时间的活动开始与结束', '各服务器自己的时钟'],
		['活动的每日刷新', '服务器时间 04:00'],
		['每周上限（定向融合）', '每周一服务器时间 04:00'],
	],
	h_prog='跨平台进度', prog=[
		'同一服务器内，PC、Android、iOS、PlayStation 5 与 Xbox 共用进度；不同服务器之间不共用。',
		'PlayStation 5 版的服务器依 PSN 账号所在地区决定。',
	],
	link='各版本的维护时段见[版本列表](/zh-cn/versions/)。'),
'ja': dict(
	title='サーバーと時間', description='グローバル版には Asia、America、Europe、SEA、HMT の 5 サーバーがあり、進行状況はサーバーごとに別である。',
	appliesTo='『鳴潮』グローバル版、バージョン 3.8 時点',
	caveat='バージョンアップのメンテナンスは UTC+8 で書かれ全サーバー同じ時間帯だが、サーバー時間とある時刻は各サーバーの時計に従う。',
	sources=[('よくあるご質問（FAQ） - PlayStation®5', jp(1859)), ('よくあるご質問（FAQ） - Xbox', jp(5114)), ('Patch Notes for Wuthering Waves Version 3.7: Prism\'s Illusion, Heart\'s Illumination', en(5571)), ('Patch Notes for Version 3.1: For You Who Walk in Snow', en(4188)), ('Ver.3.8「旧夢で朽ちゆく小百合花」 コンテンツ紹介', jp(5785))],
	head=['サーバー', '地域'], rows=[['Asia', '東アジア'], ['America', '北米、中米、南米'], ['Europe', 'ヨーロッパ、アフリカ、中東'], ['SEA', '南アジア、東南アジア、オセアニア'], ['HMT', '香港、マカオ、台湾']],
	h_time='時間', time_head=['時刻', '時計'], times=[
		['バージョンアップのメンテナンス', 'UTC+8、全サーバー同じ時間帯（3.8：2026-11-12 04:00〜11:00）'],
		['サーバー時間とあるイベントの開始と終了', '各サーバーの時計'],
		['イベントの毎日の更新', 'サーバー時間 04:00'],
		['週ごとの上限（指向性融合）', '毎週月曜サーバー時間 04:00'],
	],
	h_prog='機種をまたぐ進行状況', prog=[
		'同じサーバーなら PC、Android、iOS、PlayStation 5、Xbox で進行状況を共有し、サーバー間では共有しない。',
		'PlayStation 5 版のサーバーは PSN アカウントの地域で決まる。',
	],
	link='各バージョンのメンテナンス時間は[バージョン一覧](/ja/versions/)にある。'),
'ko': dict(
	title='서버와 시간', description='글로벌 서비스에는 Asia, America, Europe, SEA, HMT 다섯 서버가 있고 진행 상황은 서버마다 따로다.',
	appliesTo='《명조:워더링 웨이브》 글로벌 서비스, 버전 3.8 기준',
	caveat='버전 업데이트 점검은 UTC+8로 적혀 있고 모든 서버에서 같은 시간대지만, 서버 시간으로 표시된 시각은 각 서버의 시계를 따른다.',
	sources=[('FAQ - PlayStation®5', kr(1860)), ('FAQ – Xbox', en(5113)), ('Patch Notes for Wuthering Waves Version 3.7: Prism\'s Illusion, Heart\'s Illumination', en(5571)), ('Patch Notes for Version 3.1: For You Who Walk in Snow', en(4188)), ('「아득한 꿈속, 잔잔히 스러진 백합」 3.8 버전 업데이트 내용 안내', kr(5784))],
	head=['서버', '지역'], rows=[['Asia', '동아시아'], ['America', '북미, 중미, 남미'], ['Europe', '유럽, 아프리카, 중동'], ['SEA', '남아시아, 동남아시아, 오세아니아'], ['HMT', '홍콩, 마카오, 대만']],
	h_time='시간', time_head=['시각', '시계'], times=[
		['버전 업데이트 점검', 'UTC+8, 모든 서버에서 같은 시간대(3.8: 2026-11-12 04:00~11:00)'],
		['서버 시간으로 표시된 이벤트 시작과 종료', '각 서버의 시계'],
		['이벤트의 일일 갱신', '서버 시간 04:00'],
		['주간 한도(지정 융합)', '매주 월요일 서버 시간 04:00'],
	],
	h_prog='플랫폼 간 진행 상황', prog=[
		'같은 서버라면 PC, Android, iOS, PlayStation 5, Xbox가 진행 상황을 공유하며, 서버 간에는 공유하지 않는다.',
		'PlayStation 5 버전의 서버는 PSN 계정 지역에 따라 정해진다.',
	],
	link='버전별 점검 시간은 [버전 목록](/ko/versions/)에 있다.'),
}

NOTES38 = {'en': 5761, 'zh-tw': 5759, 'ja': 5760, 'ko': 5762}
PRE = {'en': '', 'zh-tw': 'zh-tw/', 'zh-cn': 'zh-cn/', 'ja': 'ja/', 'ko': 'ko/'}


def same_set(pages, aliases):
	"""Every language lists the same sources (all editions, in language order) and carries the same
	set of names, title included, as the root AGENTS.md (Languages) requires."""
	srcs, names = [], []
	for lang in PRE:
		for t, u in pages[lang]['sources']:
			if u and not u.endswith('/None') and u not in [x for _, x in srcs]:
				srcs.append((t, u))
		for n in [pages[lang]['title']] + aliases[lang]:
			if n not in names:
				names.append(n)
	return {lang: dict(c, sources=srcs, aliases=[n for n in names if n != c['title']]) for lang, c in pages.items()}


def main():
	for lang, c in same_set(C, CONVENE_ALIASES).items():
		body = [f"## {c['h_types']}", table(c['head'], c['rows']), f"## {c['h_four']}", table(c['four_head'], c['four']),
			f"## {c['h_extra']}", table(c['extra_head'], c['extra']), f"## {c['h_store']}", '\n'.join('- ' + x for x in c['store'])]
		write(D / PRE[lang] / 'systems' / 'convene.md', c, '\n\n'.join(body))
	for lang, c in same_set(S, SERVER_ALIASES).items():
		body = [table(c['head'], c['rows']), f"## {c['h_time']}", table(c['time_head'], c['times']), c['link'],
			f"## {c['h_prog']}", '\n'.join('- ' + x for x in c['prog'])]
		write(D / PRE[lang] / 'systems' / 'servers-and-time.md', c, '\n\n'.join(body))

main()
