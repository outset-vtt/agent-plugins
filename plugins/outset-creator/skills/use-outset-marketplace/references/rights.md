# Rights declarations

Read this when `get_marketplace_rights_policy` returns `reviewRequired: true`, or when a publish or relist fails asking for a rights declaration.

`get_marketplace_rights_policy` returns `reviewRequired` and `policy` (`policyHash`, `policyVersion`, `policyText`, or null).

The one rule that matters most: every statement about ownership, permission or licensing comes from the seller. Never infer it from the content, never fill it in to unblock a publish, and never set an attestation the seller has not made.

## When review is not required

When `reviewRequired` is false, new content needs no declaration. Ask the seller to confirm they hold distribution rights to everything in the preview, then publish with `rightsConfirmed: true`. A source that already has a declaration on record, or a copyright hold, is still checked.

## When review is required

1. `policy` must not be null. A null policy means Outset has no approved policy yet, and nothing can be published until it does. Tell the seller and stop.
2. Show the seller `policy.policyText` in full.
3. The seller must accept the publisher agreement in the Outset app for this exact preview. No tool does this. If a call fails asking to accept the current publisher agreement, this step is missing.
4. Collect the declaration and the evidence from the seller. Every value is a statement the seller makes about their own rights. Use only what they tell you.
5. Call `submit_marketplace_rights`.
6. Outset staff review the declaration. Publishing fails with a message that the release needs an approved rights declaration until the review is approved. Tell the seller it is pending; do not poll in a loop.

## Worked submission

```json
{
  "previewId": "<id from the publication preview>",
  "previewHash": "9f2c4e6a8b0d1f3a5c7e9b1d3f5a7c9e0b2d4f6a8c0e1a3b5d7f9c1e3a5b7d9f",
  "policyHash": "c1e3a5b7d9f9f2c4e6a8b0d1f3a5c7e9b1d3f5a7c9e0b2d4f6a8c0e1a3b5d7f9",
  "declaration": {
    "schemaVersion": 1,
    "policyVersion": "<policy.policyVersion>",
    "creator": "Rowan Vale",
    "rightsHolder": "Rowan Vale",
    "authority": "original-rights-holder",
    "licenseText": "I created every map, token and sound in this product and own all rights to them.",
    "permissions": ["platform-gameplay", "public-display", "recorded-video", "livestream", "vod", "clips", "screenshots", "gameplay-promotional-captures", "monetized-gameplay-captures", "campaign-participant-captures", "platform-hosting-and-delivery", "platform-technical-processing"],
    "restrictions": ["standalone-extraction", "standalone-distribution", "resale", "buyer-sublicensing", "model-training", "standalone-remixing", "unrelated-products", "unrelated-advertising", "endorsements", "political-campaign-material", "unrelated-off-platform-media"],
    "attribution": { "required": false },
    "attestation": {
      "authorizedForAllComponents": true,
      "grantsPlatformDelivery": true,
      "grantsGameplayCapture": true,
      "acceptsExternalUseRestrictions": true,
      "noConflictingTerms": true,
      "audioRightsCleared": true
    }
  },
  "privateEvidence": "Source files and dated work-in-progress exports are available on request. Audio recorded by me on 2 March."
}
```

## Declaration rules

- `policyHash` is `policy.policyHash` from the policy the seller read. `policyVersion` inside the declaration is `policy.policyVersion`.

- `authority` is `original-rights-holder` or `express-platform-license`. For a license, `licenseText` holds the license text the seller supplies, and `licenseUrl` (HTTPS) is optional.
- `permissions` and `restrictions` must list every value shown above, with nothing added or removed. They are the terms of the policy, so the seller must have read it.
- `attribution` is `{ "required": false }`, or `{ "required": true, "text": "...", "placement": "description-or-credits" }`.
- Every `attestation` value must be `true`, and each is the seller's own statement. If the seller cannot truthfully make one (for example, audio rights are not cleared), do not submit.
- `privateEvidence` is seen only by reviewers. It is never shown to buyers.
