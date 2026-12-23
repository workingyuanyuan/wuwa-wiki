---
title: "Combat mechanics"
description: "Combat has 6 Negative Statuses, Tune Break at full Off-Tune Level and Unison; damage is 8 factors multiplied."
appliesTo: "Wuthering Waves global service, version 4.0; term explanations and combat roles from the game client 4.0.0 (resources 4.0.8)"
caveat: "Unison Response does not take effect in Co-op Mode, and only Resonators who can trigger Unison Response gain Unison Boon."
lastVerified: 2026-12-23
aliases:
  - "戰鬥機制"
  - "战斗机制"
  - "戦闘システム"
  - "전투 시스템"
  - "Negative Status"
  - "Tune Break"
  - "Unison"
  - "異常效應"
  - "諧度破壞"
  - "同奏"
  - "异常效应"
  - "谐度破坏"
  - "異常効果"
  - "協和破壊"
  - "이상 효과"
  - "조화도 파괴"
  - "합일"
  - "Off-Tune Level"
  - "Electro Flare"
  - "Electro Rage"
  - "Damage formula"
  - "Damage calculation"
  - "傷害公式"
  - "伤害公式"
  - "傷害乘區"
  - "伤害乘区"
  - "ダメージ計算式"
  - "피해 공식"
  - "데미지 공식"
sources:
  - title: "Arikatsu/WutheringWaves_Data, game tables (BinData), client 4.0.0 (4.0.8)"
    url: https://github.com/Arikatsu/WutheringWaves_Data/tree/fb2fb23e26d5b6ccbae1c5a871e5262ce4704344/BinData
  - title: "Arikatsu/WutheringWaves_Data, game text (Textmaps), client 4.0.0 (4.0.8)"
    url: https://github.com/Arikatsu/WutheringWaves_Data/tree/fb2fb23e26d5b6ccbae1c5a871e5262ce4704344/Textmaps
  - title: "Arikatsu/WutheringWaves_Data, enemies' growth by level (property/monsterpropertygrowth), client 4.0.0 (4.0.8)"
    url: https://github.com/Arikatsu/WutheringWaves_Data/blob/fb2fb23e26d5b6ccbae1c5a871e5262ce4704344/BinData/property/monsterpropertygrowth.json
  - title: "Arikatsu/WutheringWaves_Data, base DEF and RES (property/baseproperty), client 4.0.0 (4.0.8)"
    url: https://github.com/Arikatsu/WutheringWaves_Data/blob/fb2fb23e26d5b6ccbae1c5a871e5262ce4704344/BinData/property/baseproperty.json
  - title: "Arikatsu/WutheringWaves_Data, the stat and random range of each hit (damage/damage), client 4.0.0 (4.0.8)"
    url: https://github.com/Arikatsu/WutheringWaves_Data/blob/fb2fb23e26d5b6ccbae1c5a871e5262ce4704344/BinData/damage/damage.json
  - title: "명조 데미지 계산식, taken from the game client (arca.live, 캐로다, 2024-06-09)"
    url: https://arca.live/b/wutheringwaves/108274181
  - title: "중국 테스트 기반 데미지 공식, from Chinese tests of the second closed beta (arca.live, Silmupuu, 2024-05-14)"
    url: https://arca.live/b/wutheringwaves/106048841
  - title: "鸣潮伤害计算 (Bilibili, 四川干部网络学院, 2024-08-07)"
    url: https://www.bilibili.com/opus/962594792024309830
  - title: "伤害公式计算和声骸词条优先级选择, hits measured in the game (GameKee, 小鹿搬笔, 2024-06-06)"
    url: https://www.gamekee.com/mc/624204.html
  - title: "关于鸣潮的爆伤，实测有发现, a hit with and without a critical hit (TapTap, 炖土豆, 2024-06-02)"
    url: https://www.taptap.cn/moment/546243692617271469
---

## Negative Status

