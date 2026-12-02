# Worked tracker: The Sunken Mill

Read this when you need a complete source to adapt. It tracks a small adventure: a kidnapped miller, a cult whose alarm rises as the party makes noise, a ledger to recover and a reward. It compiles as written.

## Contents

- What it demonstrates
- The source
- Values after a fresh install
- What the actions do

## What it demonstrates

- A text field, an enum outcome, two boolean flags and a bounded integer clock.
- An actor reference marked as a manual observation, and an interaction reference read through live facts.
- A table with a known-empty default.
- Three computed conditions, one of them over a live fact.
- A guarded clock action with a bounded input, an append action, a row action and a guarded one-time flag.

## The source

````markdown
---
kind: campaign-tracker
schemaVersion: 1
key: sunken_mill
title: The Sunken Mill
fields:
  narrative_date:
    type: text
    label: Narrative date
    maxLength: 120
  miller_fate:
    type: enum
    label: Miller Odran's fate
    options:
      - { value: rescued, label: Rescued }
      - { value: dead, label: Dead }
      - { value: missing, label: Still missing }
  cult_alarm:
    type: number
    label: Cult alarm clock
    help: 0 is quiet. At 4 the cult moves the prisoners. 6 is the maximum.
    integer: true
    min: 0
    max: 6
    default: 0
  ledger_found:
    type: boolean
    label: Smuggling ledger recovered
    default: false
  reward_paid:
    type: boolean
    label: Reeve paid the reward
    default: false
  ledger_holder:
    type: reference
    label: Who carries the ledger
    target: actor
    observation: true
    help: A note of what the DM saw. The character sheet stays authoritative.
  cellar_door:
    type: reference
    label: Cellar door
    target: interaction
  clues:
    type: table
    label: Clues found
    default: []
    columns:
      clue: { type: text, label: Clue, maxLength: 200 }
      found_in: { type: text, label: Found in, maxLength: 120 }
      shared: { type: boolean, label: Shared with the reeve }
computed:
  cult_alerted:
    gte: [{ field: cult_alarm }, 4]
  cellar_unlocked:
    eq: [{ live: cellar_door.locked }, false]
  can_pay_reward:
    all:
      - { eq: [{ field: miller_fate }, rescued] }
      - { eq: [{ field: ledger_found }, true] }
      - { eq: [{ field: reward_paid }, false] }
actions:
  advance_alarm:
    label: Advance the cult alarm
    help: Use when the party makes noise or leaves a witness.
    when: { lt: [{ field: cult_alarm }, 6] }
    inputs:
      steps: { type: number, label: Steps, integer: true, min: 1, max: 3 }
    effects:
      - { increment: { field: cult_alarm, by: { input: steps } } }
  record_clue:
    label: Record a clue
    inputs:
      clue: { type: text, label: Clue, maxLength: 200 }
      found_in: { type: text, label: Found in, maxLength: 120, required: false }
    effects:
      - appendRow:
          field: clues
          cells: { clue: { input: clue }, found_in: { input: found_in }, shared: false }
  share_clue:
    label: Mark a clue shared
    inputs:
      row: { type: row, label: Clue, table: clues }
    effects:
      - updateRow: { field: clues, row: { input: row }, cells: { shared: true } }
  pay_reward:
    label: Record the reward payment
    help: Records the payment only. Grant the coins on the character sheets.
    when: { computed: can_pay_reward }
    effects:
      - { set: { field: reward_paid, value: true } }
---
# The Sunken Mill

## Now

Date: **{{state.narrative_date}}**. Cult alarm: **{{state.cult_alarm}}** of 6.

```tracker
type: field
field: narrative_date
```

```tracker
type: field
field: cult_alarm
```

```tracker
type: action
action: advance_alarm
```

{{#if computed.cult_alerted}}
The cult has moved the prisoners to the upper loft.
{{else}}
The prisoners are still in the cellar.
{{/if}}

## Cellar

Cellar door: {{state.cellar_door}}, currently {{live.cellar_door.state}}.

```tracker
type: field
field: cellar_door
```

## Outcome

```tracker
type: field
field: miller_fate
```

```tracker
type: field
field: ledger_found
```

```tracker
type: field
field: ledger_holder
```

```tracker
type: action
action: pay_reward
```

## Clues

```tracker
type: field
field: clues
```

```tracker
type: action
action: record_clue
```

```tracker
type: action
action: share_clue
```
````

## Values after a fresh install

Fields with a `default` start at it. The rest start not recorded.

```json
{
  "narrative_date": null,
  "miller_fate": null,
  "cult_alarm": 0,
  "ledger_found": false,
  "reward_paid": false,
  "ledger_holder": null,
  "cellar_door": null,
  "clues": []
}
```

Computed values at that point:

| Computed value | Result | Why |
| --- | --- | --- |
| cult_alerted | false | 0 is not at least 4 |
| cellar_unlocked | unknown | The cellar door reference is not recorded, so its live fact is unknown |
| can_pay_reward | false | The ledger flag is false, which decides `all` even though the miller's fate is not recorded |

## What the actions do

| Action | Available at install | Notes |
| --- | --- | --- |
| advance_alarm | Yes | Input `steps` must be 1 to 3. At 5 a step of 2 fails validation because the result passes `max`, and nothing is written. At 6 the guard is false |
| record_clue | Yes | Appends one row, so the call needs one new UUID v4 in `rowIds`. The second input is optional and stores not recorded when omitted |
| share_clue | Yes, once a row exists | The `row` input takes the `rowId` of a current clue row |
| pay_reward | No | Reasons at install: "Miller Odran's fate is not recorded" and "Smuggling ledger recovered is no but must equal yes". It becomes available after the fate is set to rescued and the ledger flag is true, and it disables itself by setting the paid flag |

The payloads that run these actions are in [requests and recovery](requests-and-recovery.md).
