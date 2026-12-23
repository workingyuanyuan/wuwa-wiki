"""The text of systems/controls in five languages, and its body (controls.py writes the page).

Keys come from records/controls.json through the Keys object (`k.pc`, `k.pad`); a {name} in a text below is
filled with one of them. Terms are the client's own (the tutorials GuideTutorialPage_1000002 to _1000013,
_301401, _31009, _31011, _3101102, _36041 and _3604102; the key hints GuideTips_* and GuideFocusNew_083).
"""

RAW = 'https://github.com/Arikatsu/WutheringWaves_Data/blob/{commit}/BinData/'
DATA = 'Arikatsu/WutheringWaves_Data, '
GAME8_PARRY = 'https://game8.co/games/Wuthering-Waves/archives/455880'
GAMEWITH = 'https://gamewith.net/wutheringwaves/45397'
PGG_SWAP = 'https://progameguides.com/wuthering-waves/what-is-swap-canceling-in-wuthering-waves-and-which-resonators-can-do-it/'
DESTRUCTOID = 'https://www.destructoid.com/how-to-swap-cancel-in-wuthering-waves/'
ZHEZHI = 'https://www.bilibili.com/video/BV1ey411i7bw/'
DENIA = 'https://www.bilibili.com/video/BV1KiLS6dEYM/'
SOURCES = [
	{'title': DATA + 'default keys (input_settings/actionmapping), client {version}', 'url': RAW + 'input_settings/actionmapping.json'},
	{'title': DATA + 'keys of movement and camera (input_settings/axismapping), client {version}', 'url': RAW + 'input_settings/axismapping.json'},
	{'title': DATA + 'two-button controller keys (input_settings/combinationaction), client {version}', 'url': RAW + 'input_settings/combinationaction.json'},
	{'title': DATA + "the settings screen's key list (menu/keysetting), client {version}", 'url': RAW + 'menu/keysetting.json'},
	{'title': DATA + 'cooldown of switching (common_param/commonparam), client {version}', 'url': RAW + 'common_param/commonparam.json'},
	{'title': DATA + 'tutorial, key hint and skill text (Textmaps), client {version}', 'url': 'https://github.com/Arikatsu/WutheringWaves_Data/tree/{commit}/Textmaps'},
	{'title': DATA + 'default keys of client 1.0.0 (1.0.16, input_settings)', 'url': 'https://github.com/Arikatsu/WutheringWaves_Data/tree/0492638f3bc5e10166b0fe237b521b0b6d2f5646/BinData/input_settings'},
	{'title': DATA + 'default keys of client 1.1.0 (1.1.7, input_settings)', 'url': 'https://github.com/Arikatsu/WutheringWaves_Data/tree/884631955cf492d5d0cffb5dd5c782ae0da3cdaa/BinData/input_settings'},
	{'title': DATA + 'default keys of client 1.2.0 (1.2.6, input_settings)', 'url': 'https://github.com/Arikatsu/WutheringWaves_Data/tree/14c8bf1a9f8cbe2415d6fb5ebeea9aa56c34e53f/BinData/input_settings'},
	{'title': 'Game8, List of Controls (read 2026-12-23)', 'url': 'https://game8.co/games/Wuthering-Waves/archives/455867'},
	{'title': 'Pro Game Guides, All keybinds and controller inputs (2024-05-23)', 'url': 'https://progameguides.com/wuthering-waves/wuthering-waves-controls-all-keybinds-and-controller-inputs/'},
	{'title': 'Game8, How to Parry (read 2026-12-23)', 'url': GAME8_PARRY},
	{'title': 'GameWith, How to Parry (read 2026-12-23)', 'url': GAMEWITH},
	{'title': 'Pro Game Guides, What is Swap Canceling (2024-06-05)', 'url': PGG_SWAP},
	{'title': 'Destructoid, How to swap cancel (2024-06-03)', 'url': DESTRUCTOID},
	{'title': '【鸣潮】折枝强度解析+养成作业 声骸词条/共鸣链/武器分析 (Bilibili, 叫我棉被, 2024-08-15)', 'url': ZHEZHI},
	{'title': '【鸣潮】强度爆炸？最容易听懂的珂莱塔攻略！ (Bilibili, 梦轩dada, 2025-01-02)', 'url': 'https://www.bilibili.com/video/BV1ra6ZYBENU/'},
	{'title': '【鸣潮】带聚怪的散华？洛可可值不值得抽？ (Bilibili, 梦轩dada, 2025-01-23)', 'url': 'https://www.bilibili.com/video/BV1wdfYYDEgb/'},
	{'title': '【鸣潮】卡卡罗吟霖队详细讲解+进阶技巧+养成作业！ (Bilibili, 金铃子攻略组, 2024-07-07)', 'url': 'https://www.bilibili.com/video/BV1vT421k7kd/'},
	{'title': '【鸣潮】达妮娅攻略！ (Bilibili, 叫我棉被, 2026-05-21)', 'url': DENIA},
]
NOTES = [('ring', GAME8_PARRY), ('attacks', GAMEWITH), ('safe', DESTRUCTOID), ('lib', PGG_SWAP), ('denia', DENIA), ('z', ZHEZHI)]

# Resonators whose skill texts (records/resonators/) state each input, in the Resonator list's order.
INPUTS = {
	'holdE': ['chixia', 'jianxin', 'zani', 'lupa', 'qiuyuan', 'lucilla'],
	'holdEState': ['yuanwu', 'phoebe', 'lynae', 'sigrika', 'hiyuki', 'rover-electro'],
	'keepE': ['chisa'],
	'keepEState': ['suoming'],
	'againE': ['encore', 'calcharo', 'yinlin', 'carlotta', 'phoebe', 'cartethyia', 'lupa'],
	'afterA': ['danjin', 'aemeath', 'yangyang-xuanling', 'rover-electro'],
	'holdR': ['phrolova', 'augusta', 'hiyuki', 'rebecca', 'anna'],
	'againR': ['ciaccona', 'cartethyia', 'phrolova', 'hsin', 'lily'],
	'tapDodge': ['galbrena', 'chisa', 'hiyuki', 'rover-electro', 'suisui', 'qingxiao'],
	'dodgeAttack': ['rebecca', 'jingran'],
	'holdDodge': ['chisa'],
	'jump': ['changli', 'camellya', 'cantarella', 'cartethyia', 'augusta', 'iuno', 'lynae', 'luuk-herssen', 'qingxiao', 'hsin', 'lucielle'],
	'noEnergy': ['phrolova', 'lucilla'],
	'denia': ['denia'],
}

