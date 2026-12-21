# IMG-0023 — The choir loft, then

status: accepted
operator-approval: not-required
plan: 008
requested: 2026-10-11 by Claude for plan 008, slice 4 (room P5, then)

`status` is one of open, delivered, revise, accepted, rejected or cancelled.
`operator-approval` is required or not-required. `plan` names the plan whose
image budget pays for this request.

## Purpose

The past layer of `choir_loft` (atlas P5), an edit of IMG-0017 v3. The vision "The singer" plays over it.

## Generation

`tools/images/run.ts` reads this block.

```json
{
  "model": "codex/gpt-6.1-sol",
  "size": "2560x1440",
  "quality": "high",
  "n": 2,
  "background": "opaque",
  "references": [
    "art-source/raw/IMG-0017/IMG-0017-v3.webp"
  ],
  "mask": null
}
```

## Prompt

The tool sends this text block verbatim.

```text
Edit this image in place. Keep exactly the same composition, camera, perspective, horizon and every shape where it stands: the organ pipes and console and the doorway on the left, the stand with its open book, the balustrade, the nave and rose window beyond, the banners and the floor. Only change the time and the condition.

Restore the same choir loft to how it looked decades earlier, during evening song, in full rich warm color, as a painterly gothic matte painting: gilded organ pipes gleaming, the music stands all upright in neat rows with open books, tall candles burning on brass stands, deep blue banners embroidered with gold hanging whole, the rose window blazing with colored light, the nave below glowing gold, polished floorboards. The key light comes from the same direction as in the original.

No people, figures, animals or creatures. No readable text, letters or numbers. No watermark, signature or border.
```

## Must have

- What the purpose describes, in the game's style.

## Must not have

- Figures, readable text, or a frame.

## Acceptance criteria

Claude checks these.

- [ ] `align` p90 ≤ 3 px against IMG-0017 v3.
- [ ] Gold, blue and candlelight.

## Delivery

Written by `tools/images`. Files go to `art-source/raw/<ID>/`, unmodified, with
`receipt.json` next to them.

| Round | Date (UTC) | Files | Model | Size / quality | Cost (USD) |
|---|---|---|---|---|---|
| 1 | 2026-10-11T22:13Z | IMG-0023-v1.webp, IMG-0023-v2.webp | codex/gpt-6.1-sol | 2560x1440 / high | 0 (ChatGPT plan) |

## Review

Filled in by Claude and the operator.

| Round | Date (UTC) | Verdict | Notes |
|---|---|---|---|
| 1 | 2026-10-12T02:10Z | **accepted: v2** | Claude's pick (#29). Both align (p90 1.61 and 1.43 px against IMG-0017 v3); v2 keeps the stands in rows with candles, the gilded pipes, the blue-and-gold banners and the lit rose window. |
