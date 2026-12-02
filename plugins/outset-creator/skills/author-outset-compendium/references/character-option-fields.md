# Character option fields: species, backgrounds, feats, spells

Contents:

- [Species](#species)
- [Background](#background)
- [Feat](#feat)
- [Spell](#spell)

Read [field values](field-values.md) first for the rules every entry shares, the three ways to name another entry, and the action section fields a feat uses.

## Species

| Field | Required | Accepted | Blocked |
| --- | --- | --- | --- |
| `Speed` | Yes | One number of feet: `30 feet` | `30 feet, swim 30 feet` |
| `Size` | No | `Medium`. `Medium or Small` | |
| `Darkvision` | No | A number of feet: `60 feet` | `Yes` |

Sections:

- **Trait:** prose is manual. These fields run in a `Trait` or at the top of the entry:

| Field | Accepted | Blocked |
| --- | --- | --- |
| `Spell` | `Light`. `Faerie Fire (level 3)`. `Misty Step at level 5`. Known from that character level, always prepared. Repeat the line for more spells | An unknown name |
| `Skill proficiency` | `Perception`. `Perception and Stealth` | An unknown skill |
| `Feat` | `Alert` | An unknown name |
| `Hit point maximum` | `+1 per level`. `Trait` only, and one trait per species | `+2` |

- **Choice:** the player picks from `### Option: Name` children. `Choose: 2` sets how many; without it the player picks one. `Spellcasting ability: Intelligence, Wisdom or Charisma` lets the player pick the ability for the choice's spells. Each option takes `Spell`, `Skill proficiency`, `Feat`, `Speed` (`35 feet`) and `Darkvision` (`120 feet`); prose in an option is manual. A choice with no option, or a `###` heading that is not `Option:`, blocks the file.

Write a swim, climb or fly speed, a damage resistance or a breath weapon as `Trait` prose. An `Action` section on a species blocks the file.

```markdown
# Bogborn

- Type: Species
- Id: bogborn
- Size: Medium or Small
- Speed: 30 feet
- Darkvision: 60 feet

## Trait: Marsh Swimmer

You have a Swim Speed equal to your Speed.

## Trait: Hardy

- Hit point maximum: +1 per level

## Choice: Marsh Gift

- Choose: 1
- Spellcasting ability: Intelligence, Wisdom or Charisma

### Option: Reed Whisper

- Spell: Druidcraft
- Skill proficiency: Survival

### Option: Deep Eyes

- Spell: Light
- Darkvision: 120 feet
```

## Background

No field is required.

| Field | Accepted | Blocked |
| --- | --- | --- |
| `Ability scores` | `Dexterity, Constitution, Wisdom`. The player raises one by 2 and another by 1, or each by 1 | An unknown ability |
| `Skill proficiencies` | `Nature, Survival` | An unknown skill |
| `Tool proficiencies` | A tool by name: `Cartographer's Tools`, `Thieves' Tools`, `Herbalism Kit`, `Lute`. Grants no item | An item that is not a tool: `Dagger`. A category: `One kind of Gaming Set` |
| `Feat` | A feat by name: `Alert`, `Skilled`, `Magic Initiate` | An unknown name |
| `Equipment` | Item names, counts and coins: `Dagger, 5 Torches, Traveler's Clothes, 15 GP`. With an inverted name, separate with semicolons: `Shortbow; 20 Arrows; Clothes, Traveler's; 10 GP` | An unknown item: `Lucky Charm` |

The only section is `Trait`, which is prose.

```markdown
# Fen Guide

- Type: Background
- Id: fen-guide
- Ability scores: Dexterity, Constitution, Wisdom
- Skill proficiencies: Nature, Survival
- Tool proficiencies: Cartographer's Tools
- Feat: Alert
- Equipment: Shortbow; 20 Arrows; Clothes, Traveler's; 10 GP

## Trait: Trail Lore

You know the safe fords near your home.
```

## Feat

No field is required.

| Field | Accepted | Blocked |
| --- | --- | --- |
| `Category` | `Origin`, `General`, `Fighting Style`, `Epic Boon` | `Racial` |
| `Prerequisite` | Any text. Shown on the feat and never checked | |
| `Repeatable` | `Yes` or `No` | `Sometimes` |
| `Ability score increase` | `+1 Strength or Dexterity`. `+2 Strength`. `+1 Wisdom (max 20)`. Recorded on the feat; the player applies it by hand | `+1 to one ability score`, `Strength +1` |

Sections:

- **Passive:** one or more `Effect` lines. A `Passive` with no `Effect` blocks the file.

| Effect | Accepted | Blocked |
| --- | --- | --- |
| Attack bonus | `+2 to ranged weapon attack rolls`, `+1 to melee weapon attack rolls`, `+1 to weapon attack rolls`, `+1 to spell attack rolls` | `+1 to attack rolls`, `+1 to thrown weapon attack rolls` |
| Damage bonus | `+1d4 to weapon damage rolls`, `+2 to melee weapon damage rolls`, `+1 to spell damage rolls` | `+1 to damage rolls` |
| Save bonus | `+1 to Dexterity saving throws` | `+1 to saving throws`, `+1d4 to saving throws` |
| Check bonus | `+2 to Perception checks`, `+1 to Strength checks` | `+1 to ability checks`, `+5 to Initiative` |
| Advantage or Disadvantage | `Advantage on Perception checks`, `Disadvantage on Stealth checks`, `Advantage on Constitution saving throws`, `Advantage on saving throws`, `Advantage on attack rolls`, `Advantage on ranged weapon attack rolls` | `Advantage on ability checks`, `Advantage on Initiative rolls`, `Advantage on Concentration saving throws` |
| Sheet value | `+1 Armor Class`, `+10 Speed`, `+1 Strength` | `+5 Passive Perception`, `+2 Hit Points per level`, `Resistance to fire damage` |

A numeric bonus to a roll always names what it applies to: `ranged`, `melee`, `weapon`, `spell`, a skill or an ability score.

- **Action, Bonus action, Reaction:** the action section fields. `Uses`, `Requires` and `Cost` block here; state a use limit as prose.
- **Trait:** prose only.

```markdown
# Fen Watcher

- Type: Feat
- Id: fen-watcher
- Category: General
- Prerequisite: Level 4+
- Ability score increase: +1 Wisdom or Constitution

## Passive: Keen Senses

- Effect: Advantage on Perception checks
- Effect: +2 to ranged weapon attack rolls

## Bonus action: Steady Breath

- Target: Self
- Effect: Gain 5 temporary hit points

You can use Steady Breath once per Long Rest.
```

## Spell

A spell has no sections; any `##` heading blocks the file. Prose is the spell text and stays manual.

| Field | Required | Accepted | Blocked |
| --- | --- | --- | --- |
| `Level` | Yes | `Cantrip`, or `1` to `9` | `0`, `3rd` |
| `Classes` | Yes | One or more of Bard, Cleric, Druid, Paladin, Ranger, Sorcerer, Warlock, Wizard | `Fighter`, `Artificer` |
| `Range` | Yes | `Self`. `Self (15-foot cone)`. `Touch`. `60 feet` | `60`, `1 mile`, `Sight`, `Unlimited` |
| `School` | No | Any text: `Evocation` | |
| `Casting time` | No | `Action`, `Bonus action`, or `Reaction, which you take when you are hit`. Other text, such as `1 minute`, is shown as written. Write `Action`, not `1 action` | |
| `Components` | No | Any text: `V, S, M (a chip of ice)` | |
| `Duration` | No | Any text. `Concentration, up to 1 minute` starts Concentration on casting | |
| `Ritual` | No | `Yes` or `No` | `Maybe` |

There is no `Concentration` field; that line stays text. Use `Duration`.

A spell takes at most one of `Attack`, `Save` and `Healing`. A spell with none of them is valid; its text is manual.

| Field | Accepted | Blocked |
| --- | --- | --- |
| `Attack` | `Ranged spell attack` or `Melee spell attack`. Needs `Damage` | `Ranged, +5 to hit` |
| `Save` | The ability with no DC: `Dexterity`. `Dexterity, half damage on a success`. The caster's spell save DC applies | `Dexterity 14` |
| `Damage` | `1d10 fire`. `8d6 fire`. Only the first damage type rolls | `Damage` with no `Attack` or `Save` |
| `Healing` | `2d8 + spellcasting modifier`. `1d4 + 4`. `10 hit points` | `2d8 + WIS` |
| `Area` | The action section forms, such as `15-foot cone` or `20-foot-radius sphere` | `Area` with no `Save` |
| `Target` | `Self`, `One creature`, `Up to 3 creatures`. `Each creature in the area` when the spell has `Area` | `One object` |
| `Higher levels` | `+1d8 damage per slot level above 2`. `+2d8 healing per slot level above 1`. `+1 target per slot level above 1`. The die size matches `Damage` or `Healing`, and the number is the spell's level. Leveled spells only | Any other sentence. A different die size or level |
| `Cantrip scaling` | `2d10 at level 5, 3d10 at level 11, 4d10 at level 17`. Cantrips only. Needs `Damage` or `Healing` | `+1d10 at levels 5, 11 and 17` |

A condition a spell applies has no field. Write it in the spell text.

```markdown
# Winter Gust

- Type: Spell
- Id: winter-gust
- Level: 2
- School: Evocation
- Classes: Druid, Wizard
- Casting time: Action
- Range: Self
- Components: V, S, M (a chip of ice)
- Duration: Instantaneous
- Save: Constitution, half damage on a success
- Damage: 3d8 cold
- Area: 15-foot cone
- Target: Each creature in the area
- Higher levels: +1d8 damage per slot level above 2

A blast of freezing air sweeps out from your hands.
```
