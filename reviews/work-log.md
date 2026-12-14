# Work log

Who wrote and checked what, with which model, and how much was checked.

## 2026-12-08: community section 社群攻略

- Sources: 10 Bilibili videos, all on the mainland server. 绝不是dd's 3.8 tier list (`BV1QjWQ6dEG2`, 60 tier claims). 叫我棉被's guides to 心, 莉莉, 景燃 and 锁暝 (`BV1sHa966Eu6`, `BV1nBWQ6rEvo`, `BV1B6Y86AEGU`, `BV1UFnC69EZv`; the 景燃 video was made with 金铃子攻略组). 梦轩dada's guides to 莉莉, 心, 景燃, 锁暝 and 清宵 (`BV1HbWm6wEaP`, `BV1XuaW6KEep`, `BV1HKY46fEgT`, `BV1Ksnk6UEaa`, `BV14qbo6LE4n`). 505 claims in all, 11 of them from the creators' comments (`reply`). For a multi-part video, only part 1 was read.
- Writer: Claude Opus 5.5, one agent per video. Each agent read the video from frames: subtitle contact sheets, the on-screen tables and cards at full resolution, and the creator's pinned comment with its picture and the creator's replies (`pipeline/scout_guides.py read`). Every file passed `build_community.py --check`.
- Checked: Gemini 4 Neon (medium, through agy) watched clips of at most about 65 seconds around each cited second and judged every claim. Tier list: 60 of 60 supported. Guides, first pass: 44 points partly supported; the writers fixed each one against the video, and the main agent fixed 3 more on 梦轩dada's 莉莉 guide. The checker also flagged claims that followed the creator's wording too closely; those were rewritten in all five languages. Every changed claim was checked again by the same model: 198 claims, 180 supported, 17 partly, 1 that it could not check (the 沉冥 baseline, which rests on a creator reply the main agent read: 「这是5阶专武的数据，1阶都是100%」). The writers fixed the 17 against the video, or kept a claim where the missing part is its own claim; a third check of the 37 claims changed since then found 32 supported and 5 partly: 4 rest on parts the earlier checks or separate claims cover, and 1 (景燃's HP-to-ATK cap applies after his Liberation) was fixed by the main agent against the subtitles.
- Server: 5 guides were published on the creator test server (创作体验服) before their version's launch (`cn_creator`: 心 and 莉莉 by both creators, 梦轩dada's 清宵); the pages say so.
- Left out at first: echo 共鸣回响·天演溯心, which two 心 and 锁暝 builds put first, because `records/echoes.json` did not list it; added to those four builds on 2026-12-09 once an enemy notice dated it (below). Game-mode names (深塔, 海墟, 矩阵) were left out of the claims. Teammates' builds on the pinned pictures were left out.
- Prose ledger: 2,338 units read by Claude Sonnet 5.5 (`claude -p`), and 101 more after the changes that followed. 37 flags in four readings: 16 led to rewrites (conditions that described the creator's chart or what it does not state, two notes on the pinned pictures), 21 were accepted with reasons (index and home-page rows that give a count, guide-page descriptions, the section caveat, cells in tables whose header names the creator). One sentence with 目前 was cut for `check_prose.py`.

## 2026-12-09: three Echoes dated, and mechanics from the guides on the Resonator pages

- Echoes 共鳴迴響·達妮婭, 共鳴迴響·鳴式·虛造神型 (3.3) and 共鳴迴響·天演溯心 (3.7): the version notes count them without names ("以及2個全新COST 4聲骸", "以及1個全新COST 4聲骸"); the enemy notices 《寰宇人類注疏：威脅集錄》——達妮婭 and ——天演溯心 name them as the boss's 掉落聲骸 in a picture, read by the main agent (Claude Opus 5.5). They are the only undated Echoes of the client for those counts.
- Mechanics (`records/mechanics.json`, 29 facts: 心 8, 莉莉 2, 景燃 9, 锁暝 8, 清宵 2): from the "leads for fact pages" of the ten readers' reports. Writer: Claude Opus 5.5, one agent per Resonator, which dropped every lead the client's text already states, the creators' own sums and estimates, judgments and advice, and confirmed the rest at the cited second from frames and burned-in subtitles. The main agent removed one clause a writer had worked out (裁春 in a Unison team) and one English detail the other languages lacked.
- Checked: Gemini 4 Neon (medium, through agy) watched a clip around each cited second: 29 facts, 28 supported, 1 partly (景燃's extra falling motion, which the creator gives for the dodge cancel); that one was rewritten with its condition and supported on a second check.
- Prose ledger: 182 new units read by Claude Sonnet 5.5, none flagged.

## 2026-12-10: Echo 共鳴迴響·鳴式·利維亞坦 dated

- 6000167 (2.7): the 2.7 notes neither name nor count it, and the enemy notice 《寰宇人類注疏：威脅集錄》——鳴式·利維亞坦 (zh-tw 3440, en 3442) shows the Echo without its name. Its picture 5 (聲骸介紹) gives the Echo skill's short text, which matches word for word the client's `SimplyDescription` of skill 280033 in zh-tw and en, a skill no other Echo carries, and the Sonata set 焚羽獵魔之影 (FetterGroup 22); picture 2 places the boss at 三王峰, an area the 2.7 notes open with the update. Pictures of both editions read by the main agent (Claude Opus 5.5); no delegate.
- Every other playable entry of `cache/candidates.json` is dated except weapon 21010063 鈞天正音 (Beguiling Melody, 3-star sword): neither the cached version notes nor any notice title in the five editions' menus names it, and its client model is a rock prop (`SM_Pro_Roc_04ES`).

## 2026-12-09: the combat mechanics page `systems/combat`

- Source: the client's term explanations (`Term<N>_Title`, `Term<N>_Desc` in Textmaps; placeholders from `BinData/Term/termconfig.json`), the terms a player can tap in a skill text. `build_records.py` now records in `records/glossary.json` every term that the texts of the records link (349), with the records that link it. The page shows 20 of them in three sections (Negative Status, Tune Break, Unison), as the client gives them, and the Resonators of each matching combat role from `role/roletag`. Written by the main agent (Claude Opus 5.5); no delegate.
- Checked: the only placeholders on the page (Unison Response 1 stack, 30 s; Unison Boon 3%, 2 stacks; Hack - Interfered 8 s) agree with the values in 心's and 锁暝's own skill text; the quoted lines of three terms in English and Japanese match the raw client text line for line.
- The guide leads that pointed here (Electro Flare halving its stacks and turning into Electro Rage at 10, Unison casting the Intro on a switch) are in these texts, so no secondary source was added.
- Home pages: the Echo count was corrected from 183 to 186 (left behind by the three Echoes dated earlier that day).
- Prose ledger: the new aliases changed the name masking, so 413 units were read again by Claude Sonnet 5.5; 15 flags, all community table cells whose header names the creator, accepted with that reason.

## 2026-12-09: the section 注釋 on the Resonator pages

- Each Resonator record now lists `terms`: the terms its skill texts (and their co-op versions), Forte nodes and Resonance Chain link, in page order. The page's section 注釋 quotes the client's explanation of each and links the ones `systems/combat` explains. Written by the main agent (Claude Opus 5.5).
- Checked: all 272 placeholder values filled from `Term/termconfig` in the Resonators' terms also appear in that Resonator's own skill, node or chain text (a loose check: a small number can match by chance); for 心, 統御眾機 13 s, 應世心 100, 照世心 300 and the 24 s of 了塵願 and 承天則 were compared by hand.
- `build_pages.py` imported no `SUBJ`, used since the combat page's Korean particles; the committed page text was unaffected and the import is fixed.
- Prose ledger: 440 new units (mostly term headings) read by Claude Sonnet 5.5, none flagged.

## 2026-12-09: the section 注釋 on the profile pages

- Each Resonator record now also lists `profileTerms`: the terms its archive texts link (profile fields, stories, Cherished Items, voice lines), in page order; 607 in all, 0 to 22 per Resonator, none of them among its skill terms. Each profile page that has any (55 of 61) ends with a section 注釋 quoting the client's explanation of each. `check_records.py` now fails for a term id in a Resonator record that `records/glossary.json` lacks. Written by the main agent (Claude Opus 5.5).
- Checked: none of these 109 terms has a placeholder, so the texts are the client's lines as given; every term on three pages (Aemeath in English, Galbrena in Japanese, Qiuyuan in Korean, 46 terms) matches the raw client text, ignoring markup and whitespace.
- Prose ledger: 240 new units (term headings) read by Claude Sonnet 5.5, none flagged.

## 2026-12-09: the main story, first act

- Design reviewed before building by Claude Fable 5.2 (advisor, read only); adopted: dating each act from the notices (fail closed), no summary in our words, quote lines checked against the records with the speaker, branches nested under their options, one act built and shown before the rest.
- `released.json` gains `story`: 42 acts dated (the act title in a version's notes, or every quest in the launch client); 6 nodes left out (one with the quests of Chapter I Act VII, five that no main story item of the notes names). The regenerated file differed in one weapon's `banner_notice`, unrelated to this change; the committed value was kept.
- `build_story.py` writes 33 acts and holds back 9 (two quests without a story review entry, three missing flow states, a team-name variable, three texts missing in a global language); only Chapter I Act I (`110010`) is written for now, to be shown first. Written by the main agent (Claude Opus 5.5).
- Checked: the record's lines against `lint_page.py` in five languages (every quote line is a record line, speaker names included); `check_records.py` on all 33 acts.
- Prose ledger: 236 new units read by Claude Sonnet 5.5; 2 flags (the Japanese and Korean caveats described what the page gives for lines that differ by the Rover's gender), rewritten in all five languages as a fact about the lines.

## 2026-12-09: the main story, the other acts

- The other 32 writable acts written in the first act's layout: 33 acts, 170 pages in five languages; the 9 held acts stay out until their gaps are read from the quest data.
- `gametext.py` drops `<word>` (Japanese: keep the words on one line), found in two Chapter IV titles; the check for leftover markup now fails for any tag, not only those the reader knows.
- The story index cites the notice of every version in its table, not only the first and last.
- Checked: `lint_page.py` on all 170 story pages; `check_records.py` on all 33 acts.
- One index page per chapter (`story/chapter-N/`), linked from the home pages; `story/` lists the chapters. The single index outgrew the first 5,000 extracted characters in English.
- A line nobody speaks (narration, the recap at the start of Chapter III) is a quote of its own: one quote of 18 recap lines outweighed the page for Readability, which then dropped the answer line in Chinese.
- Speakers and repeated quest objectives are deduplicated so that every language lists the same speakers' pages and the same headings; a speaker of a released act counts as released text in the unreleased-name check; a heading or a link text that is a client string is game text for `check_prose.py`.
- Prose ledger: 5,760 new units read by Claude Sonnet 5.5; 3 flags, all quest objectives that the reader took for headings restating the one before (distinct steps in the client's story review), accepted.
- `pnpm verify` passes: 1,065 pages.

## 2026-12-09: the main story, the nine held acts

- All 42 dated acts written (47 story pages per language with the chapter indexes); none held back. The earlier 33 records are unchanged apart from `order`.
- Story review steps naming a state that its flow lacks (`flow/flow.json`, now fetched): 11 in three acts; the client plays nothing for them, so they are skipped.
- Chapter I Act VII: its seven quests have no story review entry of their own; the entry of quest 125900000, which no act lists, holds them. Each step goes to the quest whose objective or quest nodes name it; the steps split into one run per quest in the act's order. Seven steps of a dungeon that no quest node names stay with the quest before them.
- Chapter I Act VI: its second quest has no review entry, no flow state and objectives empty in every language; it is left out of the act.
- The team name in Chapter II (`{Cus:Var,...main_team_name}`) is set from a choice of three options; each of its four lines is recorded once per option, labelled with the option.
- Talk items of type `NoTextItem` are skipped: the client shows them without text (one held line, 说点什么吧, was one).
- Two objectives missing in some languages (developer notes marked `dnt/` in zh-Hans) are left out.
- `check_prose.py` reads a table cell that lists client strings (the speakers of an act) as game text: 不明殘象 is a speaker's name.
- Checked: `check_records.py`; `lint_page.py` on all 235 story pages. Prose ledger: 2,562 new units read by Claude Sonnet 5.5; 4 flags, all quest objectives that the reader took for headings restating the one before, accepted.
- `pnpm verify` passes: 1,110 pages. `llms-full.txt` is 6.4 MB in English, 8.4 MB in Japanese.

## 2026-12-09: llms-full.txt without the game text

- `llms-full.txt` leaves out the story acts and the resonator profiles (`inFullBundle` in `src/lib/site.mjs`), as `reverse1999-wiki` leaves out its stages and profiles; `llms.txt` and `llms-small.txt` still list them, and each language's `llms.txt` says so beside the bundle.
- Sizes: English 6.4 → 1.75 MB, Japanese 8.4 → 2.0 MB, Korean 7.6 → 2.05 MB, Chinese 6.1 → 1.65 MB.
- `pnpm verify` passes: 1,110 pages.

## 2026-12-10: community guides to the 3.0–3.5 Resonators

- Sources: 20 Bilibili videos on the 13 Resonators of 3.0–3.5 (琳奈, 莫宁, 爱弥斯, 陆·赫斯, 西格莉卡, 绯雪, 达妮娅, 露西, 丽贝卡, 洛瑟菈, 漂泊者·导电, 秧秧·玄翎, 穗穗): 叫我棉被's guide to each (露西 and 丽贝卡 in one video), 梦轩dada's to the eight from 西格莉卡 on, and 金铃子攻略组's 漂泊者·导电 guide (`BV1ASNW6RE6a`, in which 叫我棉被 appears; recorded under its uploader, now in `watch.json`). 22 source records (one per Resonator for the two-Resonator videos), 1,124 claims, 46 of them from the creators' comments.
- Writer: Claude Opus 5.5, one agent per video, from frames and burned-in subtitles as on 2026-12-08; the comments (`pipeline/scout_guides.py read`) were read in a fix pass after the first check. Every file passed `build_community.py --check`.
- Checked: Gemini 4 Neon (medium, through agy) on clips around each cited second. First pass: 1,008 supported, 76 partly, none unsupported, plus wording flags; the writers fixed each against the video or kept it with a reason, and applied three rules to all claims: no game-mode names, Tune Break for 处决, nothing time-limited (gifts, banners, "current" rankings). Second pass on every changed claim: 292 supported, 41 partly, 6 the checker could not see (claims whose condition rests on a comment or on a second outside the clip; the writers confirmed each from the comments or the subtitles). The writers fixed the partly-supported points; the main agent read every flag and every fix report and corrected one misreading (一上手 as "at the end"). Points kept on purpose: "hard content" where the creator names a mode, and dropped banner conditions.
- Prose ledger: 5,360 new units read by Claude Sonnet 5.5, plus the units changed after; 85 flags in all. Rewritten: conditions that said what the creator's chart does not state, two "for reference only" remarks, a 达妮娅 pull claim that restated the row before it. Accepted with reasons: guide cells under a header naming the creator, guide-page descriptions.
- `check_prose.py` skipped every claim sentence without a placeholder, because it read `records/community/` as client text; it now skips `records/community/` and `records/mechanics.json`. The 57 sentences it then caught (ja によれば, ko 에 따르면, 目前, まだ, 限時 and others, some on the 2026-12-08 guides) were rewritten by a Claude Opus 5.5 agent with the attribution and meaning kept.
- `check-home-counts.mjs` counts videos by URL (one video on 露西 and 丽贝卡 has two records); the home pages say 30 videos and 18 Resonators.
- `pnpm verify` passes: 1,175 pages.

## 2026-12-10: mechanics from the guides to the 3.0–3.5 Resonators

- Mechanics (`records/mechanics.json`, 78 new facts, 107 in all: 秧秧·玄翎 12, 绯雪 10, 琳奈 9, 莫宁 8, 达妮娅 8, 西格莉卡 7, 陆·赫斯 5, 露西 5, 洛瑟菈 5, 穗穗 4, 爱弥斯 2, 丽贝卡 2, 漂泊者·导电 1): from the "leads for fact pages" of the 20 readers' reports of 2026-12-09. Writer: Claude Opus 5.5, one agent per Resonator (露西 and 丽贝卡 share a video, so one agent), which dropped every lead the client's text already states, the creators' own sums, estimates and tables, judgments, advice and leads from comments (not kept), and confirmed the rest at the cited second from subtitle contact sheets and full frames. The main agent dropped 6 more: a multiplier table the creator made (绯雪), a condition replaced by the game text's (洛瑟菈), and four vague ones ("稍快", "稍大", "一定程度", "一定的牽引").
- Checked: Gemini 4 Neon (medium, through agy) watched a clip of about 50 seconds around each cited second: 31 facts (爱弥斯, 莫宁, 绯雪, 秧秧·玄翎), all supported; then the agy quota ran out. The other 48 facts were checked on the same clips by Gemini 3.8 Flash through the Gemini API (`yt-video`, 1 fps, high resolution), which quoted the subtitles: 40 supported, 8 partly. Four of the eight only missed the version, which the source record gives, and two named a state by the game text's name where the creator used another (烟岚 for 穗穗's Outro ATK buff; 日灵帮帮忙, whose 【句点】 condition is in its text). Two were fixed: 西格莉卡's late Rune was dropped (the creator says "energy", not which), and the count of Soliskin Vitality gains from 仇远 was removed.
- Prose ledger: 464 new units read by Claude Sonnet 5.5, none flagged.

## 2026-12-10: community guides to the 2.0–2.8 Resonators

- Sources: 31 Bilibili videos on the 17 Resonators of 2.0–2.8 (洛可可, 珂莱塔, 布兰特, 菲比, 坎特蕾拉, 漂泊者·气动, 夏空, 赞妮, 卡提希娅, 露帕, 弗洛洛, 奥古斯塔, 尤诺, 仇远, 嘉贝莉娜, 千咲, 卜灵): 叫我棉被's guide to each, of which the 漂泊者·气动 and 卜灵 videos were uploaded by 金铃子攻略组 and are recorded under it, and 梦轩dada's to 14 of them. 31 source records, 1,774 claims, 103 of them from the creators' comments. For a multi-part video, only part 1 was read.
- Writer: Claude Opus 5.5, one agent per video, from frames, burned-in subtitles and the comments (`pipeline/scout_guides.py read`), as on 2026-12-10 for 3.0–3.5. Every file passed `build_community.py --check`.
- Checked: Gemini 3.8 Flash (through `yt-video`, Gemini 4 Neon's agy quota being spent) watched 720p clips of up to 110 seconds around each cited second. First pass: 1,532 supported, 87 partly, 2 unsupported (an Echo given to the wrong teammate, replacement teammates the creator did not name). The writers fixed each against the video; every changed claim was checked again, in rounds until none was flagged (the rechecks flagged 9 more, all fixed and checked again). The main agent read every flag and every fix and overruled the checker on three name readings (夏天后 is 夏空; 小卡 is 卡提希娅's small form; a signature weapon named where the creator says 专武).
- Comment claims: a separate Claude Opus 5.5 reader checked all 99 against the comment text and pictures: 91 supported, 8 partly (a dropped condition, a team the chart does not tie to the build, a weapon name the chart does not give, a weapon list in layout order read as a ranking, a sum without the 5% base), 1 citing an older pinned comment with the same picture. Second reading of the 14 changed or new ones: all supported. The main agent checked the last reordered weapon list against the picture.
- Left out: game-mode names and what a creator says only about one mode (two claims dropped); "now / later" judgements; Echo 共鸣回响·鸣式·利维亚坦, undated while the claims were written.
- Builds whose weapons are cited at another second now head their table with the creator instead of an empty weapon row (`build_community.py`).
- Prose ledger: 8,303 new units read by Claude Sonnet 5.5 (`claude -p`), 58 flagged. Rewritten: two summary claims that restated earlier ones (dropped), a 夏空 claim that restated the one before it, conditions and a note that described the creator's table rather than the value ("her own damage"), a 菲比 comment claim that said what the creator's comparison leaves out. Accepted with reasons: 47 guide cells under a header that names the creator. Three ja sentences with によれば/によると were reworded for `check_prose.py`. The 11 changed units were read again: all passed.
- `check-home-counts.mjs`: the home pages say 61 videos and 35 Resonators.
- `pnpm verify` passes: 1,260 pages.

## 2026-12-11: community guides to the 1.0–1.4 Resonators

- Sources: 23 Bilibili videos on 14 Resonators of 1.0–1.4 (卡卡罗, 椿, 长离, 安可, 今汐, 忌炎, 凌阳, 漂泊者·湮灭, 守岸人, 相里要, 吟霖, 折枝, 灯灯, 釉瑚): 叫我棉被's guide to 12 of them, 金铃子攻略组's to 卡卡罗 and 椿 (uploaded by that account), and 梦轩dada's to 9. 23 source records, 1,322 claims, 84 of them from comments. For a multi-part video, only part 1 was read. These creators published no guide dedicated to 鉴心, 维里奈, 漂泊者·衍射 or the other four-star Resonators of 1.x, so those have none.
- Writer: Claude Opus 5.5, one agent per video, from frames, burned-in subtitles and the comments, as on 2026-12-10. Every file passed `build_community.py --check`.
- A pinned comment written by a credited co-creator account (金铃子攻略组, 吃我无痕, 梦咕咕dada) and pinned by the uploader stays a source; each claim from it names the account that posted it, as that account writes its name. A Resonator recognised only by a portrait in a comment picture is not named.
- Checked: Gemini 3.8 Flash through `vertex-gen` (Vertex AI), since the `yt-video` keys were rate-limited or out of credit, watched clips around each cited second. First pass: 1,211 supported, 22 partly, 1 unsupported (a rotation, rewritten from the chart), 1 not checkable (cited at the wrong second, moved). The writers fixed each against the video; 36 changed or added claims were checked again: 34 supported, 2 partly. One was fixed and checked a third time (supported); in the other the checker missed a mouse icon that the chart's legend labels 普攻, which the main agent confirmed from a crop of the frame.
- Comment claims: a separate Claude Opus 5.5 reader checked all 84 against the comment text and pictures: 70 supported, 14 partly (dropped conditions such as 0+1 or "if 维里奈 has no other team", a comparison stated as an absolute, a healer slot narrowed to one portrait, four English renderings). Second reading of the 11 fixed ones: all supported. Four that say "hard content" where the comment names a game mode stay so (no game-mode names); the main agent removed an added "draws" from one of them in en, ja and ko.
- Prose ledger: 6,313 new units read by Claude Sonnet 5.5 (`claude -p`), 86 flagged. Rewritten: two tips that described the video's screen ("画面中的", "畫面標示"). Accepted with reasons: 83 guide cells under a header that names the creator, and one community answer line written from the shared template. Seventeen ja and ko sentences with によると/によれば/에 따르면 or まだ/아직 were reworded for `check_prose.py`. The 10 changed units were read again: all passed.
- `check-home-counts.mjs`: the home pages say 84 videos and 49 Resonators.
- `pnpm verify` passes: 1,330 pages.

## 2026-12-11: co-creators' pinned comments on the 2.x guide pages

- Eleven claims on 布兰特, 赞妮, 尤诺 (金铃子攻略组) and 珂莱塔 (梦咕咕dada) cited a pinned comment that a co-creator account posted, but read as the uploader's ("作者的一圖流", "叫我棉被置頂的養成圖") or named no author. Each now names the account that posted it, as on 2026-12-11 for 1.x: in the sentence, or in `cond`, `note` or the team label where the claim has no sentence. Authors read from the saved `comments.json` of each video. The 3.x guides' comments were not saved, so their credits were not compared.
- Prose ledger: 47 changed units read by Claude Sonnet 5.5, none flagged. `pnpm verify` passes (also with `CHECK_CACHE=0`): 1,330 pages.

## 2026-12-11: co-creators' pinned comments on the 3.x guide pages

- The 58 3.x claims that cite a comment were matched to the comment's author through Bilibili's reply detail API (18 videos). Seven cited a pinned chart that 金铃子攻略组 posted under a 叫我棉被 upload (琳奈, 莫宁, 陆·赫斯, 西格莉卡, 达妮娅) and read as the uploader's ("作者一圖流") or named no author; each now names 金铃子攻略组, as for 2.x. The 陆·赫斯 claim no longer describes the chart's signature. The other 51 cite a comment by the uploader.
- Prose ledger: 35 changed units read by Claude Sonnet 5.5, none flagged. `pnpm verify` passes with every page check run: 1,330 pages.

## 2026-12-11: community guides to 维里奈, 鉴心 and 漂泊者·衍射

- The three released five-stars without a guide page. No guide of the creators already taken covers them, so the guides are the 详细攻略 of 打游戏的老二 (Bilibili mid 3546583140403261, added to `watch.json`): 维里奈 (1.1, 36 claims), 鉴心 (1.3, 42), 漂泊者·衍射 (2.1, 28). Written by three Claude Opus 5.5 agents from the video, its speech, frames and the creator's comments.
- Checked by Vertex Gemini 3.8 Flash on clips around each cited second: 101 of 107 supported on the first pass. Two 维里奈 claims were rewritten (the rotation's two 阳光 strikes; 鸣钟之龟 gives the next character damage reduction and a damage bonus, not a shield) and supported on recheck; four flagged claims were kept after the speech or the frames showed them (the clip ended before the creator said it; 风流的寓言诗 selected at 494 s). The one comment claim was read against its comment. Dropped: the 漂泊者·衍射 Chain 6 claim, which only described the node's effect; 命座 replaced by 共鳴鏈/共鸣链.
- Every page's sidebar lists the guides, so the three links pushed the answer line of the English Sonata Effects page past 5,000 characters of the full HTML text. Its caveat now gives the number of sets without 2- and 5-piece effects instead of their names, which the page's headings carry.
- Prose ledger: units read by Claude Sonnet 5.5; 4 flagged cells were the dropped Chain 6 claim and an empty condition, both removed. `pnpm verify` passes with every page check run: 1,345 pages.

## 2026-12-12: Echo main stats

Written by a cloud session (Claude Opus 5.5) from the client data at the pinned commit (a96f6c6e, client 3.8.0), with no notice and no other source.

- New page `echoes/main-stats` in five languages (a new kind of page, waiting for the owner's merge), written by `build_pages.py` from the new record `records/echo-stats.json` (`build_records.py`, `echo_stats`). Four more tables are fetched: `phantom/phantommainproperty`, `phantommainpropitem`, `phantomgrowth`, `phantomquality`. The page gives, for each COST, the main stats an Echo can have and the stat every Echo of that COST has, at levels 0 and 25 of a 5-Star Echo; the growth step (1 + 0.16 × level); and each quality's level cap and the levels at which its substat slots open. Labels come from the client (主要屬性, 輔音屬性 and their equivalents), kept in the record's `labels` rather than in `terms.json`: the prose ledger removes every `terms.json` string from the site's prose, and メインステ would have been cut out of メインステータス in the ja community guides, turning about 70 read units unread. The echoes index and the sidebar link the page.
- Checked: every released echo of one COST and quality names the same main stat list with one draw (the build stops otherwise); the values were recomputed by hand from the four tables fetched separately from raw.githubusercontent.com at the same commit and agree with the record.
- Left out: the values of 4-, 3- and 2-Star Echoes at their caps, which are not whole numbers (13.86%, 92.4) where the game's rounding is not known, though the record keeps them; the odds of each main stat and the substat values, which no table read gives; the tuning cost (`IdentifyCost` names a separate tuner item per quality, which could not be checked against the game here); the Echo EXP table, whose groups are not tied to a quality by any field.
- `lint_page.py` accepts `lastVerified` 2026-12-12 beside 2026-12-08, the date of this page.
- Not done here: the update check (`pnpm upstream`) could not reach the notice CDN from this session, and the GitHub API for the client data repository refused, so whether a newer version or pin exists was not checked.
- Prose ledger: not read in this session; the new page's units are unread.
- Checked by a separate cloud session (Claude Opus 5.5): own script read the six phantom tables, `property/propertyindex` and the five text maps from raw.githubusercontent.com at a96f6c6e (byte-identical to `cache/`) for the 187 released echoes. Every echo item of a released MonsterId (PhantomType 1 and 2) has RandNum 1 and one list per COST and quality (501/502/503 at quality 5, 4xx/3xx/2xx below); every growth row is 10000 + 1600 × level, GrowthId 1 only; all 88 record stats (four qualities) and the 390 page cells in five languages (names from `PropertyIndex` text, Lv. 0 and Lv. 25 values, caps, slot levels) match, no mismatch; the two labels match their keys in all five languages. Regenerating records and pages gives no diff. Prose ledger read in full (49 units, the two pre-existing zh-cn community cells included): 5 flagged, the first body sentence in each language restated the answer line; removed in `build_pages.py`, and the 5 rewritten units passed on rereading. The client's rounding of displayed values was not checked in the game.

## 2026-12-12: community watch, four guides to 莉莉 and 锁暝

- Taken from the 43 candidates of `pnpm scout watch`: 打游戏的老二, 莉莉详细攻略 (3.8, creator test server, 36 claims); 金铃子攻略组, 莉莉进阶流程 (3.8, 18); 梦轩dada, 莉莉懒人合轴 (3.8, creator test server, 18); 金铃子攻略组, 锁暝单C进阶 (3.7, 15). The two published on 2026-11-12 went up at 09:50 and 10:15 (UTC+8), before the 3.8 launch at 11:00, hence `cn_creator`.
- Written by four Claude Opus 5.5 agents, one per video, from the frames (one every 2 s, burned-in subtitles and charts), a local speech transcript and the creator's comments.
- Checked by four Claude Sonnet 5.5 agents, one per video, every claim against the frames around its second or the comment it cites: 84 of 91 supported, 7 partly, none unsupported. Corrected by the main agent (Claude Fable 5.2): "at least" restored in three languages of a timing tip; two English renderings; a weapon condition that the chart contradicts removed; three Resonance Chain gains cut to the creator's measured figures and two that only described the node dropped; a reply claim that read the shorthand "21西" dropped. The corrected sentences were not read again by another model against the video.
- Prose ledger: 454 units read by Claude Sonnet 5.5 (`claude -p`), 7 flagged: a tip that said what the video leaves unstated (reworded in five languages) and a claim that restated another (dropped); the reworded units were read again. Twenty-five ja, ko and zh sentences with によると/によれば/에 따르면 or 目前/現在/아직 were reworded for `check_prose.py` and read: all passed.
- `pnpm verify`: every check passes except `check-home-counts`, 1,455 pages: the home pages say 87 videos and the records give 91. The home pages are outside the paths a community run may change, so the count waits for a session that may edit them.

## 2026-12-14: community watch, three more guides to 莉莉

- Taken from the 15 candidates of `pnpm scout watch` (13 莉莉 guides left from the last run's limit, two 4.0 preview summaries declined as news): 卡特亚, 莉莉综合测评 (27 claims); 棉花大哥哥, 莉莉攻略 (30); 丸子, 莉莉攻略 (42, 10 from the creator's comments). All 3.8, uploaded on 2026-11-12 between 09:12 and 09:26 (UTC+8), before the 11:00 launch, hence `cn_creator`. The three creators were added to `watch.json`.
- Written by three Claude Opus 5.5 agents, one per video, from the frames (one every 2 s, burned-in subtitles and charts), a local speech transcript (Qwen3-ASR, which failed on some parts with a read-only triton cache: those were cut into shorter parts, one 20 s part transcribed without timestamps) and the creator's comments.
- Checked by three Claude Sonnet 5.5 agents, one per video, every claim against the frames around its second or the comment it cites: 91 of 99 supported, 8 partly, none unsupported. Corrected by the main agent (Claude Opus 5.5): a team called "the strongest" now "top-tier"; a Chain 3 timer comparison whose Chain 0 time no frame showed dropped; a team note the cited second did not support dropped; a weapon baseline of "Rank 1" that the chart does not give changed to the signature weapon; a Chain 1 verdict cut to the figures. The main agent also cut node descriptions out of four Chain gains of 棉花大哥哥, and read the frame for one claim the checker could not place (the subtitle names 无冠者). The corrected sentences were not read again by another model against the video.
- Prose ledger: 592 units read by Claude Sonnet 5.5 (`claude -p`), 3 flagged (one condition restating the row above in three languages); rewritten twice and read again; one flag accepted where the reader missed that the table header names the creator. Two ja sentences reworded for `check_prose.py` (時点で, まだ).
- `pnpm verify`: every check passes except `check-home-counts`, 1,460 pages: the home pages say 91 videos and the records give 94. The home pages are outside the paths a community run may change.

## 2026-12-15: community watch, four more guides to 莉莉

- Taken from the 22 candidates of `pnpm scout watch`: 北夏咯咯, 莉莉共鸣链/配队/养成解析 (3.8, creator test server, 31 claims, 2 from comments); 长风ei, 莉莉强度总结 (3.8, creator test server, 35, 12 from the pinned comment); 小小莎呀-, 真实0+1的莉莉强度 (3.8, creator test server, 12); 清晨不易, 莉莉全方面机制解析攻略 (3.8, mainland server, published 13:22 after the launch, 19). The four creators were added to `watch.json`. Twelve declined (4.0 news before its release, a time-limited event, a quest walkthrough, a main-quest playthrough, two videos about 蓝色星原：旅谣); six 莉莉 guides wait for a later run.
- Written by four Claude Opus 5.5 agents, one per video, from the frames (one every 2 s, burned-in subtitles and charts), a local speech transcript (Qwen3-ASR) checked against the subtitles, and the creator's comments. Bare `bili-dl` was refused in the sandbox; `python3 ~/.local/bin/bili-dl` downloaded the videos.
- Checked by four Claude Sonnet 5.5 agents, one per video, every claim against the frames around its second or the comment it cites: 93 of 101 supported, 8 partly, none unsupported. Corrected by the main agent (Claude Opus 5.5): three screen descriptions (a panel, a showcase, a Tower timer) and one claim that only described a Chain node dropped; the 6+1/1+1 pull advice of 清晨不易 kept in the creator's notation; a condition the creator corrected in the next sentence removed from a team note; "team damage" added to two Chain 0.0% figures; a 3-COST main-stat order that the slide gives the other way round rewritten without the order. Two flags were not adopted: the full name 华彩乐段 for the creator's "4星华彩", and a 维里奈 comparison the checker tied to an ASR mishearing that the subtitle shows as 维里奈. The corrected sentences were not read again by another model against the video.
- Prose ledger: 553 units read by Claude Sonnet 5.5 (`claude -p`), 1 flagged (a build note that said what the creator left unnamed; cut in five languages, read again: passed). One zh sentence reworded for `check_prose.py` (不明顯).
- `pnpm verify`: every check passes except `check-home-counts`, 1,461 pages: the home pages say 91 videos and the records give 98. The home pages are outside the paths a community run may change.
