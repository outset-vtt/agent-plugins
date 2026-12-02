# Field values the importer accepts

A supported field with a value written another way is marked **Needs clarification** and blocks the whole file. These are the accepted forms. Field names are not case-sensitive.

## Every entry

- **Id:** lowercase letters, digits and hyphens. Two entries in one file cannot share an `Id`.
- **Text before the first `# Title`** is an error.

## Monster

| Field | Accepted form |
| --- | --- |
| `Size` | `Tiny`, `Small`, `Medium`, `Large`, `Huge` or `Gargantuan` |
| `Armor Class` | A number, optionally with its source: `15 (natural armor)` |
| `Hit Points` | A number, optionally with dice: `84 (8d10 + 40)`. The dice are recorded, not rolled |
| `Speed` | Walking speed first, other modes after it: `30 feet, swim 30 feet`. Only the walking speed runs |
| `Challenge` | Starts with the rating: `5 (1,800 XP)` or `1/4`. It sets the proficiency bonus unless `Proficiency bonus` is given |
| `Saving throws`, `Skills` | SRD ability and skill names with the printed total: `Constitution +6, Wisdom +4` |
| `Legendary resistance` | `2/Day` |

Monster action sections:

- **Attack:** `Melee, +7 to hit, reach 10 feet, one target` or `Ranged, +4 to hit, range 80/320 feet, one target`. The bonus is required.
- **Hit:** `2d6 + 4 slashing damage`. It needs an `Attack` or `Save` line in the same section.
- **On hit:** an SRD condition, as in `Grappled (escape DC 14)`. It needs an `Attack` line.
- **Save:** ability, then DC: `Dexterity 14, half damage on a success` or `Dexterity 14`. Not `DC 14 Dexterity`. One section takes `Attack` or `Save`, not both. A save section only rolls damage, so do not add an `Effect` line to it; write other outcomes as prose.
- **Area:** `15-foot cone`, `30-foot line, 5 feet wide` or `20-foot-radius sphere`. It needs a `Save` line.
- **Uses:** `2/Day`, `Recharge 5-6` or `Recharge after a Short or Long Rest`. Monster actions only.
- **Target** with **Effect** (no attack or save): `Target` is `Self`, `One creature` or `Up to N creatures`; `Effect` is `Gain N temporary hit points` or `Regain N hit points` with N a whole number.
- A `## Legendary action:` section needs `Legendary actions: N` at the top of the entry.
- Multiattack has no fields. Write it as prose; it stays manual.

## Items

| Field | Accepted form |
| --- | --- |
| `Equipment slot` | `Head`, `Neck`, `Cloak`, `Body armor`, `Hands`, `Waist`, `Feet`, `Main hand`, `Off hand`, `Ring I` or `Ring II` |
| `Recharge` | `All charges at dawn`, dice such as `1d4 charges at dawn`, `Long rest`, `Short rest` or `Never`. It needs a `Charges` line |
| `Weight` | A number with `lb` or `kg`: `0.1 lb` |
| Weapon `Range` | `80/320 feet` |
| `Weapon category` | `Simple` or `Martial` |
| `Armor category` | `Light`, `Medium`, `Heavy` or `Shield` |
| Armor `Armor Class` | `16`, `14 + Dex (max 2)`, `11 + Dex`, or `+2` for a shield |
| `Stealth` | `Disadvantage` |

Item sections:

- **Passive:** needs `Requires` (`Carried`, `Equipped`, `Attuned` or `Equipped and attuned`) and `Effect` (`+N Armor Class` or `+N Speed`).
- **Action, Bonus action, Reaction:** `Requires` is `Equipped`, `Attuned` or `Equipped and attuned`. `Carried` is not accepted here; omit `Requires` for an item that works from the pack. `Cost` is `1 charge` or more. `Target` is `Self`, `One creature` or `Up to N creatures`. `Effect` is `Gain N temporary hit points` or `Regain N hit points` with N a whole number.
- **Potion or Consumable:** `Effect: Regain 2d4 + 2 hit points` is a healing roll. Dice in `Effect` work only on these two types.
- Items do not take `Uses`. Give the item `Charges`.

A charged item whose power the format cannot express still spends its charge. Leave out `Effect` and write the power as prose:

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

`Cost` is automated (the action is blocked at 0 charges) and the prose is manual.

## Species

- **Speed:** one number of feet: `30 feet`. Other movement modes are not accepted on this line. Put a swim, climb or fly speed in a `Trait` as prose.
- **Darkvision:** a number of feet.
- **Trait** fields: `Hit point maximum: +1 per level` (one trait only), `Spell`, `Skill proficiency`, `Feat`. Anything else in a trait is kept as text.
- **Choice:** `Choose: 1`, optional `Spellcasting ability`, and `### Option:` children.

## Spell

- **Level:** `Cantrip` or `1` to `9`.
- **Classes:** SRD spellcasting classes.
- **Range:** `Self`, `Touch` or a number of feet.
- One of `Attack` (`Ranged spell attack` or `Melee spell attack`, with `Damage: 1d10 fire`), `Save` or `Healing` (`2d8 + spellcasting modifier` or `1d4 + 4`).
- **Save:** the ability with no DC: `Dexterity, half damage on a success`. The caster's save DC applies.
- **Target:** `Self`, `One creature`, `Up to N creatures` or `Each creature in the area`.
- **Higher levels:** `+1d8 damage per slot level above 2`. The die size must match `Damage` and the number must be the spell's level. Leveled spells only.
- **Cantrip scaling:** `2d10 at level 5, 3d10 at level 11, 4d10 at level 17`. Cantrips only.

## Feat

- **Category:** `Origin`, `General`, `Fighting Style` or `Epic Boon`.
- **Ability score increase:** `+1 Strength or Dexterity`.
- **Passive** sections need an `Effect` in one of the forms the guide lists, such as `+2 to ranged weapon attack rolls` or `Advantage on Perception checks`.
