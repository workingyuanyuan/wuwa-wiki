# Pipeline: records from the pinned client data

Read this before running a script in this folder or changing a record. The game's facts, names and own text come from the datamined global release client in `github.com/Arikatsu/WutheringWaves_Data`, at the commit in `records/pins.json`. No file of that repository is committed: `cache/` (git-ignored) holds the copies, `records/` the facts and the text the pages show.

## Commands, in order

```
python3 -I pipeline/fetch_data.py       # the tables and text maps the builder reads -> cache/arikatsu/<commit>/ (skips cached files; --list prints the paths)
python3 -I pipeline/build_records.py --candidates-only  # cache/candidates.json for this pin, without changing records/
python3 -I pipeline/released.py         # records/released.json from records/versions.json, the launch client and released-extra.json (--report: what it left out)
python3 -I pipeline/build_records.py    # build from the newly dated ids, including new Resonators and weapons
python3 -I pipeline/build_lookup.py     # records/enemies.json and records/materials.json (after released.py and build_records.py; --report: what it left out)
python3 -I pipeline/build_story.py      # records/story/ from the cache, for the quest tree nodes in records/released.json "story" (--acts <ids> for some; --report counts)
python3 -I pipeline/damage.py records    # records/damage.json, the client's numbers behind the damage formula
python3 -I pipeline/check_records.py    # acceptance check of records/ (no network)
```

`fetch_data.py` exits 2 when a file could not be fetched; `build_records.py` exits 1 when a text or table could not be read as expected and then writes nothing; `check_records.py` exits 1 on any problem and prints the counts. `build_records.py` prints a `warning:` line for every text it left out (below) and every id of `released.json` the client has no playable entry for.

## Fail closed: `records/released.json`

`build_records.py` writes an entity record only for an id listed in `records/released.json` (written by `released.py` from the notices, the launch client and `released-extra.json`):

```json
{"resonators": {"1402": {"version": "1.0", "date": "2024-05-23", "notice": "<url>"}}, "weapons": {...}, "echoes": {...}, "sonatas": {...}}
```

Keys are the client's ids as strings: resonator `roleinfo.Id`, weapon `weaponconf.ItemId`, echo `phantomitem.MonsterId`, Sonata set `phantomfettergroup.Id`. A missing file, invalid JSON or a file that lists no id writes no entity record and removes those in `records/` (`terms.json` and `cache/candidates.json` are still written). A Rover record holds only the forms (role ids) that are listed. An echo record names only the Sonata sets that are listed.

`cache/candidates.json` lists every resonator, weapon, echo and Sonata set the client holds, with English and Traditional Chinese name, rarity, the fields below and `playable`; `released.py` requires its pin to match `records/pins.json` and the game version to match the latest patch notes. A new Resonator or weapon needs both notice names on the same playable entry. The first five-star banner is looked up within the release version and item kind using either English or Traditional Chinese, since an edition can lack that banner. A translation that first appears in a rerun cannot displace the original banner. `playable` does not mean released: the client carries entries ahead of their release.

## Playable entries and trial or test copies

| Kind | Playable when | Other entries in the client |
| --- | --- | --- |
| Resonator (`role/roleinfo`) | `RoleType` 1 and `IsTrial` false | `RoleType` 2 (echo-form and event characters), 3 (finishing-attack Rover copies 9990/9991), 4 and 5 (trial and story copies, `IsTrial` true, often `ParentId` = the playable id) |
| Weapon (`weapon/weaponconf`) | `IsShow` true (all 125 at this pin) | trial weapons live in another table (`trial_role/trialweaponinfo`), not read |
| Echo (`phantom/phantomitem`, one per `MonsterId`) | `PhantomType` 1 and `ParentMonsterId` 0; one item per quality (`QualityId` 2–5) | `PhantomType` 2: event and mode copies (one quality, other skills); `ParentMonsterId` ≠ 0: a Phantom appearance of another echo |
| Sonata set (`phantom/phantomfettergroup`) | at least one playable echo carries it | — |