> Includes Spectro Frazzle, Havoc Bane, Fusion Burst, Glacio Chafe, Electro Flare and Aero Erosion.

| Combat roles | Resonators |
| --- | --- |
| Spectro Frazzle | [Phoebe](/resonators/phoebe/), [Zani](/resonators/zani/) |
| Havoc Bane | [Chisa](/resonators/chisa/), [Yangyang: Xuanling](/resonators/yangyang-xuanling/) |
| Fusion Burst | [Aemeath](/resonators/aemeath/), [Denia](/resonators/denia/) |
| Glacio Chafe | [Hiyuki](/resonators/hiyuki/), [Lucilla](/resonators/lucilla/), [Suisui](/resonators/suisui/) |
| Electro Flare | [Buling](/resonators/buling/), [Rover: Electro](/resonators/rover-electro/), [Hsin](/resonators/hsin/) |
| Aero Erosion | [Rover: Aero](/resonators/rover-aero/), [Ciaccona](/resonators/ciaccona/), [Cartethyia](/resonators/cartethyia/) |

### Negative Status DMG

> Includes Spectro Frazzle DMG, Havoc Bane DMG, Fusion Burst DMG, Glacio Chafe DMG, Electro Flare DMG, and Aero Erosion DMG.

### Spectro Frazzle

> \- While Spectro Frazzle lasts, it deals periodic Spectro DMG to the target. The target loses 1 stack of the effect with each instance of damage.\
> \- The DMG of Spectro Frazzle scales with its stacks.

### Havoc Bane

> \- While Havoc Bane lasts, the DEF of the inflicted target is reduced.\
> \- Havoc Bane stacks up to 3 times by default. Each stack reduces the target's DEF by 2%.

### Fusion Burst

> \- When Fusion Burst is stacked to its max, all stacks will be removed to trigger an explosion, dealing Fusion DMG to the target and nearby enemies.\
> \- Fusion Burst stacks up to 10 times by default. The higher the stacks, the more DMG dealt.

### Glacio Chafe

> \- Glacio Chafe deals Glacio DMG when being inflicted on the target.\
> \- Each stack of Glacio Chafe reduces the target's movement speed.\
> \- When Glacio Chafe is stacked to its max, the target will be frozen, and all stacks of Glacio Chafe will be removed. Struggle to accelerate your recovery from the frozen state.\
> \- Glacio Chafe stacks up to 10 times by default. The higher the stacks, the more DMG dealt, and the longer the frozen duration.

### Electro Flare

> \- While Electro Flare lasts, it deals periodic Electro DMG to the target. The target loses half of the effect stacks with each instance of damage.\
> \- At maximum stacks of Electro Flare, any new stack inflicted becomes stackable Electro Rage.\
> \- Electro Rage increases the DMG dealt by the next Electro Flare trigger. This effect is removed once triggered.\
> \- Electro Flare and Electro Rage stack up to 10 times by default. The higher the stacks, the more DMG dealt.

### Aero Erosion

> \- While Aero Erosion lasts, it deals periodic Aero DMG to the target.\
> \- The DMG of Aero Erosion scales with its stacks.

### Electro Rage

> Electro Rage increases the damage dealt by the next Electro Flare. This effect is removed once triggered.

### Glacio Bite

> When Glacio Bite is inflicted, the target's Glacio Bite will be triggered based on its current max stack limit. Glacio Bite can be inflicted on frozen targets. Glacio Bite is also considered Glacio Chafe and Glacio Bite DMG is also considered Glacio Chafe DMG.

## Tune Break

> When the target's Off-Tune Level is maxed, they enter the Mistune state:\
> The active Resonator in the team may perform Tune Break Skill on the target, dealing DMG and causing the target to leave the Mistune state.\
> If the target is of the Common Class, Resonators in the team may directly deal Tune Break DMG with some of their regular skills on hit. The target leaves the Mistune state afterward.

