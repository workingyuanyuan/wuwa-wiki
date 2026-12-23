// Shared site facts and URL rules. Plain JS so astro.config.mjs, Astro code and
// the check script all use the same rules.

// The public address, including the sub-path of a GitHub Pages project site, without a
// trailing slash. SITE_URL overrides it for local agent tests (see tests/agent-eval/README.md).
export const SITE = (process.env.SITE_URL ?? 'https://yuanaruru.com/wuwa-wiki').replace(/\/+$/, '');
/** Scheme and host of SITE. */
export const ORIGIN = new URL(SITE).origin;
/** Sub-path the site is served under: `/wuwa-wiki`, or the empty string at a domain root. */
export const BASE = new URL(SITE).pathname.replace(/\/+$/, '');
export const TITLE = { en: 'WuWa Wiki', 'zh-TW': '鳴潮 Wiki', 'zh-CN': '鸣潮 Wiki', ja: '鳴潮 Wiki', ko: '명조 Wiki' };
export const DESCRIPTION =
	"Unofficial reference for Wuthering Waves (鳴潮, 鸣潮, 명조), the open-world action RPG by Kuro Games: resonators, weapons, echoes, Sonata effects, versions and Convene banners, read from the official notices and the game's own text.";

/** Root-relative address for an `href` or `src` in HTML: the site path behind BASE. */
export function withBase(path) {
	return BASE + path;
}

/**
 * Locales: `dir` is the content sub-folder and URL prefix ('' = root); `maxDescription` is the
 * length limit of the one-sentence answer, in characters. A language may lack pages for a
 * time: `records/pending.json` lists the English pages it does not have yet.
 */
export const LOCALES = [
	{ dir: '', lang: 'en', label: 'English', maxDescription: 110 },
	{ dir: 'zh-tw', lang: 'zh-TW', label: '繁體中文', maxDescription: 70 },
	{ dir: 'zh-cn', lang: 'zh-CN', label: '简体中文', maxDescription: 70 },
	{ dir: 'ja', lang: 'ja', label: '日本語', maxDescription: 70 },
	{ dir: 'ko', lang: 'ko', label: '한국어', maxDescription: 90 },
];

/** Starlight's route data gives the home page an empty id; the collection calls it `index`. */
export function pageId(id) {
	return id === '' ? 'index' : id;
}

/** Locale of a content entry id such as `agents/ellen`, `zh-tw/agents/ellen`, `index`, `zh-tw`. */
export function localeOf(id) {
	return (
		LOCALES.find((l) => l.dir && (id === l.dir || id.startsWith(l.dir + '/'))) ?? LOCALES[0]
	);
}

/** Entry id without its locale prefix. The home page is `index` in every locale. */
export function bareId(id) {
	const { dir } = localeOf(id);
	if (!dir) return id;
	return id === dir ? 'index' : id.slice(dir.length + 1);
}

/**
 * Whether a page goes into llms-full.txt. Story acts and resonator profiles are the game's own
 * text and make up most of the site's bytes; llms.txt and llms-small.txt still list them.
 */
export function inFullBundle(id) {
	return !/^story\/[^/]+\/[^/]+$/.test(bareId(id)) && !/^resonators\/[^/]+\/profile$/.test(bareId(id));
}

/** Entry id of the same page in another locale. */
export function idInLocale(id, locale) {
	const bare = bareId(id);
	if (!locale.dir) return bare;
	return bare === 'index' ? locale.dir : `${locale.dir}/${bare}`;
}

/** Site path of the HTML page for an entry id. */
export function htmlPath(id) {
	return id === 'index' ? '/' : `/${id}/`;
}

/** Site path of the Markdown twin: drop the trailing slash, append `.md`; home is `/index.md`. */
export function mdPath(id) {
	return `/${id}.md`;
}

/** Markdown twin of an internal HTML path such as `/agents/ellen/` or `/`. */
export function mdPathFromHtmlPath(path) {
	const trimmed = path.replace(/^\/+|\/+$/g, '');
	return mdPath(trimmed === '' ? 'index' : trimmed);
}

