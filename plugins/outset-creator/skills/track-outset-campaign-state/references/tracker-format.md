# Tracker source format

Read this when writing or editing a tracker source. [The worked tracker](worked-tracker.md) is a complete example.

## Contents

- File layout
- Frontmatter keys
- Fields
- Expressions and three-valued logic
- Computed values
- Actions
- Markdown body
- Live interaction facts
- Limits

## File layout

A tracker source is one UTF-8 text file, by convention named `<key>.tracker.md`: YAML frontmatter between `---` lines, then a Markdown body. Send the whole file as the `source` string.

The source holds the definition only, never current values. The YAML is strict: duplicate keys, anchors, aliases, explicit tags and unknown properties are compile errors with line numbers.

## Frontmatter keys

| Key | Value |
| --- | --- |
| `kind` | `campaign-tracker` |
| `schemaVersion` | `1` |
| `key` | Author id for the tracker |
| `title` | Display title, up to 200 characters |
| `fields` | Map of field id to declaration |
| `computed` | Optional map of computed id to expression |
| `actions` | Optional map of action id to declaration |

The `key` and every other id (fields, columns, computed values, actions, inputs) match `[a-z][a-z0-9_]*`, at most 64 characters.

## Fields

Every field has `type` and `label` (up to 200 characters). Optional on any field: `help` (up to 1,000 characters), `default`, and `observation`. Set `observation: true` on a note of live game data the DM saw, such as who carries an item; the app labels it a manual observation.

