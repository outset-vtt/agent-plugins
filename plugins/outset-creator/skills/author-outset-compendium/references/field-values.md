# Field values: every entry, action sections and monsters

Contents:

- [How the import judges a line](#how-the-import-judges-a-line)
- [Every entry](#every-entry)
- [Entry types](#entry-types)
- [Naming other entries](#naming-other-entries)
- [Action sections](#action-sections)
- [Monster fields](#monster-fields)
- [Monster sections](#monster-sections)

Items are in [item fields](item-fields.md). Species, backgrounds, feats and spells are in [character option fields](character-option-fields.md).

## How the import judges a line

| Line | Result |
| --- | --- |
| Supported field, accepted value | **Automated** |
| Supported field, any other value | **Needs clarification**. Blocks the whole file |
| Missing required field, `##` heading without a kind, section kind the type does not allow | Error. Blocks the whole file |
| Field name the type does not list | Kept as text with a warning. Does not block |
| Prose in a section, any table except a monster's ability table | **Manual** text |

Use only the forms in the "Accepted" columns. The "Blocked" columns show forms that fail.

## Every entry

| Line | Rule |
| --- | --- |
| `# Title` | Starts an entry. One file holds any number of entries, up to 1 MiB. Text before the first title is an error |
| `- Type:` | Required. See the next table |
| `- Id:` | Lowercase letters, digits and hyphens: `mire-lurker`. Without it the Id is the title in lowercase with hyphens. Two entries in one file cannot share an Id |
| `- Source:`, `- Attribution:` | Any text. Recorded on the entry |
| `## Kind: Name` | A section. Any section also takes its own `- Id:` |

Field names and `Type` values are not case-sensitive. A list splits on commas, `and` and `or`. A list that contains a semicolon splits only on semicolons, which keeps a name such as `Clothes, Traveler's` whole.

## Entry types

| `Type` | Also accepted | Section kinds allowed |
| --- | --- | --- |
| `Monster` | `Creature` | `Trait`, `Action`, `Bonus action`, `Reaction`, `Legendary action` |
| `Species` | `Race` | `Trait`, `Choice` with `### Option: Name` children |
| `Background` | | `Trait` |
| `Feat` | | `Passive`, `Action`, `Bonus action`, `Reaction`, `Trait` |
| `Spell` | | None |
| `Item`, `Magic item`, `Weapon`, `Armor`, `Consumable`, `Potion` | `Wondrous item` (magic item), `Armour` and `Shield` (armor) | `Passive`, `Action`, `Bonus action`, `Reaction`, `Trait` |

Any other `Type` blocks the file, including `Class`, `Tool` and `Gear`.

## Naming other entries

`Spell`, `Feat`, `Tool proficiencies` and `Equipment` name an entry of SRD 5.2.1 or of the user's own project by its display name. Three forms work: `Fire Bolt`, `Fire Bolt (dnd-srd-5-2-1-spells)` and `dnd-srd-5-2-1-spells:fire-bolt`. A name or pack that matches nothing blocks the file. Parentheses after a name are read as a pack, so `Magic Initiate (Cleric)` blocks; write `Magic Initiate`.

Ability scores take the full name or its first three letters. Skills are the eighteen SRD skills.

## Action sections

`Action`, `Bonus action` and `Reaction` sections on monsters, items and feats, and `Legendary action` sections on monsters, share these fields. A section uses one pattern:

| Pattern | Lines |
| --- | --- |
| Attack | `Attack`, then optional `Hit` and `On hit` |
| Save | `Save`, then optional `Hit`, `Area`, `Target` and `Range` |
| Effect | `Effect`, then optional `Target` and `Range` |
| Text only | Prose. Manual |

| Field | Accepted | Blocked |
| --- | --- | --- |
| `Attack` | `Melee, +7 to hit, reach 10 feet, one target`. `Ranged, +4 to hit, range 80/320 feet, one target`. `Melee, +5 to hit, reach 10 feet, up to 2 targets`. `+5 to hit` alone | No bonus. `Melee or Ranged, ...` |
| `Hit` | `2d6 + 4 slashing damage`. `5 bludgeoning damage`. `1d10 + 3 piercing damage plus 2d6 poison damage`. `7 (1d8 + 3) piercing damage` rolls the dice | `1d10 + STR piercing damage`. A `Hit` with no `Attack` or `Save` in the section |
| `On hit` | A condition, with an escape DC if it has one: `Poisoned`, `Grappled (escape DC 14)` | A name that is not a condition. No `Attack` in the section |
| `Save` | `Dexterity 14`. `Dexterity 14, half damage on a success`. `Dexterity 14, no damage on a success` | `DC 14 Dexterity`. `Save` with `Attack` in one section. `Save` with `Effect` in one section |
| `Area` | `15-foot cone`. `30-foot line, 5 feet wide`. `20-foot-radius sphere`. `10-foot cube`. `15-foot emanation` | `cone 15 feet`. `20-foot cylinder`. No `Save` in the section |
| `Target` | `Self`, `One creature`, `Up to 3 creatures` | `All allies` |
| `Range` | `30 feet`. Use it with `Target` | `30/60 feet` |
| `Effect` | `Gain 5 temporary hit points`. `Regain 10 hit points`. The number is a whole number. Without `Target` it applies to the user. Several `Effect` lines are allowed | Dice. Any other sentence |

After `Attack`, every damage type in `Hit` rolls. After `Save`, only the first damage type rolls and the rest stays text.

`On hit` conditions: Blinded, Charmed, Deafened, Exhaustion, Frightened, Grappled, Incapacitated, Invisible, Paralyzed, Petrified, Poisoned, Prone, Restrained, Stunned, Unconscious. The sheet offers to apply the condition after a hit.

Write any other outcome (a condition on a failed save, forced movement, an ongoing effect) as prose in the section. It stays manual and the fields beside it still run.

Three fields belong to one owner each and block everywhere else:

| Field | Monster | Item | Feat |
| --- | --- | --- | --- |
| `Uses` | Accepted | Blocked | Blocked |
| `Requires` | Blocked | Accepted | Blocked |
| `Cost` | Blocked | Accepted | Blocked |

## Monster fields

| Field | Required | Accepted | Blocked |
| --- | --- | --- | --- |
| `Size` | Yes | `Tiny`, `Small`, `Medium`, `Large`, `Huge`, `Gargantuan`. It sets the token size | `Medium or Small` |
| `Creature type` | Yes | Any text | |
| `Alignment` | Yes | Any text | |
| `Armor Class` | Yes | `15`. `15 (natural armor)` | `natural 15` |
| `Hit Points` | Yes | `84`. `84 (8d10 + 40)`. The dice are recorded, not rolled | `8d10 + 40` |
| `Speed` | Yes | `30 feet`. `30 feet, swim 30 feet`. `0 feet, fly 30 feet`. The walking speed comes first and runs; the rest is recorded as text | `fly 30 feet` |
| Ability scores | Yes | The table below, or six lines such as `Strength: 17` | A missing score |
| `Challenge` | Yes | `5 (1,800 XP)`. `1/4`. `0 (10 XP)`. It sets the proficiency bonus | `CR 5` |
| `Proficiency bonus` | No | `+3`. Overrides the bonus from `Challenge` | `three` |
| `Saving throws` | No | `Constitution +6, Wisdom +4`. Without a total, the total is the modifier plus the proficiency bonus | `Fortitude +6` |
| `Skills` | No | `Perception +5, Stealth +4` | A name that is not an SRD skill |
| `Senses` | No | `Darkvision 60 feet, Blindsight 30 feet, Tremorsense 60 feet, Truesight 120 feet`. These set what the token sees. Other parts, such as `Passive Perception 13` or a sense followed by a parenthesis, stay text | |
| `Languages` | No | Any text. Manual | |
| `Legendary actions` | No | `3` | `0` |
| `Legendary resistance` | No | `3/Day` | `three per day` |

A printed save or skill total that differs from the derived value is kept exact.

The ability table needs all six columns. A cell is a score, with or without its modifier: `17` or `17 (+3)`.

```markdown
| STR | DEX | CON | INT | WIS | CHA |
| --- | --- | --- | --- | --- | --- |
| 17 | 12 | 15 | 3 | 10 | 5 |
```

Monsters have no field for resistances, immunities, vulnerabilities, condition immunities, initiative or gear. As bullets they stay text and raise a warning. Write them as prose in a `## Trait:` section.

## Monster sections

- **Trait:** prose only. A field inside a `Trait` does not run.
- **Action, Bonus action, Reaction:** the action fields above, plus `Uses`.
- **Legendary action:** the action fields above. The entry needs `Legendary actions: N` at the top or the file is blocked. Each legendary action spends one use.
- **Uses:** `2/Day`, `Recharge 5-6`, `Recharge 6`, `Recharge after a Short or Long Rest` or `2/Rest`. `3 times` blocks. The sheet counts uses for two sections per monster; a third section's limit stays text.
- **Multiattack:** write `## Action: Multiattack` with one sentence of prose in the form `The lurker makes two Bite attacks.` or `The lurker makes one Bite attack and two Claw attacks.` Each name must match another section of the entry. The review marks the sentence Manual, and the import records the listed attacks in order on the sheet. Any other wording, such as `The lurker makes two attacks.`, stays plain text.