TEXT = {
'en': dict(
	title='Controls', aliases=['Keybinds', 'Default keys', 'Key bindings', 'Controller layout', 'Hotkeys'],
	description='PC defaults: E Resonance Skill, R Resonance Liberation, Q Echo Skill, left click attack, right click dodge.',
	appliesTo='Wuthering Waves global service, client {v} (resources {r}); PC keyboard and mouse, PlayStation and Xbox controllers',
	caveat='The keys are defaults that players can change. On a French keyboard layout the Echo Skill is A, moving forward is Z and moving left is Q.',
	pc='PC keyboard and mouse', ps='PlayStation', xbox='Xbox', action='Action',
	h_combat='Combat keys',
	basic='Basic Attack', heavy='Heavy Attack', midair='Mid-air Attack', in_air='{k} in the air',
	skill='Resonance Skill ("skill")', lib='Resonance Liberation ("ultimate", "ult")', echo='Echo Skill ("Echo")', dodge='Dodge', jump='Jump',
	sw123='Switch to Resonator 1, 2, 3', sw4='Switch to Resonator 4', lock='Lock on to an enemy', unlock='Release the lock', aim='Aim Mode (Pistol users)', f='Tune Break, Finishing Attack',
	combat_notes=[
		'The numbers are the places in the team. A fourth place exists only while a trial Resonator joins for a quest or a mode.',
		'In versions 1.0 and 1.1 two controller buttons were the other way round: Echo Skill on LB + X (L1 + □) and Aim Mode on LT (L2). Version 1.2 swapped them; some guide sites give the older layout.',
	],
	h_when='When each skill can be used', when_head=['Skill', 'Condition', 'Key (PC)'],
	when=[
		('Resonance Skill', 'Off cooldown', '{skill}'),
		('Resonance Liberation', 'Off cooldown, with full Resonance Energy, which comes from damaging and defeating enemies. {noEnergy} use no Resonance Energy: Phrolova needs the Resolving Chord state, Lucilla all 3 Photos', '{liberation}'),
		('Echo Skill', 'Off cooldown; it is the skill of the Echo in the main slot', '{echo}'),
		('Outro Skill and Intro Skill', "Full Concerto Energy on the Resonator on the field, which comes from dealing damage and from successful Dodges; the other Resonators' icons glow", '{one}, {two} or {three}'),
	],
	h_switch='When to switch', switch=[
		"With full Concerto Energy, the key of any teammate makes the Resonator on the field leave with the Outro Skill, which spends all the Concerto Energy, and the teammate enter with the Intro Skill.",
		'Depending on the Resonator who leaves, an Outro Skill can strengthen the next one to enter, strengthen the whole team or deal damage.',
		'[Unison](/systems/combat/#unison) has the same effect as full Concerto Energy, and is spent first when both are there.',
		'Switching has a cooldown of {cd} second.',
	],
	h_cues='Dodge, Counterattack and other cues', cue_head=['On screen', 'Key (PC)', 'When', 'Result'],
	cues=[
		('An enemy attack is about to hit', '{dodge}', 'Just before the hit', 'A successful Dodge: no damage, and Concerto Energy'),
		('A Dodge has just succeeded', '{attack}', 'Shortly after it', 'Dodge Counter'),
		('Weakness Halo: a yellow ring around the enemy', '{attack}; {skill_l} and an Intro Skill work too[^attacks]', 'The attack has to land as the rings overlap, so the key comes a little earlier[^ring]', "Counterattack: the enemy's attack stops and it loses much Vibration Strength"),
		('Red ring: the enemy uses a Special Skill', '{echo}, with an Echo whose skill hits or blocks it', 'While the attack comes', "Counter Skill: the enemy's attack stops"),
		('Red ring: the enemy uses a Special Skill', '{dodge}', 'Just before the hit', 'A successful Dodge puts the enemy in the Mistune state at once'),
		('A button prompt after hitting or dodging an enemy in the Mistune state', '{interact}', 'While the prompt shows', '[Tune Break](/systems/combat/#tune-break)'),
		('The enemy is Immobilized: its Vibration Strength is used up', '{interact}', 'Beside the enemy; only some enemies', 'Finishing Attack: heavy damage, and the enemy recovers'),
	],
	h_inputs='Tap, hold and press again', input_head=['Input (PC)', 'Resonators', 'Effect'],
	inputs=[
		('{attack} repeatedly', 'All', 'The stages of the Basic Attack, one per press'),
		('{hold_skill}', 'holdE', 'Another move than a tap'),
		('{hold_skill}', 'holdEState', 'Another move than a tap, only with a full Forte gauge or in a special state'),
		('{hold_skill}', 'keepE', 'The skill goes on attacking while the key is held'),
		('{hold_skill}', 'keepEState', 'The attack goes on while the key is held, only shortly after the Resonance Skill cast with a full Forte gauge'),
		('{skill} again shortly after', 'againE', 'The next stage of the Resonance Skill'),
		('{skill} shortly after a Basic Attack', 'afterA', 'A follow-up that differs from the plain Resonance Skill: for Danjin and Aemeath from the 2nd stage of the Basic Attack, for Rover: Electro only in Apex Resonance'),
		('{hold_lib}', 'holdR', 'Another effect than a tap, in a special state'),
		('{liberation} again while its state lasts', 'againR', 'Ends the state early or changes the form'),
		('{dodge} during an attack or in the air', 'tapDodge', 'A special move in place of the Dodge'),
		('{dodge}', 'dodgeAttack', 'A Dodge that also attacks; for Jingran only on the ground in combat, while moving forward'),
		('{hold_dodge}', 'holdDodge', 'After a successful Dodge, a second kind of Dodge Counter; during Lifethread - Glide, a glide'),
		('{jump}', 'jump', 'An attack in place of a jump, in a special state or in the air'),
	],
	h_move='Movement and exploration',
	move='Move', look='Look around', zoom='Camera distance', walk='Walk or run', sprint='Sprint', climb='Climb', walldash='Wall Dash', drop='Let go of a wall', glide='Glide', airdodge='Mid-air Dodge',
	interact='Interact: talk, pick up, absorb an Echo, activate a Resonance Beacon', utility='Use the Utility (grapple and others)', wheel='Choose a Utility',
	mouse='Mouse', mwheel='Mouse wheel', ls='Left stick', rs='Right stick', both='Hold {a} and {b}', stickand='Left stick and {b}', wall='{k} against a wall', stickwall='Left stick towards the wall', pick='{k}, point at it, release',
	move_notes=['A Wall Dash uses up STA and ends when it runs out. Heavy Attacks and Mid-air Attacks of most Resonators cost STA too.', 'An activated Resonance Beacon is a fast travel point on the map.'],
	h_bike='Expedition Motorbike', callbike='Call it', callcell='{k}, with the Motorbike Utility selected', bikelabels=dict(accelerate='Accelerate', brake='Brake, reverse', steer='Steer', drift='Drift', bounce='Bounce Jump', boost='Boost', dismount='Dismount', attack='Dismount Attack', wheelie='Lift the front wheel in the air', pov='Switch the point of view'),
	h_menu='Menus', menu='Menu', menu_notes=['On a controller, {holding_wheel} opens the wheel, and {page} turns to its menus, such as Resonators, Backpack, Quests, Convene and the Guidebook.', 'The Quick Access Wheel can be filled with other menus.'],
	confirm='Confirm', cancel='Cancel, close',
	h_change='Changing the keys', change=[
		'The keys are in the {terminal} menu under {settings}, {tab}, in the parts "{combat}" and "{shortcuts}". Some scenes do not allow a change.',
		'On PC only {esc} (Terminal) and {alt} (Show Cursor) are fixed. The lock has an entry of its own, "{lockmode}", which can make a second tap release it instead of a hold.',
		'On a controller the left stick, the modifier button {mod}, letting go of a wall (always the attack button), tracking a quest, chat, the Terminal and the camera reset on the right stick are fixed.',
	],
	layout_head=['Keyboard layout', 'Keys that differ'], french='French', thai='Thai',
	layouts=[('Echo Skill', 'echo'), ('forward', 'forward'), ('left', 'left'), ('Resonators 1 to 4', ('one', 'two', 'three', 'four')), ('Map', 'map')], thai_rows=[('Resonators 2 and 3', ('two', 'three'))],
	h_abbr='Abbreviations in guides', abbr_head=['Written', 'Meaning', 'Keys (PC)'],
	abbr=[
		('A', 'Basic Attack', '{attack}'),
		('3A, 4A', '3 or 4 Basic Attacks in a row', '{attack}, 3 or 4 times'),
		('A3, A5', 'The 3rd or 5th stage of the Basic Attack', '{attack}'),
		('Z', 'Heavy Attack[^z]', '{hold_attack}'),
		('E, skill', 'Resonance Skill', '{skill}'),
		('E1, E2, E3', 'The 1st, 2nd and 3rd stage of a Resonance Skill with several', '{skill} each time'),
		('Q, Echo', 'Echo Skill', '{echo}'),
		('R, ult, Liberation', 'Resonance Liberation', '{liberation}'),
		('EQR', 'Resonance Skill, Echo Skill, Resonance Liberation', '{skill}, {echo}, {liberation}'),
		('Jump attack', 'Jump, then a Mid-air Attack', '{jump}, {attack_l}'),
		('Intro', 'Enter with the Intro Skill', 'Number key while the icons glow'),
		('Swap', 'Switch to the Resonator named', 'Number key'),
		('Pre-input', "Hold or press the next move's key before the present one ends", "The next move's key"),
		('Swap cancel, quick swap (合軸)', 'Switch before the move ends', "The move's key, then at once a number key"),
	],
	h_swap='Swap cancel', swap=[
		'A Resonator switched out in the middle of an attack finishes it on the field while the next one already acts.',
		'The one who leaves cannot be hit during that attack.[^safe]',
		'Switching like this is not possible during the animation of a Resonance Liberation.[^lib]',
		'Some attacks do stop: {denia}, switched out in mid-air, vanishes at once.[^denia]',
	]),
'zh-tw': dict(
	title='操作方法', aliases=['按鍵', '鍵位', '預設按鍵', '快捷鍵', '手把按鍵'],
	description='PC 的預設按鍵是 E 共鳴技能、R 共鳴解放、Q 聲骸技能，滑鼠左鍵攻擊、右鍵閃避。',
	appliesTo='《鳴潮》國際服，用戶端 {v}（資源 {r}）；PC 鍵盤滑鼠、PlayStation 與 Xbox 手把',
	caveat='按鍵都是預設值，玩家可以更改。法文鍵盤配置的聲骸技能是 A、向前是 Z、向左是 Q。',
	pc='PC 鍵盤滑鼠', ps='PlayStation', xbox='Xbox', action='動作',
	h_combat='戰鬥按鍵',
	basic='普攻', heavy='重擊', midair='空中攻擊', in_air='在空中按{k}',
	skill='共鳴技能（簡稱「技能」）', lib='共鳴解放（簡稱「大招」）', echo='聲骸技能（簡稱「聲骸」）', dodge='閃避', jump='跳躍',
	sw123='切換隊員 1、2、3', sw4='切換隊員 4', lock='鎖定敵人', unlock='解除鎖定', aim='瞄準模式（使用佩槍的共鳴者）', f='諧度破壞、處決技',
	combat_notes=[
		'數字是隊伍中的位置。第 4 個位置只在任務或玩法中有試用共鳴者臨時加入時才有。',
		'1.0 與 1.1 版的手把有兩個鍵相反：聲骸技能是 LB + X（L1 + □），瞄準模式是 LT（L2）。1.2 版將兩者對調；有些攻略網站寫的是舊配置。',
	],
	h_when='技能什麼時候能用', when_head=['技能', '條件', '按鍵（PC）'],
	when=[
		('共鳴技能', '冷卻結束', '{skill}'),
		('共鳴解放', '冷卻結束，而且共鳴能量全滿；對敵人造成傷害或擊倒敵人可獲得共鳴能量。{noEnergy}不用共鳴能量：弗洛洛需要【定音】狀態，洛瑟菈需要全部 3 張【照片】', '{liberation}'),
		('聲骸技能', '冷卻結束；放出的是首位聲骸的技能', '{echo}'),
		('延奏技能與變奏技能', '場上共鳴者的協奏能量全滿，造成傷害與成功閃避都會累積；全滿時其他共鳴者的頭像會亮起', '{one}、{two} 或 {three}'),
	],
	h_switch='什麼時候換人', switch=[
		'協奏能量全滿時按任一隊友的數字鍵，場上的共鳴者以延奏技能離場並用掉全部協奏能量，隊友以變奏技能入場。',
		'延奏技能的效果依離場的共鳴者而定，可以是強化下一個登場的角色、強化全隊或造成傷害。',
		'[同奏](/zh-tw/systems/combat/#同奏)與協奏能量全滿的效果相同；兩者都有時先消耗同奏。',
		'切換角色有 {cd} 秒冷卻。',
	],
	h_cues='閃避、逆勢回擊與其他提示', cue_head=['畫面', '按鍵（PC）', '時機', '結果'],
	cues=[
		('敵人的攻擊即將命中', '{dodge}', '命中前的瞬間', '成功閃避：不受傷害，並獲得協奏能量'),
		('剛成功閃避', '{attack}', '之後的一小段時間內', '閃避反擊'),
		('破綻光圈：敵人周圍出現黃色光圈', '{attack}；{skill_l} 與變奏技能也可以[^attacks]', '攻擊要在光圈重疊時命中，所以要稍微提早按[^ring]', '逆勢回擊：中斷敵人的攻擊，大幅削減共振度'),
		('紅色光圈：敵人使用特殊技', '{echo}，首位聲骸的技能要能命中或擋下它', '敵人出招期間', '對策技：中斷敵人的攻擊'),
		('紅色光圈：敵人使用特殊技', '{dodge}', '命中前的瞬間', '成功閃避會使敵人立刻進入失諧狀態'),
		('攻擊或閃避失諧狀態的敵人後彈出按鈕', '{interact}', '按鈕顯示期間', '[諧度破壞](/zh-tw/systems/combat/#諧度破壞)'),
		('敵人癱瘓：共振度歸零', '{interact}', '靠近敵人時；只有部分敵人可以', '處決技：造成大量傷害，敵人隨即脫離癱瘓'),
	],
	h_inputs='點按、長按與再按一次', input_head=['按法（PC）', '共鳴者', '效果'],
	inputs=[
		('連續點按{attack}', '全部', '普攻連段，每按一次打一段'),
		('{hold_skill}', 'holdE', '與點按不同的招式'),
		('{hold_skill}', 'holdEState', '與點按不同的招式，只在共鳴回路的能量充滿或處於特殊狀態時'),
		('{hold_skill}', 'keepE', '按住期間持續攻擊'),
		('{hold_skill}', 'keepEState', '按住期間持續攻擊，只在共鳴回路的能量充滿時施放共鳴技能後的一小段時間內'),
		('短時間內再按 {skill}', 'againE', '共鳴技能的下一段'),
		('普攻後短時間內按 {skill}', 'afterA', '與一般共鳴技能不同的派生招式；丹瑾與愛彌斯要在普攻第 2 段以後，漂泊者·導電只在臨界共鳴狀態下'),
		('{hold_lib}', 'holdR', '特殊狀態下與點按不同的效果'),
		('狀態持續期間再按 {liberation}', 'againR', '提前結束該狀態，或切換形態'),
		('攻擊動作中或在空中按{dodge}', 'tapDodge', '以特殊招式取代閃避'),
		('{dodge}', 'dodgeAttack', '閃避的同時攻擊；景燃只在戰鬥中、在地面向前移動時'),
		('{hold_dodge}', 'holdDodge', '成功閃避後打出另一種閃避反擊；命弦·掠行期間滑翔'),
		('{jump}', 'jump', '特殊狀態下或在空中，以攻擊取代跳躍'),
	],
	h_move='移動與探索',
	move='移動', look='轉動視角', zoom='鏡頭遠近', walk='走／跑切換', sprint='疾跑', climb='攀爬', walldash='在牆面疾跑', drop='從牆上落下', glide='滑翔', airdodge='空中閃避',
	interact='交互：對話、拾取、吸收聲骸、啟用信標', utility='使用探索工具（鉤索等）', wheel='選擇探索工具',
	mouse='滑鼠', mwheel='滑鼠滾輪', ls='左搖桿', rs='右搖桿', both='按住 {a} 與{b}', stickand='左搖桿加 {b}', wall='面向牆壁{k}', stickwall='左搖桿推向牆壁', pick='{k}，移到該工具後放開',
	move_notes=['在牆面疾跑會持續消耗耐力，耗盡時停止。多數共鳴者的重擊與空中攻擊也消耗耐力。', '啟用過的信標可以在地圖上選擇，用來快速旅行。'],
	h_bike='科考摩托', callbike='召喚', callcell='{k}，探索工具要選「摩托喚醒」', bikelabels=dict(accelerate='加速、前進', brake='減速、後退', steer='轉彎', drift='飄移', bounce='海豚跳', boost='動能爆發', dismount='下車', attack='脫手強襲', wheelie='空中抬升車頭', pov='切換視角'),
	h_menu='選單', menu='選單', menu_notes=['使用手把時，{hold_wheel}打開輪盤，再按 {page} 切到共鳴者、背包、任務、喚取、索拉指南等選單的分頁。', '功能入口輪盤可以放入其他選單。'],
	confirm='確定', cancel='取消、關閉',
	h_change='更改按鍵', change=[
		'按 {terminal} 打開功能終端，在「{settings}」的「{tab}」分頁更改，分為「{combat}」與「{shortcuts}」兩部分。部分場景內不能更改。',
		'PC 上只有 {esc}（功能終端）與{alt}（顯示滑鼠）固定。鎖定有自己的項目「{lockmode}」，可以改成再按一次解除鎖定，不必按住。',
		'手把的左搖桿、組合鍵主按鈕 {mod}、從牆上落下（與攻擊同一個鍵）、任務追蹤、聊天、功能終端與右搖桿的重置鏡頭固定。',
	],
	layout_head=['鍵盤配置', '不同的按鍵'], french='法文', thai='泰文',
	layouts=[('聲骸技能', 'echo'), ('向前', 'forward'), ('向左', 'left'), ('隊員 1 至 4', ('one', 'two', 'three', 'four')), ('地圖', 'map')], thai_rows=[('隊員 2 與 3', ('two', 'three'))],
	h_abbr='攻略縮寫', abbr_head=['寫法', '意思', '按鍵（PC）'],
	abbr=[
		('A、普攻、平A', '普攻', '{attack}'),
		('3A、4A', '連續 3 次或 4 次普攻', '{attack}按 3 或 4 次'),
		('A3、A5', '普攻的第 3 段或第 5 段', '{attack}'),
		('Z、重擊', '重擊[^z]', '{hold_attack}'),
		('E、技能', '共鳴技能', '{skill}'),
		('E1、E2、E3', '有多段共鳴技能時的第 1、2、3 段', '每次都按 {skill}'),
		('Q、聲骸', '聲骸技能', '{echo}'),
		('R、大招、開大', '共鳴解放', '{liberation}'),
		('EQR', '共鳴技能、聲骸技能、共鳴解放', '{skill}、{echo}、{liberation}'),
		('跳A', '跳起後空中攻擊', '{jump}、{attack}'),
		('變奏', '以變奏技能入場', '頭像亮起時按數字鍵'),
		('切、切人', '切換到所寫的共鳴者', '數字鍵'),
		('預輸入', '前一個動作結束前就先按下或按住下一招的鍵', '下一招的鍵'),
		('合軸', '動作結束前就切換角色', '招式的鍵，接著立刻按數字鍵'),
	],
	h_swap='合軸', swap=[
		'共鳴者在攻擊途中被切換下場時，會留在場上打完該動作，下一名共鳴者同時已可行動。',
		'離場的共鳴者在該動作期間不會被擊中。[^safe]',
		'共鳴解放的動畫播放期間不能這樣切換。[^lib]',
		'有些攻擊會中斷：{denia}在空中時切換角色，會直接消失。[^denia]',
	]),
'zh-cn': dict(
	title='操作方法', aliases=['按键', '键位', '默认按键', '快捷键', '手柄按键'],
	description='PC 的默认按键是 E 共鸣技能、R 共鸣解放、Q 声骸技能，鼠标左键攻击、右键闪避。',
	appliesTo='《鸣潮》国际服，客户端 {v}（资源 {r}）；PC 键盘鼠标、PlayStation 与 Xbox 手柄',
	caveat='按键都是默认值，玩家可以更改。法语键盘布局的声骸技能是 A、向前是 Z、向左是 Q。',
	pc='PC 键盘鼠标', ps='PlayStation', xbox='Xbox', action='动作',
	h_combat='战斗按键',
	basic='普攻', heavy='重击', midair='空中攻击', in_air='在空中按{k}',
	skill='共鸣技能（简称「技能」）', lib='共鸣解放（简称「大招」）', echo='声骸技能（简称「声骸」）', dodge='闪避', jump='跳跃',
	sw123='切换队员 1、2、3', sw4='切换队员 4', lock='锁定敌人', unlock='解除锁定', aim='瞄准模式（使用佩枪的共鸣者）', f='谐度破坏、处决技',
	combat_notes=[
		'数字是队伍中的位置。第 4 个位置只在任务或玩法中有试用共鸣者临时加入时才有。',
		'1.0 与 1.1 版的手柄有两个键相反：声骸技能是 LB + X（L1 + □），瞄准模式是 LT（L2）。1.2 版将两者对调；有些攻略网站写的是旧配置。',
	],
	h_when='技能什么时候能用', when_head=['技能', '条件', '按键（PC）'],
	when=[
		('共鸣技能', '冷却结束', '{skill}'),
		('共鸣解放', '冷却结束，而且共鸣能量全满；对敌人造成伤害或击倒敌人可获得共鸣能量。{noEnergy}不用共鸣能量：弗洛洛需要【定音】状态，洛瑟菈需要全部 3 张【照片】', '{liberation}'),
		('声骸技能', '冷却结束；放出的是首位声骸的技能', '{echo}'),
		('延奏技能与变奏技能', '场上共鸣者的协奏能量全满，造成伤害与成功闪避都会累积；全满时其他共鸣者的头像会亮起', '{one}、{two} 或 {three}'),
	],
	h_switch='什么时候换人', switch=[
		'协奏能量全满时按任一队友的数字键，场上的共鸣者以延奏技能离场并用掉全部协奏能量，队友以变奏技能入场。',
		'延奏技能的效果取决于离场的共鸣者，可以是强化下一个登场的角色、强化全队或造成伤害。',
		'[同奏](/zh-cn/systems/combat/#同奏)与协奏能量全满的效果相同；两者都有时先消耗同奏。',
		'切换角色有 {cd} 秒冷却。',
	],
	h_cues='闪避、逆势回击与其他提示', cue_head=['画面', '按键（PC）', '时机', '结果'],
	cues=[
		('敌人的攻击即将命中', '{dodge}', '命中前的瞬间', '成功闪避：不受伤害，并获得协奏能量'),
		('刚成功闪避', '{attack}', '之后的一小段时间内', '闪避反击'),
		('破绽光圈：敌人周围出现黄色光圈', '{attack}；{skill_l} 与变奏技能也可以[^attacks]', '攻击要在光圈重叠时命中，所以要稍微提早按[^ring]', '逆势回击：中断敌人的攻击，大幅削减共振度'),
		('红色光圈：敌人使用特殊技', '{echo}，首位声骸的技能要能命中或挡下它', '敌人出招期间', '对策技：中断敌人的攻击'),
		('红色光圈：敌人使用特殊技', '{dodge}', '命中前的瞬间', '成功闪避会使敌人立刻进入失谐状态'),
		('攻击或闪避失谐状态的敌人后弹出按钮', '{interact}', '按钮显示期间', '[谐度破坏](/zh-cn/systems/combat/#谐度破坏)'),
		('敌人瘫痪：共振度归零', '{interact}', '靠近敌人时；只有部分敌人可以', '处决技：造成大量伤害，敌人随即脱离瘫痪'),
	],
	h_inputs='点按、长按与再按一次', input_head=['按法（PC）', '共鸣者', '效果'],
	inputs=[
		('连续点按{attack}', '全部', '普攻连段，每按一次打一段'),
		('{hold_skill}', 'holdE', '与点按不同的招式'),
		('{hold_skill}', 'holdEState', '与点按不同的招式，只在共鸣回路的能量充满或处于特殊状态时'),
		('{hold_skill}', 'keepE', '按住期间持续攻击'),
		('{hold_skill}', 'keepEState', '按住期间持续攻击，只在共鸣回路的能量充满时施放共鸣技能后的一小段时间内'),
		('短时间内再按 {skill}', 'againE', '共鸣技能的下一段'),
		('普攻后短时间内按 {skill}', 'afterA', '与一般共鸣技能不同的派生招式；丹瑾与爱弥斯要在普攻第 2 段以后，漂泊者·导电只在临界共鸣状态下'),
		('{hold_lib}', 'holdR', '特殊状态下与点按不同的效果'),
		('状态持续期间再按 {liberation}', 'againR', '提前结束该状态，或切换形态'),
		('攻击动作中或在空中按{dodge}', 'tapDodge', '以特殊招式取代闪避'),
		('{dodge}', 'dodgeAttack', '闪避的同时攻击；景燃只在战斗中、在地面向前移动时'),
		('{hold_dodge}', 'holdDodge', '成功闪避后打出另一种闪避反击；命弦·掠行期间滑翔'),
		('{jump}', 'jump', '特殊状态下或在空中，以攻击取代跳跃'),
	],
	h_move='移动与探索',
	move='移动', look='转动视角', zoom='镜头远近', walk='走／跑切换', sprint='疾跑', climb='攀爬', walldash='纵跑（在墙面奔跑）', drop='从墙上落下', glide='滑翔', airdodge='空中闪避',
	interact='交互：对话、拾取、吸收声骸、激活信标', utility='使用探索工具（钩索等）', wheel='选择探索工具',
	mouse='鼠标', mwheel='鼠标滚轮', ls='左摇杆', rs='右摇杆', both='按住 {a} 与{b}', stickand='左摇杆加 {b}', wall='面向墙壁{k}', stickwall='左摇杆推向墙壁', pick='{k}，移到该工具后松开',
	move_notes=['纵跑会持续消耗耐力，耗尽时停止。多数共鸣者的重击与空中攻击也消耗耐力。', '激活过的信标可以在地图上选择，用来快速旅行。'],
	h_bike='科考摩托', callbike='召唤', callcell='{k}，探索工具要选「摩托唤醒」', bikelabels=dict(accelerate='加速、前进', brake='减速、后退', steer='转弯', drift='漂移', bounce='海豚跳', boost='动能爆发', dismount='下车', attack='脱手强袭', wheelie='空中抬升车头', pov='切换视角'),
	h_menu='菜单', menu='菜单', menu_notes=['使用手柄时，{hold_wheel}打开轮盘，再按 {page} 切到共鸣者、背包、任务、唤取、索拉指南等菜单的页签。', '功能入口轮盘可以放入其他菜单。'],
	confirm='确定', cancel='取消、关闭',
	h_change='更改按键', change=[
		'按 {terminal} 打开功能终端，在「{settings}」的「{tab}」页签更改，分为「{combat}」与「{shortcuts}」两部分。部分场景内不能更改。',
		'PC 上只有 {esc}（功能终端）与{alt}（显示鼠标）固定。锁定有单独的项目「{lockmode}」，可以改成再按一次解除锁定，不必按住。',
		'手柄的左摇杆、组合键主按钮 {mod}、从墙上落下（与攻击同一个键）、任务追踪、聊天、功能终端与右摇杆的重置镜头固定。',
	],
	layout_head=['键盘布局', '不同的按键'], french='法语', thai='泰语',
	layouts=[('声骸技能', 'echo'), ('向前', 'forward'), ('向左', 'left'), ('队员 1 至 4', ('one', 'two', 'three', 'four')), ('地图', 'map')], thai_rows=[('队员 2 与 3', ('two', 'three'))],
	h_abbr='攻略缩写', abbr_head=['写法', '意思', '按键（PC）'],
	abbr=[
		('A、普攻、平A', '普攻', '{attack}'),
		('3A、4A', '连续 3 次或 4 次普攻', '{attack}按 3 或 4 次'),
		('A3、A5', '普攻的第 3 段或第 5 段', '{attack}'),
		('Z、重击', '重击[^z]', '{hold_attack}'),
		('E、技能', '共鸣技能', '{skill}'),
		('E1、E2、E3', '有多段共鸣技能时的第 1、2、3 段', '每次都按 {skill}'),
		('Q、声骸', '声骸技能', '{echo}'),
		('R、大招、开大', '共鸣解放', '{liberation}'),
		('EQR', '共鸣技能、声骸技能、共鸣解放', '{skill}、{echo}、{liberation}'),
		('跳A', '跳起后空中攻击', '{jump}、{attack}'),
		('变奏', '以变奏技能入场', '头像亮起时按数字键'),
		('切、切人', '切换到所写的共鸣者', '数字键'),
		('预输入', '前一个动作结束前就先按下或按住下一招的键', '下一招的键'),
		('合轴', '动作结束前就切换角色', '招式的键，接着立刻按数字键'),
	],
	h_swap='合轴', swap=[
		'共鸣者在攻击途中被切换下场时，会留在场上打完该动作，下一名共鸣者同时已可行动。',
		'离场的共鸣者在该动作期间不会被击中。[^safe]',
		'共鸣解放的动画播放期间不能这样切换。[^lib]',
		'有些攻击会中断：{denia}在空中时切换角色，会直接消失。[^denia]',
	]),
'ja': dict(
	title='操作方法', aliases=['キー配置', '初期キー', 'ボタン配置', 'キーバインド', 'ショートカットキー'],
	description='PC の初期キーは E 共鳴スキル、R 共鳴解放、Q 音骸スキル、左クリック攻撃、右クリック回避である。',
	appliesTo='『鳴潮』グローバル版、クライアント {v}（リソース {r}）。PC のキーボードとマウス、PlayStation と Xbox のコントローラー',
	caveat='キーは初期設定で、変更できる。フランス語配列のキーボードでは音骸スキルが A、前進が Z、左移動が Q になる。',
	pc='PC（キーボードとマウス）', ps='PlayStation', xbox='Xbox', action='操作',
	h_combat='戦闘のキー',
	basic='通常攻撃', heavy='重撃', midair='空中攻撃', in_air='空中で{k}',
	skill='共鳴スキル（略称「スキル」）', lib='共鳴解放（いわゆる必殺技）', echo='音骸スキル（略称「音骸」）', dodge='回避', jump='ジャンプ',
	sw123='キャラ1、2、3に切替', sw4='キャラ4に切替', lock='敵をロックオン', unlock='ロックオン解除', aim='照準モード（拳銃を使う共鳴者）', f='協和破壊、終結スキル',
	combat_notes=[
		'数字はチーム内の位置である。4 番目の位置は、任務やコンテンツでお試しの共鳴者が一時的に加わるときだけある。',
		'バージョン 1.0 と 1.1 のコントローラーでは 2 つのボタンが逆で、音骸スキルが LB + X（L1 + □）、照準モードが LT（L2）だった。バージョン 1.2 で入れ替わったが、古い配置を載せている攻略サイトもある。',
	],
	h_when='スキルを使える条件', when_head=['スキル', '条件', 'キー（PC）'],
	when=[
		('共鳴スキル', 'クールタイムが終わっている', '{skill}'),
		('共鳴解放', 'クールタイムが終わり、共鳴エネルギーが満タンである。共鳴エネルギーは敵にダメージを与えるか敵を倒すと溜まる。{noEnergy}は共鳴エネルギーを使わず、フローヴァは{resolving}状態、ルシラーは{photos} 3 枚が必要である', '{liberation}'),
		('音骸スキル', 'クールタイムが終わっている。メイン音骸のスキルが出る', '{echo}'),
		('終奏スキルと変奏スキル', '出ている共鳴者の協奏エネルギーが満タンである。ダメージを与えるか回避に成功すると溜まり、満タンになるとほかの共鳴者のアイコンが光る', '{one}、{two}、{three}'),
	],
	h_switch='交代するタイミング', switch=[
		'協奏エネルギーが満タンのときに仲間の数字キーを押すと、出ている共鳴者は協奏エネルギーを全て使って終奏スキルで退場し、仲間は変奏スキルで登場する。',
		'終奏スキルの効果は退場する共鳴者によって異なる。次に登場するキャラの強化、チーム全体の強化、ダメージなどがある。',
		'[同奏](/ja/systems/combat/#同奏)は協奏エネルギー満タンと同じ効果を持ち、両方あるときは同奏が先に消費される。',
		'キャラの切替には {cd} 秒のクールタイムがある。',
	],
	h_cues='回避、パリィとその他の合図', cue_head=['画面', 'キー（PC）', 'タイミング', '結果'],
	cues=[
		('敵の攻撃が当たる寸前', '{dodge}', '当たる直前', '回避成功：ダメージを受けず、協奏エネルギーを得る'),
		('回避に成功した直後', '{attack}', '直後の短い間', '回避反撃'),
		('光る輪：敵の周りに黄色い輪が出る', '{attack}。{skill_l} と変奏スキルでもよい[^attacks]', '輪が重なる瞬間に攻撃が当たる必要があるため、少し早めに押す[^ring]', 'パリィ：敵の攻撃を中断し、共振度を大きく削る'),
		('赤い輪：敵が特殊技を使う', '{echo}。スキルで命中または阻止できる音骸に限る', '敵の攻撃中', '対策技：敵の攻撃を中断する'),
		('赤い輪：敵が特殊技を使う', '{dodge}', '当たる直前', '回避に成功すると、敵はすぐに不協和状態になる'),
		('不協和状態の敵を攻撃または回避した後にボタンが出る', '{interact}', 'ボタンが出ている間', '[協和破壊](/ja/systems/combat/#協和破壊)'),
		('敵が無力化：共振度が空になる', '{interact}', '敵の近く。一部の敵に限る', '終結スキル：大ダメージを与え、敵は無力化から立ち直る'),
	],
	h_inputs='短押し、長押し、もう一度押す', input_head=['押し方（PC）', '共鳴者', '効果'],
	inputs=[
		('{attack}を連打', '全員', '通常攻撃の連続攻撃。1 回押すごとに 1 段'),
		('{hold_skill}', 'holdE', '短押しとは別の技'),
		('{hold_skill}', 'holdEState', '短押しとは別の技。共鳴回路のゲージが満タンのとき、または特殊な状態のときに限る'),
		('{hold_skill}', 'keepE', '押している間、攻撃が続く'),
		('{hold_skill}', 'keepEState', '押している間、攻撃が続く。共鳴回路のゲージが満タンのときに共鳴スキルを使った直後に限る'),
		('短い間に {skill} をもう一度', 'againE', '共鳴スキルの次の段'),
		('通常攻撃の直後に {skill}', 'afterA', '普通の共鳴スキルとは別の派生技。丹瑾とエイメスは通常攻撃の 2 段目以降、漂泊者・電導は臨界共鳴状態のときに限る'),
		('{hold_lib}', 'holdR', '特殊な状態で、短押しとは別の効果'),
		('状態の継続中に {liberation} をもう一度', 'againR', 'その状態を早めに終えるか、形態を切り替える'),
		('攻撃中または空中で{dodge}', 'tapDodge', '回避の代わりに特殊な技が出る'),
		('{dodge}', 'dodgeAttack', '回避と同時に攻撃する。景燃は戦闘中に地面で前へ移動しているときに限る'),
		('{hold_dodge}', 'holdDodge', '回避成功後は別の回避反撃、{glide}の間は滑空'),
		('{jump}', 'jump', '特殊な状態または空中で、ジャンプの代わりに攻撃が出る'),
	],
	h_move='移動と探索',
	move='移動', look='視点の操作', zoom='カメラの距離', walk='歩き・走り切替', sprint='疾走', climb='壁登り', walldash='壁走り', drop='壁から降りる', glide='滑空', airdodge='空中回避',
	interact='インタラクト：会話、取得、音骸の吸収、ビーコンの起動', utility='探索モジュールを使う（鉤縄など）', wheel='探索モジュールを選ぶ',
	mouse='マウス', mwheel='マウスホイール', ls='左スティック', rs='右スティック', both='{a} と{b}を同時に長押し', stickand='左スティックと {b}', wall='壁に向かって{k}', stickwall='左スティックを壁へ倒す', pick='{k}、選んで離す',
	move_notes=['壁走りはスタミナを消費し続け、切れると終わる。多くの共鳴者の重撃と空中攻撃もスタミナを消費する。', '起動したビーコンは、マップで選ぶとファストトラベルに使える。'],
	h_bike='エクスペディションバイク', callbike='呼び出す', callcell='{k}（探索モジュールで「バイク呼び出し」を選んでおく）', bikelabels=dict(accelerate='加速・前進', brake='ブレーキ・バック', steer='曲がる', drift='ドリフト走行', bounce='バニーホップ', boost='スピードブースト', dismount='降りる', attack='離脱ストライク', wheelie='空中ウィリー', pov='カメラ切り替え'),
	h_menu='メニュー', menu='メニュー', menu_notes=['コントローラーでは{hold_wheel}でルーレットが開き、{page} で共鳴者、バッグ、任務、集音、ソラガイドなどのメニューに切り替わる。', 'クイックアクセスのルーレットには、ほかのメニューも入れられる。'],
	confirm='決定', cancel='キャンセル、閉じる',
	h_change='キーの変更', change=[
		'{terminal} でデバイスを開き、「{settings}」の「{tab}」で変更する。「{combat}」と「{shortcuts}」に分かれている。変更できない場面もある。',
		'PC で固定なのは {esc}（デバイス）と{alt}（マウス表示）だけである。ロックオンには「{lockmode}」という別の項目があり、長押しではなくもう一度押して解除する設定にもできる。',
		'コントローラーでは、左スティック、コンボボタン・メインの {mod}、壁から降りる（攻撃と同じボタン）、任務追跡、チャット、デバイス、右スティックのカメラリセットが固定である。',
	],
	layout_head=['キーボード配列', '異なるキー'], french='フランス語', thai='タイ語',
	layouts=[('音骸スキル', 'echo'), ('前進', 'forward'), ('左移動', 'left'), ('キャラ1〜4', ('one', 'two', 'three', 'four')), ('マップ', 'map')], thai_rows=[('キャラ2、3', ('two', 'three'))],
	h_abbr='攻略で使う略語', abbr_head=['表記', '意味', 'キー（PC）'],
	abbr=[
		('A', '通常攻撃', '{attack}'),
		('3A、4A', '通常攻撃を続けて 3 回または 4 回', '{attack}を 3 回または 4 回'),
		('A3、A5', '通常攻撃の 3 段目または 5 段目', '{attack}'),
		('Z', '重撃[^z]', '{hold_attack}'),
		('E、スキル', '共鳴スキル', '{skill}'),
		('E1、E2、E3', '複数段ある共鳴スキルの 1、2、3 段目', '毎回 {skill}'),
		('Q、音骸', '音骸スキル', '{echo}'),
		('R、解放', '共鳴解放', '{liberation}'),
		('EQR', '共鳴スキル、音骸スキル、共鳴解放', '{skill}、{echo}、{liberation}'),
		('ジャンプ攻撃', 'ジャンプしてから空中攻撃', '{jump}、{attack}'),
		('変奏', '変奏スキルで登場', 'アイコンが光っている間に数字キー'),
		('切替、交代', '書かれた共鳴者に切り替える', '数字キー'),
		('先行入力', '前の動作が終わる前に次の技のキーを押すか長押しする', '次の技のキー'),
		('キャンセル交代（合軸）', '動作が終わる前にキャラを切り替える', '技のキー、すぐに数字キー'),
	],
	h_swap='キャンセル交代（合軸）', swap=[
		'攻撃の途中で交代した共鳴者は、場に残ってその動作を最後まで行い、次の共鳴者は同時に行動できる。',
		'退場する共鳴者は、その動作の間は攻撃を受けない。[^safe]',
		'共鳴解放のアニメーション中は、この交代ができない。[^lib]',
		'途切れる攻撃もある。{denia}は空中で交代すると、その場で消える。[^denia]',
	]),
'ko': dict(
	title='조작법', aliases=['조작키', '기본 키', '키 설정', '단축키', '컨트롤러 버튼'],
	description='PC 기본 키는 E 공명 스킬, R 공명 해방, Q 에코 어빌리티이며, 마우스 좌클릭이 공격, 우클릭이 회피다.',
	appliesTo='《명조:워더링 웨이브》 글로벌 서비스, 클라이언트 {v}(리소스 {r}). PC 키보드와 마우스, PlayStation과 Xbox 컨트롤러',
	caveat='키는 기본 설정이며 플레이어가 바꿀 수 있다. 프랑스어 키보드 배열에서는 에코 어빌리티가 A, 앞으로 이동이 Z, 왼쪽 이동이 Q다.',
	pc='PC(키보드와 마우스)', ps='PlayStation', xbox='Xbox', action='동작',
	h_combat='전투 키',
	basic='일반 공격', heavy='강공격', midair='공중 공격', in_air='공중에서 {k}',
	skill='공명 스킬(줄여서 「스킬」)', lib='공명 해방(흔히 「궁극기」)', echo='에코 어빌리티(줄여서 「에코」)', dodge='회피', jump='점프',
	sw123='1, 2, 3번 파티원 교체', sw4='4번 파티원 교체', lock='적 고정', unlock='고정 해제', aim='조준 모드(권총을 쓰는 공명자)', f='조화도 파괴, 처형 스킬',
	combat_notes=[
		'숫자는 파티 안의 자리다. 네 번째 자리는 임무나 콘텐츠에서 체험 공명자가 임시로 합류할 때만 있다.',
		'1.0과 1.1 버전의 컨트롤러에서는 두 버튼이 반대여서 에코 어빌리티가 LB + X(L1 + □), 조준 모드가 LT(L2)였다. 1.2 버전에서 서로 바뀌었으며, 예전 배치를 싣고 있는 공략 사이트도 있다.',
	],
	h_when='스킬을 쓸 수 있는 조건', when_head=['스킬', '조건', '키(PC)'],
	when=[
		('공명 스킬', '쿨타임이 끝났을 때', '{skill}'),
		('공명 해방', '쿨타임이 끝나고 공명 에너지가 가득 찼을 때. 공명 에너지는 적에게 피해를 주거나 적을 쓰러뜨리면 쌓인다. {noEnergy}는 공명 에너지를 쓰지 않으며, 플로로는 {resolving} 상태, 루실라는 {photos} 3장이 모두 필요하다', '{liberation}'),
		('에코 어빌리티', '쿨타임이 끝났을 때. 메인 에코의 어빌리티가 나간다', '{echo}'),
		('반주 스킬과 변주 스킬', '필드에 있는 공명자의 협주 에너지가 가득 찼을 때. 피해를 주거나 회피에 성공하면 쌓이고, 가득 차면 다른 공명자의 아이콘이 반짝인다', '{one}, {two}, {three}'),
	],
	h_switch='교체할 때', switch=[
		'협주 에너지가 가득 찼을 때 파티원의 숫자 키를 누르면 필드의 공명자는 협주 에너지를 모두 쓰고 반주 스킬로 퇴장하며, 파티원은 변주 스킬로 등장한다.',
		'반주 스킬의 효과는 퇴장하는 공명자에 따라 다르다. 다음에 등장하는 캐릭터 강화, 파티 전체 강화, 피해 등이 있다.',
		'[합일](/ko/systems/combat/#합일)은 가득 찬 협주 에너지와 효과가 같고, 둘 다 있으면 합일이 먼저 소모된다.',
		'캐릭터 교체에는 {cd}초의 쿨타임이 있다.',
	],
	h_cues='회피, 패링과 그 밖의 신호', cue_head=['화면', '키(PC)', '시점', '결과'],
	cues=[
		('적의 공격이 닿기 직전', '{dodge}', '맞기 직전', '회피 성공: 피해를 받지 않고 협주 에너지를 얻는다'),
		('방금 회피에 성공함', '{attack}', '직후의 짧은 시간', '회피 반격'),
		('허점 아이콘: 적 주위에 노란 고리가 나타남', '{attack}. {skill_l}와 변주 스킬도 된다[^attacks]', '고리가 겹칠 때 공격이 맞아야 하므로 조금 일찍 누른다[^ring]', '패링: 적의 공격을 끊고 공진 수치를 크게 깎는다'),
		('붉은 고리: 적이 특수 스킬을 사용함', '{echo}. 어빌리티로 맞히거나 막을 수 있는 에코여야 한다', '적이 공격하는 동안', '대책 스킬: 적의 공격을 끊는다'),
		('붉은 고리: 적이 특수 스킬을 사용함', '{dodge}', '맞기 직전', '회피에 성공하면 적이 바로 조화 소실 상태가 된다'),
		('조화 소실 상태의 적을 공격하거나 회피한 뒤 버튼이 나타남', '{interact}', '버튼이 보이는 동안', '[조화도 파괴](/ko/systems/combat/#조화도-파괴)'),
		('적이 마비됨: 공진 수치가 0이 됨', '{interact}', '적 가까이에서, 일부 적만', '처형 스킬: 큰 피해를 주고 적의 마비가 끝난다'),
	],
	h_inputs='짧게, 길게, 다시 누르기', input_head=['누르는 법(PC)', '공명자', '효과'],
	inputs=[
		('{attack} 연타', '모두', '일반 공격 연속 공격. 한 번 누를 때마다 한 단'),
		('{hold_skill}', 'holdE', '짧게 누를 때와 다른 기술'),
		('{hold_skill}', 'holdEState', '짧게 누를 때와 다른 기술. 공명 회로 게이지가 가득 찼거나 특수 상태일 때만'),
		('{hold_skill}', 'keepE', '누르고 있는 동안 공격이 이어진다'),
		('{hold_skill}', 'keepEState', '누르고 있는 동안 공격이 이어진다. 공명 회로 게이지가 가득 찼을 때 공명 스킬을 쓴 직후에만'),
		('짧은 시간 안에 {skill} 다시', 'againE', '공명 스킬의 다음 단계'),
		('일반 공격 직후 {skill}', 'afterA', '보통 공명 스킬과 다른 파생 기술. 단근과 에이메스는 일반 공격 2단부터, 방랑자 · 전도는 임계 공명 상태일 때만'),
		('{hold_lib}', 'holdR', '특수 상태에서 짧게 누를 때와 다른 효과'),
		('상태가 이어지는 동안 {liberation} 다시', 'againR', '그 상태를 일찍 끝내거나 형태를 바꾼다'),
		('공격 중이나 공중에서 {dodge}', 'tapDodge', '회피 대신 특수 기술이 나간다'),
		('{dodge}', 'dodgeAttack', '회피하면서 공격한다. 경연은 전투 중 지면에서 앞으로 이동할 때만'),
		('{hold_dodge}', 'holdDodge', '회피 성공 후에는 다른 회피 반격, {glide} 중에는 활공'),
		('{jump}', 'jump', '특수 상태나 공중에서 점프 대신 공격이 나간다'),
	],
	h_move='이동과 탐색',
	move='이동', look='시점 조작', zoom='카메라 거리', walk='걷기/달리기 전환', sprint='질주', climb='암벽 등반', walldash='암벽 질주', drop='벽에서 내려오기', glide='글라이딩', airdodge='공중 회피',
	interact='상호작용: 대화, 줍기, 에코 흡수, 비콘 활성화', utility='탐색 도구 사용(로프 등)', wheel='탐색 도구 선택',
	mouse='마우스', mwheel='마우스 휠', ls='왼쪽 스틱', rs='오른쪽 스틱', both='{a}와 {b} 함께 길게 누르기', stickand='왼쪽 스틱과 {b}', wall='벽을 향해 {k}', stickwall='왼쪽 스틱을 벽 쪽으로', pick='{k}, 고른 뒤 떼기',
	move_notes=['암벽 질주는 스태미나를 계속 소모하며 다 떨어지면 끝난다. 공명자 대부분의 강공격과 공중 공격도 스태미나를 소모한다.', '활성화한 비콘은 지도에서 골라 빠른 이동에 쓸 수 있다.'],
	h_bike='탐사 바이크', callbike='부르기', callcell='{k}(탐색 도구로 「바이크 소환」을 골라 둔다)', bikelabels=dict(accelerate='가속/전진', brake='감속/후진', steer='회전', drift='드리프트', bounce='바니홉', boost='에너지 부스트', dismount='하차', attack='하차 후 기습 공격', wheelie='공중에서 앞바퀴 들기', pov='운전 시점 전환'),
	h_menu='메뉴', menu='메뉴', menu_notes=['컨트롤러에서는 {hold_wheel}로 룰렛을 열고, {page} 버튼으로 공명자, 가방, 임무, 튜닝, 솔라리스 가이드 같은 메뉴로 넘긴다.', '옵션 선택 룰렛에는 다른 메뉴도 넣을 수 있다.'],
	confirm='확인', cancel='취소, 닫기',
	h_change='키 바꾸기', change=[
		'{terminal}로 단말기를 열고 「{settings}」의 「{tab}」에서 바꾼다. 「{combat}」과 「{shortcuts}」으로 나뉜다. 바꿀 수 없는 필드도 있다.',
		'PC에서 고정된 키는 {esc}(단말기)와 {alt}(마우스 표시)뿐이다. 적 고정에는 「{lockmode}」라는 항목이 따로 있어, 길게 누르는 대신 다시 눌러 해제하도록 바꿀 수도 있다.',
		'컨트롤러에서는 왼쪽 스틱, 콤보키 메인 버튼 {mod}, 벽에서 내려오기(공격과 같은 버튼), 임무 추적, 채팅, 단말기, 오른쪽 스틱의 카메라 재설정이 고정이다.',
	],
	layout_head=['키보드 배열', '다른 키'], french='프랑스어', thai='태국어',
	layouts=[('에코 어빌리티', 'echo'), ('앞으로', 'forward'), ('왼쪽', 'left'), ('파티원 1~4', ('one', 'two', 'three', 'four')), ('지도', 'map')], thai_rows=[('파티원 2, 3', ('two', 'three'))],
	h_abbr='공략의 약어', abbr_head=['표기', '뜻', '키(PC)'],
	abbr=[
		('A', '일반 공격', '{attack}'),
		('3A, 4A', '일반 공격 연속 3번 또는 4번', '{attack} 3번 또는 4번'),
		('A3, A5', '일반 공격의 3단 또는 5단', '{attack}'),
		('Z', '강공격[^z]', '{hold_attack}'),
		('E, 스킬', '공명 스킬', '{skill}'),
		('E1, E2, E3', '여러 단계인 공명 스킬의 1, 2, 3단계', '매번 {skill}'),
		('Q, 에코', '에코 어빌리티', '{echo}'),
		('R, 해방', '공명 해방', '{liberation}'),
		('EQR', '공명 스킬, 에코 어빌리티, 공명 해방', '{skill}, {echo}, {liberation}'),
		('점프 공격', '점프한 뒤 공중 공격', '{jump}, {attack}'),
		('변주', '변주 스킬로 등장', '아이콘이 반짝일 때 숫자 키'),
		('교체', '적힌 공명자로 교체', '숫자 키'),
		('선입력', '앞 동작이 끝나기 전에 다음 기술의 키를 누르거나 길게 누른다', '다음 기술의 키'),
		('교체 캔슬, 합축', '동작이 끝나기 전에 캐릭터를 교체한다', '기술의 키, 바로 숫자 키'),
	],
	h_swap='교체 캔슬(합축)', swap=[
		'공격 도중에 교체된 공명자는 필드에 남아 그 동작을 끝까지 하고, 다음 공명자는 동시에 움직일 수 있다.',
		'퇴장하는 공명자는 그 동작 동안 공격을 맞지 않는다.[^safe]',
		'공명 해방 애니메이션이 재생되는 동안에는 이렇게 교체할 수 없다.[^lib]',
		'끊기는 공격도 있다. {denia}는 공중에서 교체하면 그 자리에서 사라진다.[^denia]',
	]),
}

