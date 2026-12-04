# Character builds

How `build_character` creates a player character with a class and levels.

## Contents

- [What it builds](#what-it-builds)
- [The call](#the-call)
- [Build fields](#build-fields)
- [Read the result](#read-the-result)
- [Worked example](#worked-example)
- [Limits](#limits)

## What it builds

`build_character` creates a new player character of one class at level 1 to 20. It runs the same rules as character creation and **Level Up** in the Outset app: level 1 is built as the creation wizard builds it, then the later levels are gained in one level-up. The sheet gets its class features, subclass, Hit Points, spell slots, spells and starting equipment.

Nothing is guessed. A choice is filled in for you only when the rules leave no alternative. The subclass is always asked for, even when the rules offer only one.

The tool needs `actors:write` and a DM of the campaign. It spends no credits, rolls no dice and posts nothing to chat.

## The call

| Field | Value |
| --- | --- |
| `campaignId` | From `list_actor_campaigns` |
| `actorId` | An id you choose, new in the campaign. Keep it for every call of this build |
| `mode` | `preview` never writes. `apply` creates the actor once the build is complete |
| `build` | The object below. Load its strict schema with `get_authoring_payload_schema` and `contract: "characterBuild"`; an unknown key fails the call |

## Build fields

| Field | Required | Notes |
| --- | --- | --- |
| `name` | yes | 1 to 80 characters |
| `classId` | yes | An installed class id, such as `fighter`. One class only |
| `level` | yes | 1 to 20 |
| `speciesId` | when the rules have species | An installed species id, such as `human` |
| `backgroundId` | when the rules have backgrounds | An installed background id, such as `soldier` |
| `abilityScores` | yes | `method` (`standardArray`, `pointBuy` or `direct`) and `scores`, the base score by ability id before the background's increases |
| `backgroundAbilityBonuses` | when the background raises scores | By ability id: 2 for one of the background's abilities and 1 for a different one |
| `choices` | as asked | A map from choice id to a list of option ids. It holds species options, starting equipment (`class:<id>` and `background:<id>`), `languages:chosen`, origin feat picks, `subclass`, and every class choice of every level, spells included (by spell entry id) |
| `abilityScoreIncreases` | levels after 1 | By choice id, then ability id. For an Ability Score Improvement: 2 to one score or 1 to two |
| `featSpells` | levels after 1 | Spell picks of a feat taken at a level-up, keyed `<choiceId>::<option>`, each with `spellList`, `ability`, `cantripIds` and `spellIds` |
| `optionCantrips` | levels after 1 | By choice id, then option: the cantrip entry id an option applies to when the character has several eligible |
| `hitPointRolls` | optional | The player's own Hit Die results, one for each level after the first, in order. Omit it and every level takes the fixed value. Level 1 always takes the maximum |
| `gender` | optional | Free text shown on the sheet |
| `ownerMemberIds` | optional | `memberId` values from `get_actor_authoring_context`. The default is the calling DM, so name the player here |

You do not need to know the choice ids or option ids in advance. Send what you know and the result lists the rest. A wrong `classId`, `speciesId` or `backgroundId` returns the installed ids as `options`.

## Read the result

| `status` | Meaning |
| --- | --- |
| `incomplete` | Nothing was written, in either mode. Read `missingChoices` and `invalidChoices` |
| `valid` | `preview` only. The build is complete and `actor` is the sheet that apply would create |
| `created` | `apply` created the actor. `actor` holds the sheet and its `actorRevision` |

Each entry of `missingChoices` and `invalidChoices` has:

| Field | Use |
| --- | --- |
| `path` | Where the answer goes in `build`, such as `choices.fighting-style` or `abilityScoreIncreases.ability-score-improvement-4` |
| `count` | How many options to pick |
| `options` | The `id` values the choice accepts, each with a `label`; a spell option carries its `level`, and some carry `recommended` |
| `message` | What is wrong, for example "Subclass: choose 1 more." |
| `kind`, `level`, `label`, `selected` | The choice type, the character level it is made at, its name, and what the build already holds |
| `optional` | `true` when the choice may stay empty |

`stage` says how far the build got: `origin` (class, species or background unknown), `creation` (level 1) or `levelUp`. Choices of later levels are listed only once level 1 is complete, because their options depend on it. Expect at least two rounds for a character above level 1.

A spell choice offers only spells that no other pick of the build takes. A choice that prepares spells offers the spells the build has learned. An entry in `choices` that no rule asks for is reported as invalid with the message to remove it.

Ask the player for each choice, or tell the user which ones you made for them. These are the player's decisions. A starting equipment option is labelled only "Option A", so it also carries `contents`: `items` (each `name` and `quantity`) and `currency` (each `id`, `label` and `amount`). Show the user the contents of every option, not the labels.

## Worked example

A level 3 human fighter for a player. First preview with the origin only:

```json
{
  "campaignId": "<campaignId>",
  "actorId": "pc-brenna",
  "mode": "preview",
  "build": {
    "name": "Brenna",
    "ownerMemberIds": ["<memberId>"],
    "classId": "fighter",
    "level": 3,
    "speciesId": "human",
    "backgroundId": "soldier",
    "abilityScores": {
      "method": "standardArray",
      "scores": { "strength": 15, "dexterity": 14, "constitution": 13, "intelligence": 12, "wisdom": 10, "charisma": 8 }
    },
    "backgroundAbilityBonuses": { "strength": 2, "dexterity": 1 }
  }
}
```

The result is `incomplete` at stage `creation` with nine `missingChoices`. Two of them (option `b` left out):

```json
[
  {
    "path": "choices.fighting-style", "id": "fighting-style", "kind": "fighting-style", "level": 1,
    "label": "Choose a Fighting Style feat", "count": 1, "selected": [],
    "message": "Choose a Fighting Style feat: choose 1 more.",
    "options": [
      { "id": "Archery", "label": "Archery" }, { "id": "Defense", "label": "Defense" },
      { "id": "Great Weapon Fighting", "label": "Great Weapon Fighting" },
      { "id": "Two-Weapon Fighting", "label": "Two-Weapon Fighting" }
    ]
  },
  {
    "path": "choices.class:starting-package", "id": "class:starting-package", "kind": "equipment", "level": 1,
    "label": "Starting equipment", "count": 1, "selected": [],
    "message": "Starting equipment: choose 1 more.",
    "options": [
      { "id": "a", "label": "Option A", "contents": {
        "items": [{ "name": "Chain Mail", "quantity": 1 }, { "name": "Greatsword", "quantity": 1 }, { "name": "Flail", "quantity": 1 }, { "name": "Javelin", "quantity": 8 }, { "name": "Dungeoneer's Pack", "quantity": 1 }],
        "currency": [{ "id": "gp", "label": "Gold Piece", "amount": 4 }] } },
      { "id": "c", "label": "Option C", "contents": { "items": [], "currency": [{ "id": "gp", "label": "Gold Piece", "amount": 155 }] } }
    ]
  }
]
```

Preview again with the level 1 picks. The result is `incomplete` at stage `levelUp` and asks for `choices.subclass`. With that added the preview returns `valid`. Show the user the sheet, then send the same call with `mode: "apply"`:

```json
{
  "campaignId": "<campaignId>",
  "actorId": "pc-brenna",
  "mode": "apply",
  "build": {
    "name": "Brenna",
    "ownerMemberIds": ["<memberId>"],
    "classId": "fighter",
    "level": 3,
    "speciesId": "human",
    "backgroundId": "soldier",
    "abilityScores": {
      "method": "standardArray",
      "scores": { "strength": 15, "dexterity": 14, "constitution": 13, "intelligence": 12, "wisdom": 10, "charisma": 8 }
    },
    "backgroundAbilityBonuses": { "strength": 2, "dexterity": 1 },
    "choices": {
      "species-size": ["medium"],
      "human-skillful": ["acrobatics"],
      "human-versatile": ["alert"],
      "class:starting-package": ["a"],
      "background:starting-package": ["a"],
      "languages:chosen": ["Common Sign Language", "Draconic"],
      "starting-skill-proficiencies": ["Acrobatics", "Animal Handling"],
      "fighting-style": ["Archery"],
      "weapon-mastery": ["Club (Slow)", "Dagger (Nick)", "Greatclub (Push)"],
      "subclass": ["champion"]
    },
    "hitPointRolls": [7, 4]
  }
}
```

The result is `created`. Repeating apply with the same `actorId` and the same build returns the same actor. Then place the token with `place_actor_token` as for any sheet.

The ids above are from SRD 5.2.1. Other rules use other ids; read them from `options`.

## Limits

- One class. Multiclassing is done in the app.
- New characters only. An existing character gains levels with **Level Up** in the app. `update_actor` cannot change class, level, subclass, species or background.
- The `actorId` must be new, in preview too. A taken id fails with "Actor ID already exists.", or with "Actor ID was used with a different creation draft." when it was created from other input. Choose a new id.
- To give the character an item no equipment option offers, add an `inventory` row with `update_actor` after creation, sending every existing row too (see [sheet drafts](sheet-drafts.md)).
- After creation the sheet is an ordinary character sheet. Never replace its `abilities` list with `update_actor`: class features and spells are rows in it.
