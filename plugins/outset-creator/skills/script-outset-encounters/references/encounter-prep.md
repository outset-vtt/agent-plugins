# Leave initiative to the table

“Set up an ambush” asks for a reusable encounter. Give the DM the trigger,
roster, intended positions, who can see each creature, and what ends the fight.
Keep fixed turns and special initiative rules in the GM notes for use at the
trigger. Leave scores blank unless the DM asks you to enter or roll them.

For a saved setup, check the preset and any scene drafts with
`list_encounter_presets` and `list_scene_encounter_drafts`. A preset describes
how to get scores. Changing it to `manual` won't clear a saved roll.

- On a new draft, expect unresolved rows with no scores or player requests.
  Check the actual participants, positions and audiences. Fix or report
  missing creatures, invalid placements and visibility mistakes.
- A draft's `ready` answers “Can combat begin now?” Missing scores or a draft
  waiting for placement activation can be normal at handoff. Leave the DM
  clear instructions for the remaining steps. Resolve package validation
  errors before applying a build.
- Preserve existing rolls and pending requests. Preparing placement for a
  different draft in the scene can cancel those requests. Check before
  switching and leave an occupied setup alone during unrelated edits.

For “roll for the guards,” pass only the guards' unresolved row IDs in
`rollInitiativeIds`. A blanket `rollUnresolvedInitiative` on a token draft can
roll for the heroes too. Asking players to roll sends a visible prompt.
Requesting rolls, accepting results and starting combat each need direction
from the DM. Never start a fight to verify setup.
