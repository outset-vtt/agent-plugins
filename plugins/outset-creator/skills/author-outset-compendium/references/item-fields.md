# Item fields: items, magic items, weapons, armor, potions, consumables

Contents:

- [Fields every item type takes](#fields-every-item-type-takes)
- [Item sections](#item-sections)
- [Weapon](#weapon)
- [Armor and shields](#armor-and-shields)
- [Potion and Consumable](#potion-and-consumable)
- [Examples](#examples)

Read [field values](field-values.md) first for the rules every entry shares and for the action section fields (`Attack`, `Hit`, `On hit`, `Save`, `Area`, `Target`, `Range`, `Effect`).

## Fields every item type takes

No field is required for `Item`, `Magic item`, `Consumable` or `Potion`. A plain `Item` with only `Weight` and `Cost` is valid.

| Field | Accepted | Blocked |
| --- | --- | --- |
| `Rarity` | Any text: `Uncommon` | |
| `Requires attunement` | `Yes` or `No` | `by a wizard` |
| `Equipment slot` | `Head`, `Neck`, `Cloak`, `Body armor`, `Hands`, `Waist`, `Feet`, `Main hand`, `Off hand`, `Ring I`, `Ring II`. Two slots at once: `Main hand and Off hand` | `Ring`, `Finger`, `Back`, `Armor` |
| `Charges` | A whole number of 1 or more: `3` | `0` |
| `Recharge` | `All charges at dawn`, `1d4 charges at dawn`, `1d6 + 1 charges at dawn`, `Long rest`, `Short rest`, `Never` | `2 charges at dawn`, `Daily`, `At dusk`. `Recharge` without `Charges` |
| `Weight` | A decimal number with `lb` or `kg`: `0.1 lb`, `3 lb`, `1 kg` | `3`, `1/2 lb` |
| `Cost` | Any text: `50 gp` | |
| `Category` | Optional. Overrides the inventory category the type sets: `weapon`, `armor`, `gear`, `consumable`, `tool`, `magicItem`, `other` | `treasure`, `ammunition` |

An item with no `Equipment slot` can never be equipped. Give a `Magic item` a slot whenever a section says `Requires: Equipped`. Weapons and armor get their slots from their type.

`Damage`, `Properties` and `Armor Class` run only on `Type: Weapon` and `Type: Armor`. On a `Magic item` they stay text. For a magic sword, use `Type: Weapon` and add `Rarity`, `Requires attunement` and sections.

## Item sections

**Passive.** Needs `Requires` and at least one `Effect`, or the file is blocked.

| Field | Accepted | Blocked |
| --- | --- | --- |
| `Requires` | `Carried`, `Equipped`, `Attuned`, `Equipped and attuned` | `Always` |
| `Effect` | `+1 Armor Class`. `+10 Speed`. `-5 Speed`. `+2 Strength` (any of the six ability scores). Several `Effect` lines are allowed | `+1 to attack rolls`, `+1 to saving throws`, `Advantage on Stealth checks`, `Resistance to fire damage`, `+2 Initiative`, `+5 Hit Points` |

Do not add a `Passive` section to `Armor` or a `Shield`. It replaces the Armor Class the armor grants.

**Action, Bonus action, Reaction.** The action section fields, plus:

| Field | Accepted | Blocked |
| --- | --- | --- |
| `Requires` | `Equipped`, `Attuned`, `Equipped and attuned`. Omit it for an item that works from the pack | `Carried` |
| `Cost` | `1 charge`, `2 charges`. At 0 charges the action is blocked | `1 use` |
| `Consumed` | `Yes` spends one of the item on each use. `No` keeps it | |
| `Healing` | `2d4 + 2 hit points`. A healing roll for the user | |
| `Uses` | Never. Give the item `Charges` | `1/Day` |

A section with `Healing` runs only `Healing` and `Consumed`. `Requires`, `Cost` and `Target` beside it stay text, so the charge is not spent. For a charged heal, use `Cost`, `Target` and `Effect: Regain 10 hit points` with a whole number.

A section with `Cost` and prose spends the charge and leaves the prose manual. A section with prose only is kept as text on the item.

**Trait.** Prose only. Use it for rules the format cannot express, such as a curse.

## Weapon

No sections are needed. The attack rolls 1d20 plus the wielder's ability modifier and proficiency bonus. A hit rolls `Damage` plus the same modifier.

| Field | Required | Accepted | Blocked |
| --- | --- | --- | --- |
| `Damage` | Yes | `1d8 slashing`. `1d8 + 1 slashing`. One damage type rolls | `1d8` with no type. `d8` |
| `Properties` | No | A list. `Finesse` uses the higher of Strength and Dexterity. `Versatile (1d10)` adds a two-handed damage roll. `Two-Handed` takes both hands. `Ammunition` makes the weapon ranged. Others, such as `Light` or `Thrown (range 20/60)`, are recorded as text | |
| `Range` | No | `80/320 feet`. `30 feet`. Makes the weapon ranged; attacks use Dexterity | `30 to 60 feet` |
| `Weapon category` | No | `Simple` or `Martial` | `Exotic` |

A magic weapon's bonus to attack rolls has no field. Put a damage bonus in `Damage` (`1d8 + 1 slashing`) and write the attack bonus as `Trait` prose.

## Armor and shields

No sections are needed. Body armor goes in the Body armor slot and a shield in the Off hand slot.

| Field | Required | Accepted | Blocked |
| --- | --- | --- | --- |
| `Armor Class` | Yes | `16`. `14 + Dex (max 2)`. `11 + Dex`. `+2` for a shield. Applies while equipped | `13 + Con` |
| `Armor category` | No | `Light`, `Medium`, `Heavy`, `Shield` | `Plate` |
| `Strength requirement` | No | A whole number: `13`. Shown on the sheet | `Str 13` |
| `Stealth` | No | `Disadvantage`. Stealth checks roll with Disadvantage while equipped | `Advantage` |

## Potion and Consumable

The two types behave the same. Every action on them spends one of the item unless the section says `Consumed: No`.

- **Healing:** in an `Action` or `Bonus action`, write `Effect: Regain 2d4 + 2 hit points` or `Effect: Regain 10 hit points`. It is a healing roll for the drinker. A `Target` line beside it stays text.
- **Not accepted:** `Effect: Gain 10 temporary hit points` blocks on these two types. Write it as prose.
- **Any other effect:** write prose and add `- Target: Self`. The line makes a usable action that spends one of the item. With prose alone nothing is spent.
- **Thrown or burst consumables:** use the `Attack` or `Save` pattern.

## Examples

Charged magic item. `Cost` is automated and the prose is manual:

```markdown
# Lantern of Revealing

- Type: Magic item
- Id: lantern-of-revealing
- Rarity: Uncommon
- Charges: 3
- Recharge: All charges at dawn

## Action: Reveal

- Cost: 1 charge

For 1 minute, invisible creatures within 30 feet of the lantern are visible.
```

Worn magic item with a passive bonus and a charged action:

```markdown
# Amulet of the Reed King

- Type: Magic item
- Id: amulet-of-the-reed-king
- Rarity: Rare
- Requires attunement: Yes
- Equipment slot: Neck
- Charges: 3
- Recharge: 1d4 charges at dawn

## Passive: Warding

- Requires: Equipped and attuned
- Effect: +1 Armor Class

## Action: Invoke Ward

- Requires: Equipped and attuned
- Cost: 1 charge
- Target: Self
- Effect: Gain 5 temporary hit points
```

Weapon:

```markdown
# Boar Spear

- Type: Weapon
- Id: boar-spear
- Damage: 1d8 piercing
- Properties: Versatile (1d10), Thrown (range 20/60)
- Weapon category: Martial
- Weight: 4 lb
- Cost: 5 gp
```

Armor:

```markdown
# Bog Iron Mail

- Type: Armor
- Id: bog-iron-mail
- Armor Class: 16
- Armor category: Heavy
- Strength requirement: 13
- Stealth: Disadvantage
- Weight: 55 lb
- Cost: 75 gp
```

Potion:

```markdown
# Marsh Tonic

- Type: Potion
- Id: marsh-tonic
- Rarity: Common
- Weight: 0.5 lb
- Cost: 50 gp

## Bonus action: Drink

- Effect: Regain 2d4 + 2 hit points
```