| Combat roles | Resonators |
| --- | --- |
| Tune Rupture Response | [Lynae](/resonators/lynae/), [Mornye](/resonators/mornye/), [Aemeath](/resonators/aemeath/), [Anna](/resonators/anna/), [Lucielle](/resonators/lucielle/) |
| Tune Strain Response | [Lynae](/resonators/lynae/), [Mornye](/resonators/mornye/), [Luuk Herssen](/resonators/luuk-herssen/), [Denia](/resonators/denia/), [Qingxiao](/resonators/qingxiao/) |
| Tune Concord Response | [Anna](/resonators/anna/), [Lucielle](/resonators/lucielle/) |
| Hack Response | [Rebecca](/resonators/rebecca/), [Lucy](/resonators/lucy/) |
| Tune Break Boost | [Lynae](/resonators/lynae/), [Denia](/resonators/denia/), [Rebecca](/resonators/rebecca/), [Anna](/resonators/anna/) |
| Off-Tune Buildup Efficiency | [Mornye](/resonators/mornye/), [Lucielle](/resonators/lucielle/) |

### Tune Rupture - Shifting

> Certain Resonators can inflict Tune Rupture - Shifting on the target. During this state, if the affected target is hit by Tune Break, their Tune Rupture - Shifting state is replaced with Tune Rupture - Interfered.

### Tune Rupture - Interfered

> A target enters this state when they are hit by Tune Break under the Tune Rupture - Shifting state. Resonators who can respond to Tune Rupture- Interfered cause additional effects when attacking targets in this state. Tune Rupture- Interfered lasts for 8s.

### Tune Strain - Shifting

> Certain Resonators can inflict Tune Strain - Shifting on the target. During this state, if the affected target is hit by Tune Break, their Tune Strain - Shifting state is replaced with Tune Strain - Interfered.

### Tune Strain - Interfered

> A target enters this state when they are hit by Tune Break under the Tune Strain - Shifting state. Resonators who can respond to Tune Strain - Interfered cause additional effects when attacking targets in this state. Tune Strain - Interfered lasts for 30s.

### Tune Concord - Shifting

> Certain Resonators can inflict Tune Concord - Shifting on the target. During this state, if the affected target is hit by Tune Break, their Tune Concord - Shifting state is replaced with Tune Concord - Interfered.

### Tune Concord - Interfered

> Tune Concord - Interfered stacks up to 5 times. When a target in the Tune Concord - Shifting state is hit by Tune Break, Tune Concord - Interfered is inflicted up to the maximum number of stacks. Resonators with the ability to respond to Tune Concord - Interfered deal DMG that ignores DEF to targets in this state. Tune Concord - Interfered lasts for 30s.

### Tune Concord DMG

> Deal DMG that ignores the target's DEF.

### Hack - Shifting

> Certain Resonators can inflict Hack - Shifting on the target. During this state, if the affected target is hit by Tune Break, their Hack - Shifting state is replaced with Hack - Interfered.

### Hack - Interfered

> A target enters this state when they are hit by Tune Break under the Hack - Shifting state. Resonators who can respond to Hack- Interfered cause additional effects when attacking targets in this state. Hack- Interfered lasts for 8s.

## Unison

> When the current Resonator has Unison, switching to another Resonator will have the incoming Resonator cast their own Intro Skill and the current Resonator cast their own Outro Skill, removing the current Resonator's Unison effect. When the current Resonator's Concerto Energy reaches its maximum and they also have the Unison effect, only the Unison effect is consumed.

| Combat roles | Resonators |
| --- | --- |
| Unison | [Jinhsi](/resonators/jinhsi/), [Hsin](/resonators/hsin/), [Suoming](/resonators/suoming/) |

### Unison Response

> This Resonator can trigger Unison Response, but not in Co-op Mode.\
> When the active Resonator in the team has Unison, this Resonator triggers Unison Response after they are switched in and casts Intro Skill, granting all Resonators in the team 1 stack of Unison Boon for 30s.\
> This Resonator can grant up to 1 stack of Unison Boon in this way.