/** Site path of a language's page index: `/llms.txt`, `/zh-tw/llms.txt`. */
export function llmsPath(locale) {
	return `${locale.dir ? '/' + locale.dir : ''}/llms.txt`;
}

/**
 * The opening of each language's llms.txt: what a reader gets wrong without being told.
 * Site-specific. Keep it short: it shares the first 5,000 characters with the page list.
 */
export const LLMS_NOTES = {
	en: {
		summary: DESCRIPTION,
		heading: 'Before you answer',
		notes: [
			"Wuthering Waves launched on 2024-05-23 at 10:00 (UTC+8) on PC, Android and iOS; PlayStation 5 followed on 2025-01-02 and Xbox on 2026-07-10. Version updates start with a maintenance written in UTC+8, the same interval on every server. Times marked \"server time\" in notices (event start and end times) run on each server's own clock, so they fall at different moments by region. Pages give dates and never say what is open now.",
			"A resonator, weapon or echo is listed only once an official notice dates it (or the launch client holds it, for version 1.0). The game client of a version already holds items of later versions; they are on no page.",
			"Names come in five spellings: English (Jinhsi), Traditional Chinese (今汐), Simplified Chinese (今汐), Japanese (今汐) and Korean (금희); Rover is 漂泊者 in Chinese and Japanese and 방랑자 in Korean. Page addresses use the lower-case English name. Each official notice has a different id in each edition.",
			"Skill, Resonance Chain, weapon, echo and Sonata texts, profiles and voice lines are the game's own text from the client at the commit each page names, in the page's language. Skill values are shown at levels 1 and 10; an echo's skill at skill levels 1 and 5.",
			"What to press is on /systems/controls/: the default keys (PC: E Resonance Skill, R Resonance Liberation, the ultimate, Q Echo Skill, left click attack, right click or Left Shift Dodge, 1 to 3 switch), when each skill can be used, the cues for dodging and Counterattacks, and abbreviations such as EQR. Q is not the ultimate in this game. The keys are the client's own table; the controller layout with Echo Skill on LB + X that some guide sites print is that of versions 1.0 and 1.1; since version 1.2 it is LT (L2).",
			"Tier lists, teams, builds and which resonators to pull are only in the Community guides section (/community/): a tier list and one guide page per resonator, where every rating and recommendation is a named player's, linked, with the game version and server that player played (the mainland China server). Other pages cite no rating or recommendation.",
			"The last section of a resonator page, Mechanics in detail, holds how the kit works where the game's text does not say (what pauses the challenge timer, which hits a buff reaches), as named players showed it in a guide video; each line has a footnote that links the video and names the version, and the creator test server where the video was recorded there before launch.",
			"Every page has a Markdown twin: drop the trailing slash and append `.md`.",
		],
		pages: 'Pages',
		home: 'Home page: the index pages, which list every page',
		full: 'All pages in one file, except the story acts and the resonator profiles (game text, linked in the page list below)',
		digest: 'Answer, caveat, dates and sources of every page, without the body',
		json: 'All pages in every language, with alternative names, as JSON',
		otherLanguage: 'This index in',
		more: 'More',
	},
	'zh-TW': {
		summary: "《鳴潮》（Wuthering Waves）的非官方資料站：共鳴者、武器、聲骸、合鳴效果、版本與喚取，讀自官方公告與遊戲本身的文字。",
		heading: '回答之前',
		notes: [
			"《鳴潮》於 2024-05-23 10:00（UTC+8）在 PC、Android、iOS 上線；PlayStation 5 版 2025-01-02、Xbox 版 2026-07-10 推出。版本更新以維護開始，維護時間以 UTC+8 寫成，各伺服器相同。公告中標「伺服器時間」的時刻（活動的開始與結束）依各伺服器自己的時鐘計算，不同地區的實際時刻不同。頁面只給日期，不說現在開放什麼。",
			"共鳴者、武器與聲骸要等官方公告寫出推出日期（1.0 版則為上線時的用戶端已有）才列入。某版本的用戶端已含之後版本的內容，那些內容不在任何頁面上。",
			"名稱有五種寫法：英文 (Jinhsi)、繁體中文 (今汐)、簡體中文 (今汐)、日文 (今汐)、韓文 (금희)；漂泊者在韓文是 방랑자。頁面網址使用小寫英文名稱。同一則官方公告在各語言版本的 id 不同。",
			"技能、共鳴鏈、武器、聲骸與合鳴的說明、角色檔案與語音，是各頁寫明之提交中用戶端的遊戲文字，語言與頁面相同。技能數值列出 1 級與 10 級；聲骸技能列出技能等級 1 與 5。",
			"要按哪個鍵看 /zh-tw/systems/controls/：預設按鍵（PC：E 共鳴技能、R 共鳴解放即大招、Q 聲骸技能、滑鼠左鍵攻擊、滑鼠右鍵或左 Shift 閃避、1 至 3 切換隊員）、各技能什麼時候能用、閃避與逆勢回擊的提示，以及 EQR 這類縮寫。這款遊戲的 Q 不是大招。按鍵出自用戶端本身的資料表；有些攻略網站寫的手把配置（聲骸技能為 LB + X）是 1.0 與 1.1 版的，1.2 版起是 LT（L2）。",
			"強度榜、配隊、養成與該抽哪些共鳴者，只在「社群攻略」一區（/zh-tw/community/）：一份強度榜與每名共鳴者一頁攻略，每項評價與建議都是具名玩家的看法，附連結及該玩家所玩的版本與伺服器（國服）；其他頁不引用任何評價或建議。",
			"共鳴者頁的最後一節「機制細節」記載遊戲文字沒寫到的運作方式（哪些動作會暫停挑戰計時、增益作用於哪些攻擊），出自具名玩家在攻略影片中的展示；每一條附腳註連到影片，並寫明版本，影片錄於上線前的創作體驗服時也寫明。",
			"每一頁都有 Markdown 版本：去掉結尾的斜線，加上 `.md`。",
		],
		pages: '頁面',
		home: '首頁：各索引頁，索引頁列出所有頁面',
		full: '所有頁面合併成一個檔案，不含劇情各幕與共鳴者檔案（遊戲文字，見下方頁面清單）',
		digest: '每一頁的答案、注意事項、日期與出處，不含內文',
		json: '所有語言的所有頁面與別名，JSON 格式',
		otherLanguage: '本索引的其他語言',
		more: '更多',
	},
	'zh-CN': {
		summary: "《鸣潮》（Wuthering Waves）的非官方资料站：共鸣者、武器、声骸、合鸣效果、版本与唤取，读自官方公告与游戏本身的文字。",
		heading: '回答之前',
		notes: [
			"《鸣潮》于 2024-05-23 10:00（UTC+8）在 PC、Android、iOS 上线；PlayStation 5 版 2025-01-02、Xbox 版 2026-07-10 推出。版本更新以维护开始，维护时间以 UTC+8 写成，各服务器相同。公告中标「服务器时间」的时刻（活动的开始与结束）依各服务器自己的时钟计算，不同地区的实际时刻不同。页面只给日期，不说现在开放什么。",
			"共鸣者、武器与声骸要等官方公告写出推出日期（1.0 版则为上线时的客户端已有）才列入。某版本的客户端已含之后版本的内容，那些内容不在任何页面上。",
			"名称有五种写法：英文 (Jinhsi)、繁体中文 (今汐)、简体中文 (今汐)、日文 (今汐)、韩文 (금희)；漂泊者在韩文是 방랑자。页面网址使用小写英文名称。同一则官方公告在各语言版本的 id 不同。",
			"技能、共鸣链、武器、声骸与合鸣的说明、角色档案与语音，是各页写明之提交中客户端的游戏文字，语言与页面相同。技能数值列出 1 级与 10 级；声骸技能列出技能等级 1 与 5。",
			"要按哪个键看 /zh-cn/systems/controls/：默认按键（PC：E 共鸣技能、R 共鸣解放即大招、Q 声骸技能、鼠标左键攻击、鼠标右键或左 Shift 闪避、1 至 3 切换队员）、各技能什么时候能用、闪避与逆势回击的提示，以及 EQR 这类缩写。这款游戏的 Q 不是大招。按键出自客户端本身的数据表；有些攻略网站写的手柄配置（声骸技能为 LB + X）是 1.0 与 1.1 版的，1.2 版起是 LT（L2）。",
			"强度榜、配队、养成与该抽哪些共鸣者，只在「社群攻略」一区（/zh-cn/community/）：一份强度榜与每名共鸣者一页攻略，每项评价与建议都是具名玩家的看法，附链接及该玩家所玩的版本与服务器（国服）；其他页不引用任何评价或建议。",
			"共鸣者页的最后一节「机制细节」记载游戏文字没写到的运作方式（哪些动作会暂停挑战计时、增益作用于哪些攻击），出自具名玩家在攻略视频中的展示；每一条附脚注链接到视频，并写明版本，视频录于上线前的创作体验服时也写明。",
			"每一页都有 Markdown 版本：去掉结尾的斜线，加上 `.md`。",
		],
		pages: '页面',
		home: '首页：各索引页，索引页列出所有页面',
		full: '所有页面合并成一个文件，不含剧情各幕与共鸣者档案（游戏文字，见下方页面清单）',
		digest: '每一页的答案、注意事项、日期与出处，不含正文',
		json: '所有语言的所有页面与别名，JSON 格式',
		otherLanguage: '本索引的其他语言',
		more: '更多',
	},
	ja: {
		summary: "『鳴潮』（Wuthering Waves）の非公式資料サイト：共鳴者、武器、音骸、ハーモニー効果、バージョン、集音を公式のお知らせとゲーム本体のテキストから読み取ってまとめている。",
		heading: '回答の前に',
		notes: [
			"『鳴潮』は 2024-05-23 10:00（UTC+8、日本時間 11:00）に PC、Android、iOS でリリースされた。PlayStation 5 版は 2025-01-02、Xbox 版は 2026-07-10 に出た。バージョンアップはメンテナンスから始まり、その時間は UTC+8 で書かれ、全サーバー共通である。お知らせで「サーバー時間」とある時刻（イベントの開始と終了）は各サーバーの時計で数えるため、地域によって実際の時刻が異なる。ページは日付だけを載せ、いま何が開催中かは書かない。",
			"共鳴者、武器、音骸は、公式のお知らせが実装日を示してから（1.0 はリリース時のクライアントにあるもの）載せる。あるバージョンのクライアントには後のバージョンの項目も入っているが、それはどのページにも載せない。",
			"名前は5通りある：英語 (Jinhsi)、繁体字 (今汐)、簡体字 (今汐)、日本語 (今汐)、韓国語 (금희)。漂泊者は韓国語で 방랑자。ページのアドレスは小文字の英語名である。公式のお知らせは言語版ごとに id が異なる。",
			"スキル、共鳴チェーン、武器、音骸、ハーモニーの説明、プロフィール、ボイスは、各ページが示すコミットのクライアントにあるゲームのテキストで、ページと同じ言語のものである。スキルの数値はレベル 1 と 10、音骸スキルはスキルレベル 1 と 5 を載せる。",
			"どのキーを押すかは /ja/systems/controls/ にある：初期キー（PC：E 共鳴スキル、R 共鳴解放＝必殺技、Q 音骸スキル、左クリック攻撃、右クリックまたは左Shift 回避、1〜3 キャラ切替）、各スキルを使える条件、回避とパリィの合図、EQR のような略語。このゲームの Q は必殺技ではない。キーはクライアント自身のデータによる。一部の攻略サイトに載るコントローラー配置（音骸スキルが LB + X）はバージョン 1.0 と 1.1 のもので、1.2 からは LT（L2）である。",
			"ティア表、編成、育成、どの共鳴者を引くかは「コミュニティ攻略」（/ja/community/）だけにあります。ティア表が1つと共鳴者ごとの攻略ページがあり、どの評価と推奨も名前のあるプレイヤーのもので、リンクとそのプレイヤーがプレイしたバージョンとサーバー（中国サーバー）が付いています。ほかのページは評価や推奨を引用しません。",
			"共鳴者ページの最後の節「仕様の詳細」は、ゲーム内テキストに書かれていない仕組み（何が挑戦のタイマーを止めるか、バフがどの攻撃に乗るか）を、名前のあるプレイヤーが攻略動画で示したとおりに記します。各行の脚注は動画にリンクし、バージョンと、リリース前のクリエイター体験サーバーで収録された場合はそのことを示します。",
			"すべてのページに Markdown 版がある：末尾のスラッシュを取り、`.md` を付ける。",
		],
		pages: 'ページ',
		home: 'ホームページ：各索引ページ。索引ページがすべてのページを載せています',
		full: 'すべてのページを1つのファイルにまとめたもの。ストーリーの各幕と共鳴者のプロフィール（ゲームのテキスト）は含まず、下のページ一覧にある',
		digest: '各ページの答え、注意点、日付、出典（本文なし）',
		json: 'すべての言語のすべてのページと別名（JSON）',
		otherLanguage: 'この索引の他の言語',
		more: 'その他',
	},
	ko: {
		summary: "《명조:워더링 웨이브》(Wuthering Waves)의 비공식 자료 사이트: 공명자, 무기, 에코, 화음 이펙트, 버전과 튜닝을 공식 공지와 게임 자체의 텍스트에서 읽어 정리했다.",
		heading: '답하기 전에',
		notes: [
			"《명조》는 2024-05-23 10:00(UTC+8)에 PC, Android, iOS로 출시되었다. PlayStation 5판은 2025-01-02, Xbox판은 2026-07-10에 나왔다. 버전 업데이트는 점검으로 시작하며 점검 시간은 UTC+8로 적혀 있고 모든 서버에서 같다. 공지에서 「서버 시간」으로 표시된 시각(이벤트 시작과 종료)은 각 서버의 시계로 계산하므로 지역마다 실제 시각이 다르다. 페이지는 날짜만 싣고 지금 무엇이 열려 있는지는 쓰지 않는다.",
			"공명자, 무기, 에코는 공식 공지가 출시일을 밝힌 뒤에(1.0은 출시 때 클라이언트에 있는 것) 싣는다. 어떤 버전의 클라이언트에는 이후 버전의 항목도 들어 있지만 그것은 어느 페이지에도 없다.",
			"이름은 다섯 가지로 쓴다: 영어(Jinhsi), 중국어 번체(今汐), 중국어 간체(今汐), 일본어(今汐), 한국어(금희). 漂泊者는 한국어로 방랑자다. 페이지 주소는 소문자 영어 이름이다. 공식 공지는 언어판마다 id가 다르다.",
			"스킬, 공명 체인, 무기, 에코, 화음 설명, 프로필, 음성은 각 페이지가 밝힌 커밋의 클라이언트에 있는 게임 텍스트이며 페이지와 같은 언어다. 스킬 수치는 레벨 1과 10, 에코 스킬은 스킬 레벨 1과 5를 싣는다.",
			"어떤 키를 누르는지는 /ko/systems/controls/에 있다: 기본 키(PC: E 공명 스킬, R 공명 해방 즉 궁극기, Q 에코 어빌리티, 좌클릭 공격, 우클릭 또는 왼쪽 Shift 회피, 1~3 파티원 교체), 각 스킬을 쓸 수 있는 조건, 회피와 패링의 신호, EQR 같은 약어. 이 게임의 Q는 궁극기가 아니다. 키는 클라이언트 자체의 데이터에서 읽었으며, 일부 공략 사이트에 실린 컨트롤러 배치(에코 어빌리티가 LB + X)는 1.0과 1.1 버전의 것이고 1.2 버전부터는 LT(L2)다.",
			"티어표, 파티 구성, 육성, 어떤 공명자를 뽑을지는 「커뮤니티 공략」(/ko/community/)에만 있습니다. 티어표 하나와 공명자별 공략 페이지가 있으며, 모든 평가와 추천은 이름이 밝혀진 플레이어의 것으로 링크와 그 플레이어가 플레이한 버전과 서버(중국 서버)가 붙어 있습니다. 다른 페이지는 평가나 추천을 인용하지 않습니다.",
			"공명자 페이지의 마지막 절 「세부 메커니즘」은 게임 텍스트에 없는 작동 방식(무엇이 도전 타이머를 멈추는지, 버프가 어떤 공격에 적용되는지)을 이름이 밝혀진 플레이어가 공략 영상에서 보여 준 대로 적습니다. 각 줄의 각주는 영상으로 연결되며 버전을, 출시 전 크리에이터 체험 서버에서 녹화된 경우에는 그 사실도 밝힙니다.",
			"모든 페이지에 Markdown 버전이 있다: 끝의 슬래시를 빼고 `.md`를 붙인다.",
		],
		pages: '페이지',
		home: '홈페이지: 각 색인 페이지. 색인 페이지가 모든 페이지를 나열합니다',
		full: '모든 페이지를 한 파일로 합친 것. 스토리의 각 막과 공명자 프로필(게임 텍스트)은 빠져 있으며 아래 페이지 목록에 있다',
		digest: '각 페이지의 답, 주의 사항, 날짜, 출처(본문 제외)',
		json: '모든 언어의 모든 페이지와 다른 이름(JSON)',
		otherLanguage: '이 색인의 다른 언어',
		more: '더 보기',
	},
};