Resonators that share skill set, Resonance Chain group and attribute are one record: the Rover's male and female form of each attribute (`rover-spectro` 1501/1502, `rover-havoc` 1604/1605, `rover-aero` 1406/1408, `rover-electro` 1309/1310). Their stats and ascension costs are the same (the builder checks); names, archive and voice actors are per form.

## Records

All text values are `{"en", "zh-tw", "zh-cn", "ja", "ko"}` (client folders `en`, `zh-Hant`, `zh-Hans`, `ja`, `ko`), except a text that depends on the Rover's gender: `{"male": {five languages}, "female": {five languages}}`.

- `records/resonators/<slug>.json`: `ids`, `slug` (official English name, lower case, hyphens: `yangyang`, `yangyang-xuanling`, `rover-havoc`), `names`, `forms` (Rover only: id, body `MaleM`/`FemaleM`, the form's own names, which the client does not always give alike), `rarity` (4/5), `attribute` and `weaponType` (id and names), `tags` (the combat roles of `role/roletag`, with descriptions), `stats` (`labels`: HP, ATK, DEF, Crit. Rate, Crit. DMG, Energy Regen with kind flat/percent; `levels`: level 1, each ascension level before and after, level 90; HP/ATK/DEF have `value` = base × growth ratio, exact, and `shown` = the integer below it; the percent stats have `value` in percent), `ascension` (rank, level it happens at, new max level, materials with counts), `skills` (id, `type` and `typeNames` from `skill/skilltype`, `name`, `text`, `summary` = the client's short form where it differs, `coopText` = the co-op version where it differs, `treeNode` in the Forte panel, `levels` = the scaling table: one row per label, one value per level up to `maxLevel`, a value is a five-language text when the client gives a format such as `{0}s`, `upgrade` = materials per level; for a one-level skill, level 1 is the cost to unlock it), `statNodes` (the Forte panel's stat bonuses: name, text, property, parent nodes, materials), `chain` (Resonance Chain nodes 1–6: name, text, Waveband cost), `archives` (one per form: `profile` = birthday, gender, birthplace, affiliation, introduction, resonance ability, Resonance Evaluation Report, Overclock Diagnostic Report, `voiceActors` per voice language `zh`/`ja`/`ko`/`en` with the name as each text language writes it; `stories`; `cherishedItems`; `voiceLines` with `type` personal or battle)), `terms` (ids of the glossary terms that the skill texts, their co-op versions, the Forte nodes and the Resonance Chain link, in the order the page shows them), `profileTerms` (the same for the archive texts: the first form's profile fields and stories, then each form's voice lines, in the order the profile page shows them).
- `records/weapons.json`: `id`, `slug`, `names`, `rarity`, `type`, `mainStat` and `secondaryStat` (property, kind, `ratioOfBase`, `levels` with `value` and `shown`: flat values floored, percent values truncated to one decimal), `passive` (name and text per rank 1–5), `ascension` (rank reached, at level, materials incl. Shell Credit).
- `records/echoes.json`: `id` (MonsterId), `itemIds` per quality, `slug`, `names`, `cost`, `class` (`phantom/phantomrarity`: Common, Elite, Overlord, Calamity), `sonatas` it can carry, `skill` (`cooldown` in seconds, `levels` 1–5 as the client lists them, `summary`).
- `records/sonatas.json`: `id`, `slug`, `names`, `effects` (piece count and text).
- `records/glossary.json`: the term explanations (`<te href=N>` in a text: the term the game lets a player tap for its explanation) that the texts of the records link: `id` (the client's term id), `names` and `text` (keys `Term<N>_Title`, `Term<N>_Desc`; placeholders filled from `Term/termconfig` `Placeholder`), `usedBy` (the records whose texts link it: resonator slugs, weapon, echo and Sonata ids). Only texts that a record holds count, so a term of an unreleased item is not there. `build_pages.py` writes `systems/combat` from the terms its `COMBAT` list names (a term missing from the record stops the build), and a section 注釋 on each Resonator page from its `terms` and on each profile page from its `profileTerms`: the explanation of each, as the client gives it, and a link to `systems/combat` for a term explained there.
- `records/story/<node>.json`: one node of the in-game quest tree, of the types `build_story.py` writes (`WRITTEN`; its header gives the tables and rules): an act of the main story (QuestType 1) or a companion story (2). `id` (the quest tree node), `order` (the quest tree's order along `NextNode`, within the type), `type` (`tree`: the node's QuestType; `quest`: its quests' type in `questtype/questtype`; `names`: that type's `QuestTypeName`, Main Quests or Companion Stories), `chapter` (the quest tree chapter the node hangs in), `label` (acts only: 第一章·第一幕), `names` (the title), `slug` (from the English title), `release` (from `released.json`), `quests` with `steps` (the story review's order: a quest objective `tip`, or a flow state's `lines`) and `other` (flow states the quest's nodes play that the story review lacks). A line is `{speaker, text}`, a choice `{options: [{text, lines}]}`, a cutscene `{movie, captions}`; a text with a value the player set (`{Cus:Var,...}`, a team name picked from a choice) is `{forms: [{when, text}]}`, one per value. Quests without a review entry of their own take their part of a review entry that no act lists, else of the entry of another quest of the same node (a companion story's review can stand in the entry of its last quest, its steps naming the other quests); a quest with no story text is left out; a review step naming a state its flow (`flow/flow`) lacks is skipped; an objective missing in a language is left out; a quick-time event (talk item type `QTE`) is not a choice: its outcomes' labels are not shown text (zh-Hans marks them `dnt/`), and the dialogue goes on where every outcome leads. A node is held back (a line on stdout) when a quest still lacks a story review entry, a named flow state is missing from `flowstate.json` while its flow lists it or `flow.json` lacks the flow, a line lacks a language of the global client, the outcomes of a quick-time event lead to different lines, or a text has markup `gametext.py` does not read. `released.py` dates an act by its title in a version's notes (the 「」 part of a main story item, zh-tw), else by the launch client holding all its quests; `side_quests()` dates companion (2), exploration (3) and tales (5) nodes the same way from the items of kind `companion` or `other` whose 【】 label starts with the client's zh-tw name of the node's quest type, folding only the variant characters listed in `VARIANTS`; an item naming a 系列任務 (series) dates only a node of that title that the client makes a series (`IncludeNodes`) and the nodes it includes; a node with the quests of an earlier node is left out. Exploration and tales quests have no story review entry, and the order their quests' own nodes give (node tree in table order: objective, enter actions, condition, children, finish actions) was tested against the main quests that have one: of 72 quests none matched the review's order exactly, and 1,111 of the review's 2,626 flow states with lines are played by no node of their quest (agent, 2026-12-11); so they are dated but not written. `build_pages.py` writes `story/` (an index of the chapters, which also lists each other section and its pages; one index per chapter and one page per act; for each other type `story/<type's English name>/` with an index and one page per node, the same shape as an act page; a line nobody speaks is a quote of its own); `records/sidebar.json` lists the chapters, acts and each other section's index (not its pages) under Main Quests; `lint_page.py` reads a story page's quote line after its list marker, italic label and bold speaker name.
- `records/enemies.json` (`build_lookup.py`, whose header gives the tables and rules): one record per enemy of the Data Bank that `released.json` "enemies" lists (rows with the same five names and class joined): `id`, `ids` (handbook rows), `names`, `class` (Common to Calamity, the echo class names), `attributes` (the enemy's own, not resistances), `echoes` it drops, `materials` whose boss-challenge path names it, `release` (the evidence; pages print no date). `records/enemy-echoes.json` gives, by hand, the echo of a boss row whose `MonsterId` is 0; `released.py` and `build_lookup.py` stop on a new such row it lacks.
- `records/materials.json` (`build_lookup.py`): every item a Resonator's or weapon's record lists as a cost: `id`, `names`, `quality`, `group` (inventory group), `usedBy` (Resonator slugs, weapon ids), `obtain` (the ways to obtain it that are known to be open: `kind`, the client's label in five languages, `enemy` for a boss challenge, `evidence` for a place).
- `records/echo-stats.json` (`build_records.py`, `echo_stats`): the main stats of the released echoes by COST and quality: `costs` (COST, echo classes, and per quality the list id, `main` = the stats one of which an echo has, `fixed` = the stat every echo of that COST and quality has; each stat with property, names, kind, `ofBase` for a percent of the base stat, and its exact value at level 0 and at the quality's level cap), `growth` (the multiplier by level), `qualities` (level cap, substat slot levels), `labels` (the client's 主要屬性 and 輔音屬性 labels in five languages; not in `terms.json`, whose strings the prose ledger cuts out of the site's prose wherever they occur). The build stops when released echoes of one COST and quality name two lists or draw more than one stat. `build_pages.py` writes `echoes/main-stats` from it: the quality-5 values only, since lower qualities' values at their caps are not whole numbers and the game's rounding of them is not known.
- `records/controls.json` (`controls.py`): the rows of the client's key settings that `systems/controls` shows, each with its names, keys (`pc`, `french` and `thai` where the layout differs, `pad`) and whether it is fixed (`pcFixed`, `padFixed`), and the cooldown of switching.
- `records/damage.json` (`damage.py records`): what the client tables give for the damage formula in `systems/combat`: the growth of an enemy's DEF by level, the counts of base DEF and of RES among the enemies' rows, and that no hit of a Resonator has a random range (the script stops when the growth or this changes). The formula itself rests on players' texts (`../SOURCES.md`, The damage formula).
- `records/terms.json`: labels the pages need, each with the text key it is read from: `ui` (Resonance Chain, Sonata Effect, archive labels …), `attributes`, `weaponTypes`, `skillTypes`, `echoClasses`, `stats`, `roleTags`, `rarity`.
- `records/pins.json`: the pinned commit and the client's game and resource version.

A text is left out (with a `warning:` line) when the client lacks it in one of the five languages or holds its error stub ("… contact Customer Service", 存在異常…, エラーが発生しました…, 오류 발생…): skills with no name or description in every language (the cooking skills of seven resonators, a Rover skill whose text reads `test/…`), summaries some language lacks, and the rank-5 passive of Solar Flame (21030104), whose parameter list stops at rank 4.

## Checking the order of exploration and tales quests

Run `python3 -I pipeline/audit_side_stories.py` after fetching the client and dating the quests. It reads the records and cache without writing either. At [4.0.8](https://github.com/Arikatsu/WutheringWaves_Data/tree/fb2fb23e26d5b6ccbae1c5a871e5262ce4704344/BinData), all 105 `PlotHandBook` entries were checked, including reviews filed under another quest.

| QuestTree type | Dated nodes | Quests | Distinct flow states | With lines or movies | Matches by QuestId / TidTip / flow |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3 危行 | 8 | 16 | 293 | 272 | 0 / 0 / 0 |
| 5 奇譚 | 1 | 1 | 49 | 48 | 0 / 0 / 0 |

All 342 states resolve. Include interactions from `QuestData` as well as `QuestNodeData`, excluding `RemoveFlowInteractOption` (two removals on quest 180000000). A state gives the order of its own lines. `ParentNodeId` groups siblings without giving a playback order. In file order, `QuestSucceed` precedes other children of the root sequence in 16 of 17 quests, including 118000002 (first of 52) and 923000000 (sixth of eight). The remaining quest, 122000010, has no dialogue to order. No whole story can be assembled in review order. Recheck hits on a new pin before enabling a type in `build_story.py`.

## The game's text: placeholders and markup

`gametext.py` fills and cleans every text; its header is the reference. In short:

- `{0}`, `{1}` …: the parameter of that index exactly as the client gives it (`"15%"`, `"22.50%*2"`): skills `SkillDetailNum`, chain `AttributesDescriptionParams`, weapons `DescParams[i][rank]`, echoes `LevelDescStrArray[level]`, Sonata `EffectDescriptionParam`, scaling rows the row's `Description` format.
- Presentation tags are dropped and their text kept: `<color>`, `<size>` (headings and spacer lines), `<i>`, `<b>`, `<u>`. Term links `<te href=…>` keep the term. Annotations `<ano=A>B</ano>` (furigana, double readings) keep B. Strikethrough `<s>B</s>` carries meaning (Denia's former affiliation) and becomes Markdown `~~B~~`, the one markup kept.
- `<SapTag=X>V</SapTag>` with `{Cus:Sap,S=a P=b SapTag=X}`: singular a when V is 1, else plural b. `{Cus:Ipt,Touch=… PC=… Gamepad=…}`: the PC form.
- `{q_count}` in a quest objective ("Cover up signs of struggle ({q_count}/2)"), the count the game fills in as the player goes: written as 0, as the objective reads when it is given (agent, 2026-12-11). `{q_countMax}` is not read.
- `{Male=a;Female=b}` and Chinese `{TA}` (他/她): the text is recorded for both genders. `{PlayerName}`: the game's name for the player character in that language (Rover, 漂泊者, 방랑자; key `OccupationConfig_漂泊者_Name`).
- `check_records.py` fails for any tag or brace left in a record.

## Display of numbers

Stats are computed from base values and growth curves with exact fractions. `shown` follows the game's display as the 库街区 wiki records it (compared 2026-12-08 for three weapons and three resonators; all values agreed but two resonator DEF values at level 40, where the wiki writes 230 and 533 for our 495 and 534): flat stats floored, weapon percent stats truncated to one decimal. Scaling values, chain and passive parameters are the client's own strings and are not recomputed.

## Updating to a new pinned commit

1. Put the new commit, `game_version`, `res_version` (from the commit message "GameVer … | ResVer …") and its date in `records/pins.json`.
2. For a new game version first update the notice records as in `upstream/README.md`. Follow “Commands, in order” above for a new version or a resource update. Read the warnings and the unmatched items from `released.py --report` before rebuilding pages. Compare both editions of the notices against the new playable ids. Keep any item with no release evidence out.
3. Check for a new table layout (`FAILED:` or a `KeyError`) or markup (`markup left`). Record a new markup decision here when adding it to `gametext.py`.
4. Checked at this pin and worth checking again: the weapon type labels are the keys `Mapping_10_Comment` … `Mapping_14_Comment` (types 1–5); `PropertyIndex_*` names; voice line types 1 (personal) and 2 (battle); the stat percent units (hundredths of a percent).

## The community section

```
python3 -I pipeline/build_community.py                                  # community/ in every language from records/community/, and src/community-guides.json
python3 -I pipeline/build_community.py --check <claims.json> [<sources.json>]   # validate claims (with sources not yet recorded); writes nothing
pnpm scout watch | search <words> | read <BV> | seen | hold | release   # find and read guides (pipeline/scout_guides.py; ../COMMUNITY.md)
```

Run `mechanics.py write` after `build_pages.py`. Regenerate guides with `build_community.py` in the community stage. `records/community/sources.json` has one record per guide, `claims.json` one per rating or piece of advice (`_about` of each gives the fields). A claim's sentence is written in all five languages, `zh-cn` included; names inside it are placeholders (`{res:X}`, `{weapon:X}`, `{sonata:X}`, `{echo:X}` with the zh-cn name of a record, `{chain:n}`) that the script fills from the records in each language, and the build stops on a name the records lack. Each Resonator shows only the guides of the newest version that covers it; the tier list page shows the newest version's lists. Players' nicknames that a page should carry as aliases go in `NICKNAMES` of the script. `BILIBILI_COOKIES=~/.config/secrets/bilibili-cookies.txt` gives `scout` the creators' upload lists.

## Default keys

```
python3 -I pipeline/controls.py records   # records/controls.json from the client's key tables (after fetch_data.py)
python3 -I pipeline/controls.py pages     # systems/controls in every language, from that record and controls_text.py
```

Run both on a new pin, then `build_community.py`: guide pages open with the same keys (`key_section`). When a key moves, read the sentences of `controls_text.py`, the agent-test questions and the note in `src/lib/site.mjs` that name it. `INPUTS` lists the Resonators whose skill texts state a hold, a second press or a changed key: read a new Resonator's texts for it.

## Mechanics from guide videos

```
python3 -I pipeline/mechanics.py write          # the section 機制細節 (Mechanics in detail) of each Resonator page named in records/mechanics.json
python3 -I pipeline/mechanics.py check [<file>]  # validate the facts; writes nothing
```

A mechanic a guide states or tested that the client's text does not give (`../COMMUNITY.md`) is a record of `records/mechanics.json`: page, source of `records/community/sources.json`, second or comment, and the text in five languages with the placeholders of `build_community.py`; each text names its source's version, and the creator test server where the source was recorded there. The section comes last on the page, one footnote per video, and the video joins the page's `sources`. Run it after `build_pages.py`, which rewrites the Resonator pages whole.

## Pages from the records

```
python3 -I pipeline/build_pages.py                 # preserve existing verification dates unless --verified-on YYYY-MM-DD is given after a full recheck
python3 -I pipeline/lint_page.py <page.md> [...]   # check pages without a build
```

`build_pages.py` reads `records/` only and writes `resonators/` (index, one page per record, `<slug>/profile`), `weapons/` (index, one page per weapon type), `echoes/` (index, `cost-4`, `cost-3`, `cost-1`, `main-stats`), `sonatas.md`, `enemies/` (index, one page per class), `materials/` (index with Shell Credit, one page per inventory group) and `versions/` (index, one page per version) in every language folder, plus `records/resonator-order.json` (release order) and `records/sidebar.json`. It rewrites only files whose text changed and removes pages in those folders that no record backs; a second run changes nothing. Never edit these pages by hand.

- The game's text is a block quote of the record's text in the page's language (`zh-cn` from the zh-cn record, not converted). `pipeline/pagetext.py` escapes what Markdown would read as markup (`*`, `~`, a line that starts with `- ` or `1.`), keeps a line break with a trailing `\` and turns blank lines into a bare `>`. `lint_page.py` removes the escapes and fails a quote line that is not a line of a record text in that language.
- Anchors to weapons, Echoes and Sonata sets are computed as github-slugger computes heading ids (`pagetext.slug`); `lint_page.py` fails a link to a page or an anchor that does not exist.
- How a Resonator is obtained comes from `banners.json`: a five-star's first featured banner, the Beginner's Choice list, a four-star's first featured banner, the main story for `rover-spectro`; otherwise the row is left out. A Resonator banner that a language's Convene notice leaves out, or a language without that notice, takes its name from that language's patch notes or from another run of the same Convene (`name_from_notes` in `versions.py`). A five-star whose first banner has no text notice yet takes the Convene's name from the patch notes (`convene` in `versions.json`) and the date from `released-extra.json`, where an update content notice dates it (`UPDATE_CONTENT`); without such a date the row is left out. A banner named only in another edition shows that edition's name (a weapon banner takes its weapon's name).
- A banner period is the record's `schedule` text in the page's language when it ends with its clock label (zh-cn only when its days match the global ones); otherwise it is built from `start` and `end`.
- A version page lists the notes' `new` items. Only a Resonator that `released.json` dates to the version beyond that list is added (Rover: Electro, 3.5). `released.json` dates a Sonata set by its first carrier, which can disagree with the notes (Wishes of Quiet Snowfall, Reel of Spliced Memories: 3.0 by carrier, new in the 3.3 notes); version pages follow the notes.
- An echo page's table names the enemies that drop each echo; a Resonator page's material names link to their `materials/` page. Enemy and material rows are table rows without anchors, so links go to the page.
- The Rover's profile shows the first form of `archives`; the resonator page gives both forms' voice actors.
- Where the client's editions of a skill text disagree on a value a player acts on, `EDITION_NOTES` in the script adds a sentence below the text in each language saying which editions say what, never which is right (Jianxin's Primordial Chi Spiral: the English text gives Major Zhoutian - Outer a level 3 shield, the other four level 4). Each note lists the record strings it rests on; the build stops when one is gone, so a new pin makes the note be read again.
