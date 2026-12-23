# Outset Creator 0.7.2

Ask your assistant to prepare map notes for a first-time GM. It checks which pin to open from each entrance, keeps conditions out of player text and follows the return trip with the adventure book closed.

# Outset Creator 0.7.1

Ask your assistant to set up an ambush for next week. It leaves initiative to the table. When you want rolls for the guards alone, it targets their rows and leaves the heroes to you.

Adventure reviews now follow the routes a party might take to see when fights can break out. They also flag stale directions and unreadable maps in supplied DM briefings. For a group of 3D models, the asset skill checks one finished model against the artwork before making the rest.

# Outset Creator 0.7.0

Your assistant can now play at a live table for you, as a player or the DM. Ask it to take your turn, roll what the DM asked for, sort out your character's gear, or start a fight and run the monsters. Keep Outset open in a browser tab: the assistant acts through it, and everyone at the table sees the result.

The new `play-outset` skill finds your open table and reads Outset's own short guide for the job before acting. The guides come from the Outset server, so they stay current without a plugin update.

This release needs the matching Outset server release.

# Outset Creator 0.6.5

Adventure drafts now introduce people, explain unfamiliar objects and show why a choice matters before using short reminders for play. The adventure skill checks what a GM can understand on a first read separately from what players can discover.

Try asking, “Rewrite this room so I can run it without reading the cast list. Keep the secret out of the read-aloud text and give me a short reminder for the table.”

# Outset Creator 0.6.4

Ask your assistant to build a scene from an installed terrain kit. It checks the preview and can save the requested free, non-destructive changes without a second chat confirmation. For a live walkthrough, ask it to start with the entrance and add rooms as you watch.

A request for a sketch or preview leaves the table unchanged. Paid generation and destructive changes still require approval. Your client or Outset server may also request confirmation.

# Outset Creator 0.6.3

Start from a blank page, an idea, or a drawing. The assistant can develop it with you before you choose a campaign. You can still give it a module and a campaign and go straight to preparation.

Show labeled creature or map options, revise the selected image across several turns, and keep the accepted artwork. Creature models use the approved full-body drawing. Maps can remain flat artwork or guide a 3D reconstruction. A lossless reference helper is included with the asset skill.

Creature artwork review, paid retry estimates and final charges now have separate instructions. The assistant can add a private Handout and set fixed or movable scenery through your Outset connection.

# Outset Creator 0.6.2

The compendium skill links to authoring guide 0.4.2, whose reading-edition examples use the format names Outset now writes (`outset-publication`, `outset-publication-book`). No server change is needed.

# Outset Creator 0.6.1

Corrections to three 0.6.0 skills. No server change is needed.

- **Encounters.** "Roll for the goblins" now rolls only the monsters: rolling every unresolved row of a draft made from tokens also rolls the player characters. The skill explains how players roll their own initiative (the DM requests it in the app, you accept each result), that a preset adds only its own lines, that every character line needs a placement, and what to do when another draft was prepared since.
- **Characters.** The skill says where the player's member id comes from, how to pick a named variant such as Wood Elf, how to choose starting equipment by its contents, and why a level-up must not be faked by rebuilding a character.
- **Adventures.** A `pending` apply now names what to poll for each kind of item. The package reference covers locked chests (the lock is added after apply) and portals back to an existing scene.

# Outset Creator 0.6.0

This release needs the matching Outset server release. The skills describe tools and package fields that older servers do not have.

## What your agent can now do

- **Start an encounter.** `script-outset-encounters` takes an encounter from tokens on the map, or from a preset, to ready: it places participants, enters or rolls initiative and reports what still blocks the start. It starts the encounter, which every player sees at once, only on your go-ahead.
- **Build a levelled character.** `manage-outset-characters` builds a new player character of one class at level 1 to 20 with the app's own creation and Level Up rules, and lists every choice the player still has to make. Levelling an existing character and multiclassing stay in the app.
- **Prepare a new scene in one package.** `prepare-outset-adventures` puts a scene and its GM notes, traps, loot and portals in a single adventure package. Loot can sit in a prop the same package creates.
- **Find a monster by name.** The skills search stat blocks by name instead of paging the whole list.

## Changed for package authors

- Note, trap, loot and portal entries of an adventure package name their `scene` by reference and no longer carry `sceneId`. A loot container names its holder with `entity`. The server refuses the old form.
