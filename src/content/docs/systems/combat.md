---
title: "Combat mechanics"
description: "Combat has 6 Negative Statuses, Tune Break when the Off-Tune Level is full, and Unison."
appliesTo: "Wuthering Waves global service, version 4.0; term explanations and combat roles from the game client 4.0.0 (resources 4.0.8)"
caveat: "Unison Response does not take effect in Co-op Mode, and only Resonators who can trigger Unison Response gain Unison Boon."
lastVerified: 2026-12-08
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
sources:
  - title: "Arikatsu/WutheringWaves_Data, game tables (BinData), client 4.0.0 (4.0.8)"
    url: https://github.com/Arikatsu/WutheringWaves_Data/tree/fb2fb23e26d5b6ccbae1c5a871e5262ce4704344/BinData
  - title: "Arikatsu/WutheringWaves_Data, game text (Textmaps), client 4.0.0 (4.0.8)"
    url: https://github.com/Arikatsu/WutheringWaves_Data/tree/fb2fb23e26d5b6ccbae1c5a871e5262ce4704344/Textmaps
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