MENU = ['map', 'terminal', 'resonator', 'backpack', 'team', 'quests', 'utilities', 'convene', 'guidebook', 'events', 'podcast', 'coop', 'mail', 'wavesline', 'tutorial', 'chat', 'quick', 'cursor', 'track', 'quit']


def body(t, k, res, lang, table, hold, lower, titles):
	names = k.rec['terms']
	term = lambda x: names[x][lang]
	attack = k.pc('attack')
	page = 'R1 / RB'
	assert (k.pad(0, 'wheelPage'), k.pad(1, 'wheelPage')) == ('R1', 'RB')
	v = {x: k.pc(x) for x in ('attack', 'dodge', 'skill', 'liberation', 'echo', 'interact', 'jump', 'one', 'two', 'three', 'terminal')}
	v.update(attack_l=lower(attack, lang), skill_l=v['skill'], hold_skill=hold(v['skill'], lang), hold_lib=hold(v['liberation'], lang), hold_attack=hold(attack, lang),
		hold_dodge=hold(v['dodge'], lang), hold_wheel=lower_first(hold(k.pad(0, 'wheel'), lang), lang), holding_wheel=hold(k.pad(0, 'wheel'), lang).replace('Hold', 'holding'), page=page, cd=k.rec['switchCooldownSeconds'],
		noEnergy=res['noEnergy'], denia=res['denia'], esc=k.pc('terminal'), alt=k.pc('cursor'), mod='L1 (LB)', settings=term('settings'), tab=term('controlsTab'),
		combat=term('combatKeys'), shortcuts=term('shortcuts'), lockmode=term('lockMode'), **GAME_TERMS[lang])
	assert (k.pad(0, 'modifier'), k.pad(1, 'modifier')) == ('L1', 'LB')
	f = lambda s: s.format(**v)
	head = [t['action'], t['pc'], t['ps'], t['xbox']]

	def row(label, name, how=lambda x: x):
		return [label, how(k.pc(name)), how(k.pad(0, name)), how(k.pad(1, name))]
	air = lambda x: t['in_air'].format(k=gap(lower_key(x, lang, lower), lang))
	held = lambda x: hold(x, lang)
	three = ('one', 'two', 'three')
	combat = [row(t['basic'], 'attack'), row(t['heavy'], 'attack', held), row(t['midair'], 'attack', air), row(t['skill'], 'skill'), row(t['lib'], 'liberation'), row(t['echo'], 'echo'),
		row(t['dodge'], 'dodge'), row(t['jump'], 'jump'), [t['sw123'], k.pc(*three), k.pad(0, *three), k.pad(1, *three)], row(t['sw4'], 'four'),
		row(t['lock'], 'lock'), row(t['unlock'], 'lock', held), row(t['f'], 'interact'), row(t['aim'], 'aim')]
	wasd = k.pc('forward', 'left', 'backward', 'right')
	zoom = [k.pad(i, 'zoomIn') + (', ' if lang in ('en', 'ko') else '、') + k.pad(i, 'zoomOut') for i in (0, 1)]
	fwd, dg = k.pc('forward'), v['dodge']
	both = t['both'].format(a=fwd, b=gap(lower(dg, lang), lang))
	stick = lambda i: t['stickand'].format(b=k.pad(i, 'dodge'))
	wall = lambda x: t['wall'].format(k=' ' + x if lang == 'ja' else gap(x, lang))
	move = [[t['move'], wasd, t['ls'], t['ls']], [t['look'], t['mouse'], t['rs'], t['rs']], [t['zoom'], t['mwheel'], *zoom], [t['walk'], k.pc('walk'), '—', '—'],
		[t['sprint'], both, stick(0), stick(1)], [t['climb'], wall(lower_first(hold(fwd, lang), lang)) if lang != 'en' else hold(fwd, lang) + ' against a wall', t['stickwall'], t['stickwall']],
		[t['walldash'], wall(lower_first(both, lang)) if lang != 'en' else both + ' against a wall', *[t['stickwall'] + {'en': ' and ', 'ja': '、'}.get(lang, ', ' if lang == 'ko' else '並按 ' if lang == 'zh-tw' else '并按 ') + k.pad(i, 'dodge') for i in (0, 1)]],
		row(t['drop'], 'drop'), row(t['glide'], 'jump', air), row(t['airdodge'], 'dodge', air), row(t['interact'], 'interact'), row(t['utility'], 'utility'),
		[t['wheel'], *[t['pick'].format(k=held(x)) for x in (k.pc('wheel'), k.pad(0, 'wheel'), k.pad(1, 'wheel'))]]]
	b = t['bikelabels']
	bike = [[t['callbike'], *[t['callcell'].format(k=x) for x in (k.pc('utility'), k.pad(0, 'utility'), k.pad(1, 'utility'))]], row(b['accelerate'], 'accelerate'), row(b['brake'], 'brake'),
		[b['steer'], k.pc('bikeLeft', 'bikeRight'), t['ls'], t['ls']], row(b['drift'], 'drift'), [b['bounce'], k.pc('bounce') + (' ' if lang in ('zh-tw', 'zh-cn', 'ja') else '') + OR_WORD[lang] + lower(k.pc('bounce2'), lang), k.pad(0, 'bounce'), k.pad(1, 'bounce')],
		row(b['boost'], 'boost', held), row(b['dismount'], 'dismount'), row(b['attack'], 'dismount', held), [b['wheelie'], k.pc('wheelie'), '—', '—'], row(b['pov'], 'pov')]

	def menu_row(name):
		pads = [k.pad(i, name) if [x for x in k.rec['rows'][name]['pad'] if 'GenericUSB' not in x] else '—' for i in (0, 1)]
		if name == 'chat':  # the settings screen names the controller's chat button "(Hold) Chat"
			pads = [held(x) for x in pads]
		return [k.name(name), k.pc(name), *pads]
	menus = [menu_row(n) for n in MENU] + [[t['confirm'], k.pc('attack'), '✕', 'A'], [t['cancel'], 'Esc', '○', 'B']]
	layouts = []
	for label, key, rows in ((t['french'], 'french', t['layouts']), (t['thai'], 'thai', t['thai_rows'])):
		cells = []
		for what, names_ in rows:
			names_ = (names_,) if isinstance(names_, str) else names_
			cells.append(f'{what} ' + ' '.join(k.pc(n, layout=key) for n in names_))
		layouts.append([label, ('; ' if lang in ('en', 'ko') else '；').join(cells)])
	inputs = [[f(how), res[who] if who in res else who, f(what)] for how, who, what in t['inputs']]
	bullets = lambda xs: '\n'.join('- ' + f(x) for x in xs)
	return '\n\n'.join([
		f"## {t['h_combat']}", table(head, combat), bullets(t['combat_notes']),
		f"## {t['h_when']}", table(t['when_head'], [[f(c) for c in r] for r in t['when']]),
		f"## {t['h_switch']}", bullets(t['switch']),
		f"## {t['h_cues']}", table(t['cue_head'], [[f(c) for c in r] for r in t['cues']]),
		f"## {t['h_inputs']}", table(t['input_head'], inputs),
		f"## {t['h_move']}", table(head, move), bullets(t['move_notes']),
		f"## {t['h_bike']}", table(head, bike),
		f"## {t['h_menu']}", table([t['menu'], t['pc'], t['ps'], t['xbox']], menus), bullets(t['menu_notes']),
		f"## {t['h_change']}", bullets(t['change']), table(t['layout_head'], layouts),
		f"## {t['h_abbr']}", table(t['abbr_head'], [[f(c) for c in r] for r in t['abbr']]),
		f"## {t['h_swap']}", bullets(t['swap']),
		'\n'.join(f'[^{n}]: [{titles[u]}]({u})' for n, u in NOTES),
	])


OR_WORD = {'en': ' or ', 'zh-tw': '或', 'zh-cn': '或', 'ja': 'または', 'ko': ' 또는 '}
# Names from the skill texts that only some languages' sentences leave to be filled in.
GAME_TERMS = {lang: {} for lang in ('en', 'zh-tw', 'zh-cn', 'ja', 'ko')}
GAME_TERMS['ja'] = {'resolving': '【基音】', 'photos': '【写真】', 'glide': '命の弦・よぎる軌跡'}
GAME_TERMS['ko'] = {'resolving': '「표준음」', 'photos': '「사진」', 'glide': '생명의 현 · 질주'}


def lower_first(s, lang):
	return s[0].lower() + s[1:] if lang == 'en' else s


def lower_key(x, lang, lower):
	return x


def gap(x, lang):
	"""A space between a Chinese or Japanese word and a key that starts with a letter or a sign."""
	return ' ' + x if lang in ('zh-tw', 'zh-cn') and not '\u4e00' <= x[0] <= '\u9fff' else x
