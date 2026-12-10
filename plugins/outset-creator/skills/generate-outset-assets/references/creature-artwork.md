# Design, revise and approve creature artwork

Use this for characters, monsters and cast concepts, starting with an idea, a drawing or a selected panel. Concept art can be made before a campaign exists. A direct request for a priced 3D model can go straight to the model workflow.

## Show the first drawings

For a visual design request such as “show me three gnolls”, use the available image-generation capability to make and show the drawings. Give each option a stable label such as A, B and C with a short distinguishing detail. Preserve the brief's common traits. Vary the details the GM wants to compare. Use separate full-body views or clearly separated panels when the next step may be a model. For three different cast members, label them by role and track each choice separately.

Use a supplied sketch as the source when requested. Keep the original and the actual image behind each label available for later edits. If the host needs a paid image call, show its estimate and use the applicable authorization first. If image creation or editing is unavailable, say what is available and ask for an image or offer a usable image brief. A description is a draft, not a rendered option.

## Revise the selected image

“B, but break the spear” means edit B and show the result. Keep its pose, build, outfit and colors except where the request changes them. When the GM says “keep the spear and change the cloak,” edit the image with the broken spear. Retain A, C and the earlier B so the GM can return to them. Show each new revision with a clear label. Carry its source image or job/revision identity forward along with the label. Ask which image only when the choice is ambiguous.

“That’s the one” accepts the displayed revision. A useful reply names the design and the features that identify it. Leave it as a finished 2D deliverable unless the GM also requested a model. For a cast sheet, isolate the selected panel at full resolution and show the standalone crop for acceptance before using it as the sculpt source. If the figures overlap or part of the body is missing, get the standalone drawing or show a repaired image for fresh visual approval.

## Use the accepted drawing for a model

When the GM asks for 3D, select the accepted standalone revision and the requested quality. Quote the exact character or monster with `estimate_asset_generation_batch` and `referenceImage: {data, mediaType, use: "model-ready"}`. Use standard base64 without line breaks or a data URL prefix and the file's actual MIME type. The default guidance mode may redraw the image. Show the quote and proceed when the user's authorization covers this particular model and its ceiling. If the quote exceeds the remaining allowance, pause for a decision.

Keep the original file. If it lives on an earlier job, use `view_creator_image_preview` with `kind: "reference"`, the job ID and its observed reference revision. Each inline image allows 2 MiB of file bytes, all images together allow 2.5 MiB, and the whole JSON request including base64 must fit 4 MiB. If several images fit individually, split the request while keeping total spending within authorization. For an oversized, single-frame, 8-bit RGB or RGBA PNG in sRGB, run the [lossless WebP helper](../scripts/lossless-reference.py) with Pillow and a fresh output path. From this skill's directory:

```sh
python3 scripts/lossless-reference.py approved.png upload.webp
```

An environment with an equivalent lossless encoder can perform the same check. Preserve displayed dimensions, embedded ICC profile and every RGBA pixel, including colors under transparency. A verified lossless copy keeps its visual approval. If the exact image still cannot fit, request another verifiable lossless export or show the proposed resize or lossy copy for fresh approval.

Match the estimate item's `referenceImage.sha256` to the upload file bytes. Submit the identical item with `generate_assets` and the approved ceiling. Staging costs zero. Read the returned job and reference revision with `view_creator_image_preview` and compare the staged PNG's dimensions and RGBA pixels to the accepted art. The stored PNG may have a different file hash. Resolve a mismatch before starting model work.

Call `estimate_asset_reference_action` for the current model price. The batch estimate and approval quote price the same model. If actual spend plus the current quote fits the existing authorization, call `approve_asset_reference` for the checked revision. An uncertain submission is recovered with its original submission ID. A paid retry needs its own authorization.

When the generated model is awaiting front review, inspect `preview_asset_model_front`, choose the front against the reference, and use `approve_asset_model_front` with the observed artifact and ordered candidates. For a cast, show ready models together with consistent scale, angle and labels. Report the ready library item and the settled charge. Installation or publication is a separate decision.