| `type` | Extra keys | Value when recorded |
| --- | --- | --- |
| `boolean` | none | `true` or `false` |
| `number` | `integer` (true or false), `min`, `max` | A finite number inside the bounds |
| `text` | `maxLength` (1 to 4096, default 4096), `multiline` | A string |
| `enum` | `options`: list of `{ value, label }`, at most 64 | One option `value` |
| `reference` | `target`: `scene`, `document`, `note`, `actor` or `interaction` | `{ "kind": "<target>", "id": "..." }`, plus optional `section` for a document |
| `table` | `columns`: map of column id to a scalar declaration (`type`, `label` and that type's extra keys), 1 to 16 columns | A list of rows, each `{ "rowId": "<UUID>", "cells": { ... } }` |

Rules that are easy to miss:

- A field with no `default` starts not recorded, even in a `fresh` install.
- Reference fields cannot declare a default.
- Give a table `default: []` when "none yet" is the true starting state. Without it the table starts unknown, which is not the same as empty.
- A table cannot contain a table.
- A reference whose target is later deleted stays in the tracker as an unresolved reference with its id.
- Model a clock as a `number` with `integer: true`, `min`, `max` and `default: 0`.

## Expressions and three-valued logic

An expression is a bare scalar (a literal) or a map with exactly one of these keys:

| Key | Form | Result |
| --- | --- | --- |
| `literal` | `{ literal: 3 }` | The value. A bare `3`, `true` or `rescued` is shorthand |
| `field` | `{ field: miller_fate }` | The field's current value |
| `computed` | `{ computed: can_pay_reward }` | Another computed value |
| `input` | `{ input: steps }` | An action input. Allowed only inside that action |
| `live` | `{ live: cellar_door.locked }` | A live fact of an interaction reference field |
| `isSet` | `{ isSet: { field: miller_fate } }` | True when the operand is recorded |
| `not` | `{ not: <expr> }` | Boolean negation |
| `eq`, `ne`, `lt`, `lte`, `gt`, `gte` | `{ gte: [<expr>, <expr>] }` | Comparison of two operands of the same type |
| `all`, `any` | `{ all: [<expr>, ...] }` | Boolean and, boolean or |

Conditions have three results: true, false and unknown.

- A comparison with a not-recorded operand is unknown.
- `not` of unknown is unknown.
- `all` is false as soon as one operand is false, even if another is unknown. `any` is true as soon as one operand is true. Otherwise an unknown operand makes the result unknown.
- `isSet` is always true or false. Use it to test whether something is recorded; comparing with a null literal is a compile error.

Operands are type-checked: comparing a number with text, or a table with anything, is an error. Expressions nest at most 16 levels.

## Computed values

`computed` maps an id to one expression. A computed id cannot reuse a field id. Computed values read fields, live facts and other computed values, never action inputs, and cannot form a cycle. Use them to name the conditions an adventure depends on, then reference them from guards and conditional blocks.

## Actions

```yaml
actions:
  advance_alarm:
    label: Advance the cult alarm
    when: { lt: [{ field: cult_alarm }, 6] }
    inputs:
      steps: { type: number, label: Steps, integer: true, min: 1, max: 3 }
    effects:
      - { increment: { field: cult_alarm, by: { input: steps } } }
```

| Key | Value |
| --- | --- |
| `label`, `help` | Button label (required) and optional explanation |
| `inputs` | Optional map of input id to declaration, at most 16. A scalar input uses the same keys as a scalar field. A row input is `{ type: row, label, table: <table field id> }` and takes the `rowId` of a current row. Inputs are required unless `required: false` |
| `when` | Optional boolean guard. It can read fields, computed values, live facts and this action's inputs |
| `effects` | Ordered list, at most 32 |

Effects:

| Effect | Keys | Does |
| --- | --- | --- |
| `set` | `field`, `value` | Writes a scalar field |
| `increment` | `field`, `by` (default 1) | Adds to a number field |
| `appendRow` | `field`, `cells` | Adds a row to a table. The caller supplies the new row id |
| `updateRow` | `field`, `row`, `cells` | Changes the named cells of the row given by a row input |
| `removeRow` | `field`, `row` | Deletes the row given by a row input |

Effect values (`value`, `by`, each cell) are a literal, a `field` reference or an `input` reference. An action applies as one change: if the result breaks a field's bounds, nothing is written. It cannot set the same scalar twice or edit the same row input twice.

A guard enables the action only when it is true. Actions change tracker values only; they cannot roll dice, move tokens, open doors or edit sheets.

## Markdown body

The body is what the DM reads in the app: Markdown plus:

- `{{state.<field id>}}` shows a field value.
- `{{computed.<computed id>}}` shows a computed value.
- `{{live.<field id>.<fact>}}` shows a live fact.
- A conditional block. Each tag sits on its own line, and the condition is a computed value:

```text
{{#if computed.cult_alerted}}
The cult has moved the prisoners to the upper loft.
{{else}}
The prisoners are still in the cellar.
{{/if}}
```

- A control block that places an editable field or an action button:

````text
```tracker
type: field
field: cult_alarm
```

```tracker
type: action
action: advance_alarm
```
````

Tags are not allowed in headings, link or image URLs, inline code or code fences. Any other `{{` is a compile error. Values are inserted as plain text. Enum values display their label, references the target's name, and a not-recorded value "Not recorded". A conditional whose condition is unknown shows a "Not recorded" placeholder, not its else branch. Group related controls under headings; the app shows each heading as a section.

## Live interaction facts

A `reference` field with `target: interaction` points at one door, prop, creature or modular terrain interaction in a scene. A tracker can read, never write, four of its facts: `state` (text), `locked`, `discovered` and `configured` (booleans).

- Read them as `{ live: <field id>.<fact> }` in expressions and `{{live.<field id>.<fact>}}` in the body.
- The value is unknown while the field is not recorded or the target cannot be read.
- Live values are never stored. The receipt of an action whose guard read one keeps the observed value.
- The reference id is a JSON array written as a string. Take `sceneId` and the target from `list_entity_interactions`: `["<sceneId>","prop","<entityId>"]`, `["<sceneId>","creature","<entityId>"]`, `["<sceneId>","rasterDoor","<doorId>"]` or `["<sceneId>","modularTerrain","<entityId>","<interactionId>"]`. As a field value: `{ "kind": "interaction", "id": "[\"<sceneId>\",\"rasterDoor\",\"<doorId>\"]" }`.
- Props, creatures and modular terrain resolve only after their interaction behavior is saved. Doors on a map image resolve without that step.

## Limits

- Source: 64 KiB. Fields per tracker: 128. Rows per table: 100.
- One text value: 4 KiB. All values together: 256 KiB.
- Effects per action and edits per state update: 32. Reason text: 2,000 characters.

Passing a limit is an error; nothing is truncated.
