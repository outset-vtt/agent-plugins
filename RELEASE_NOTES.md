# Outset Creator 0.6.0

This release needs the matching Outset server release. The skills describe tools and package fields that older servers do not have.

## What your agent can now do

- **Start an encounter.** `script-outset-encounters` takes an encounter from tokens on the map, or from a preset, to ready: it places participants, enters or rolls initiative and reports what still blocks the start. It starts the encounter, which every player sees at once, only on your go-ahead.
- **Build a levelled character.** `manage-outset-characters` builds a new player character of one class at level 1 to 20 with the app's own creation and Level Up rules, and lists every choice the player still has to make. Levelling an existing character and multiclassing stay in the app.
- **Prepare a new scene in one package.** `prepare-outset-adventures` puts a scene and its GM notes, traps, loot and portals in a single adventure package. Loot can sit in a prop the same package creates.
- **Find a monster by name.** The skills search stat blocks by name instead of paging the whole list.

## Changed for package authors

- Note, trap, loot and portal entries of an adventure package name their `scene` by reference and no longer carry `sceneId`. A loot container names its holder with `entity`. The server refuses the old form.