### Unison Boon

> Only the Resonators who can trigger Unison Response can gain this effect. Each stack of Unison Boon increases the total DMG dealt by Resonators in the team who can trigger Unison Response by 3%, stacking up to 2 times.

## Damage formula

Damage = stat × skill multiplier × DMG Bonus × DMG Amplification × critical hit × DEF × RES × DMG reduction.

Bonuses in the same factor add up; different factors multiply.[^test] The formula holds for skill hits that scale with ATK, HP or DEF and have no increase to total DMG.

"Client formula" is the calculation players took from the game client; "player test" is a relation players found from hits in the game; "guide" is a formula a player gives without a test. All three date from 2024.

| Factor | Calculation | Basis |
| --- | --- | --- |
| Stat | ATK = (Resonator ATK + weapon ATK) × (1 + ATK% bonuses) + flat ATK. Most skills scale with ATK, some with HP or DEF, as the skill text says | Player test[^test]; the stat a skill uses is game text |
| Skill multiplier | Multiplier in the skill text × (1 + multiplier increase): 100% increased by 120% is 220% | Player test[^test]; guide[^zones] |
| DMG Bonus | 1 + DMG Bonus of the attribute + DMG Bonus of the skill type + bonus to all DMG | Client formula[^client]; player test[^measured] |
| DMG Amplification | 1 + the Amplification that applies, such as the 15% from Verina's Outro Skill | Player test[^test]; guide[^zones]; the 15% is game text |
| Critical hit | 1 without a critical hit, Crit. DMG with one. Average over many hits: 1 + Crit. Rate × (Crit. DMG − 1) | Game text; player test[^crit] |
| DEF | (800 + 8 × Resonator level) ÷ [800 + 8 × Resonator level + enemy DEF × (1 − DEF ignored)] | Client formula[^client]; player test[^measured] |
| RES | One of three formulas, by the enemy's RES to the attribute | Client formula[^client]; at 10% and 40% RES, player test[^measured] |
| DMG reduction | (1 − the enemy's reduction of all DMG) × (1 − its reduction of DMG of the attribute); 1 without any | Client formula[^client] |

- Every Resonator has a base Crit. Rate of 5% and a base Crit. DMG of 150% (game data).
- A hit gains only the bonuses of its own attribute and skill type. Where the type differs from the skill, the skill text names it, such as "considered Resonance Skill DMG" (game text).
- Resonators' hits have no random range: under the same conditions the damage is the same (game data).

### DEF factor

Enemy DEF = base DEF × [1 + 1% × (enemy level − 1)]. Most enemies have a base DEF of 800, a few 1,600 (game data). The higher the Defense Level shown when combat starts or through the Sensor, the higher the DEF (game text).

| Enemy level, attacker at level 90 | Base DEF 800 | Base DEF 800, 20% of DEF ignored | Base DEF 1,600 |
| --- | --- | --- | --- |
| 80 | 51.5% | 57.0% | 34.7% |
| 90 | 50.1% | 55.7% | 33.5% |
| 100 | 48.8% | 54.4% | 32.3% |
| 120 | 46.5% | 52.0% | 30.3% |

Against a base DEF of 800, enemy DEF is 792 + 8 × enemy level and the factor equals (100 + Resonator level) ÷ (199 + Resonator level + enemy level).[^test] 四川干部网络学院's guide multiplies the whole denominator by (1 − DEF ignored) instead, which gives 62.7% rather than 55.7% at level 90 against level 90 with 20% ignored.[^zones]

### RES factor

The RES an attack ignores is subtracted from the enemy's RES to its attribute, and the result decides the formula.[^client]

| RES after subtraction | Factor | Examples |
| --- | --- | --- |
| Below 0% | 1 − RES ÷ 2 | −10%: 1.05; −20%: 1.1 |
| 0% to below 80% | 1 − RES | 10%: 0.9; 20%: 0.8; 40%: 0.6; 60%: 0.4 |
| 80% and above | 1 ÷ (1 + 5 × RES) | 80%: 0.2; 100%: 0.167 |

Enemies mostly have 10% or 20% RES to each attribute, and 40% or 60% to an attribute they resist more, up to 100% (game data).

### Hits measured in the game

[Jianxin](/resonators/jianxin/) at level 60 hits enemies with Stage 1 of the Normal Attack Fengyiquan at skill level 1 (34.94%), with 1,467 ATK, 40% Aero DMG Bonus and 18% Basic Attack DMG Bonus: 1,467 × 34.94% × (1 + 40% + 18%) = 809.86, then × DEF × RES.[^measured] Enemy base DEF is taken as 800, and Aero RES as 10%, or 40% for enemies with increased Aero RES.

| Enemy level | Aero RES | DEF | Computed | In the game |
| --- | --- | --- | --- | --- |
| 51 | 10% | 0.5161 | 376.19 | 377 |
| 52 | 10% | 0.5145 | 374.98 | 375 |
| 53 | 10% | 0.5128 | 373.78 | 374 |
| 54 | 10% | 0.5112 | 372.59 | 373 |
| 55 | 10% | 0.5096 | 371.40 | 372 |
| 56 | 10% | 0.5079 | 370.22 | 371 |
| 52 | 40% | 0.5145 | 249.99 | 250 |
| 54 | 40% | 0.5112 | 248.39 | 249 |

All eight damage numbers equal the computed value rounded up to a whole number.[^measured] None of these hits is critical, has DMG Amplification or ignores DEF or RES.

### Computed example

[Jiyan](/resonators/jiyan/) at level 90 with [Verdant Summit](/weapons/broadblades/) at level 90 hits a level 90 enemy (base DEF 800, 10% Aero RES) once with Resonance Skill Windqueller at skill level 10. Assumed bonuses: 100% ATK, 350 flat ATK, 60% Aero DMG Bonus, 20% Resonance Skill DMG Bonus, 15% DMG Amplification, 60% Crit. Rate and 200% Crit. DMG. Every result below is computed with the formula; none is a damage number read in the game.

| Step | Calculation | Result |
| --- | --- | --- |
| ATK | (437 + 587) × (1 + 100%) + 350 | 2,398 |
| Skill multiplier × ATK | 106.36% × 2,398 | 2,550.51 |
| DMG Bonus | 1 + 60% + 20% | 1.8 |
| DMG Amplification | 1 + 15% | 1.15 |
| DEF | 1,520 ÷ (1,520 + 1,512) | 0.501319 |
| RES | 1 − 10% | 0.9 |
| No critical hit | 2,550.51 × 1.8 × 1.15 × 0.501319 × 0.9 | 2,382.07 |
| Critical hit | 2,382.07 × 200% | 4,764.14 |
| Average | 2,382.07 × [1 + 60% × (200% − 1)] | 3,811.31 |

[^client]: [명조 데미지 계산식, taken from the game client (arca.live, 캐로다, 2024-06-09)](https://arca.live/b/wutheringwaves/108274181)
[^test]: [중국 테스트 기반 데미지 공식, from Chinese tests of the second closed beta (arca.live, Silmupuu, 2024-05-14)](https://arca.live/b/wutheringwaves/106048841)
[^zones]: [鸣潮伤害计算 (Bilibili, 四川干部网络学院, 2024-08-07)](https://www.bilibili.com/opus/962594792024309830)
[^measured]: [伤害公式计算和声骸词条优先级选择, hits measured in the game (GameKee, 小鹿搬笔, 2024-06-06)](https://www.gamekee.com/mc/624204.html)
[^crit]: [关于鸣潮的爆伤，实测有发现, a hit with and without a critical hit (TapTap, 炖土豆, 2024-06-02)](https://www.taptap.cn/moment/546243692617271469)