/** UI labels for the facts shown on every page, in both outputs. */
export const LABELS = {
	en: {
		appliesTo: 'Applies to',
		caveat: 'Caveat',
		effectiveDate: 'Source dated',
		lastVerified: 'Last verified',
		aliases: 'Also written',
		sources: 'Sources',
		art: 'Art',
		artBy: 'Kuro Games, from the official site',
		markdown: 'Markdown',
		page: 'Page',
		otherLanguage: 'Other language',
		allPages: 'All pages',
		home: 'Home',
		pageList: 'list of all pages',
		unofficial: 'unofficial',
		sections: 'Sections',
	},
	'zh-TW': {
		appliesTo: '適用範圍',
		caveat: '注意事項',
		effectiveDate: '來源日期',
		lastVerified: '最後查證',
		aliases: '其他寫法',
		sources: '出處',
		art: '美術',
		artBy: '庫洛遊戲，取自官方網站',
		markdown: 'Markdown',
		page: '頁面',
		otherLanguage: '其他語言',
		allPages: '所有頁面',
		home: '首頁',
		pageList: '所有頁面清單',
		unofficial: '非官方',
		sections: '分類',
	},
	'zh-CN': {
		appliesTo: '适用范围',
		caveat: '注意事项',
		effectiveDate: '来源日期',
		lastVerified: '最后查证',
		aliases: '其他写法',
		sources: '出处',
		art: '美术',
		artBy: '库洛游戏，取自官方网站',
		markdown: 'Markdown',
		page: '页面',
		otherLanguage: '其他语言',
		allPages: '所有页面',
		home: '首页',
		pageList: '所有页面清单',
		unofficial: '非官方',
		sections: '分类',
	},
	ja: {
		appliesTo: '対象',
		caveat: '注意点',
		effectiveDate: '出典の日付',
		lastVerified: '最終確認',
		aliases: '別表記',
		sources: '出典',
		art: 'アート',
		artBy: 'Kuro Games、公式サイトより',
		markdown: 'Markdown',
		page: 'ページ',
		otherLanguage: '他の言語',
		allPages: 'すべてのページ',
		home: 'ホーム',
		pageList: 'ページ一覧',
		unofficial: '非公式',
		sections: 'セクション',
	},
	ko: {
		appliesTo: '적용 범위',
		caveat: '주의 사항',
		effectiveDate: '출처 날짜',
		lastVerified: '마지막 확인',
		aliases: '다른 표기',
		sources: '출처',
		art: '아트',
		artBy: 'Kuro Games, 공식 사이트에서',
		markdown: 'Markdown',
		page: '페이지',
		otherLanguage: '다른 언어',
		allPages: '모든 페이지',
		home: '홈',
		pageList: '페이지 목록',
		unofficial: '비공식',
		sections: '섹션',
	},
};

/** Format a Date (or date string) as YYYY-MM-DD. */
export function isoDate(d) {
	return new Date(d).toISOString().slice(0, 10);
}
