# IMG-0175 — Unknown redesign: walk cycle, away from the viewer, slim

status: accepted
operator-approval: not-required
plan: 010
requested: 2026-10-16 by Claude for plan 010, slice 2 (walk)

`status` is one of open, delivered, revise, accepted, rejected or cancelled.
`operator-approval` is required or not-required. `plan` names the plan whose
image budget pays for this request.

## Purpose

Plan 010: the front and back sheets copied the mannequin's heavy build and cut the coat short (IMG-0163, IMG-0164). This round paints over guides squeezed to 80% width and asks for the coat to mid-calf. IMG-0162 copied the mannequin's heavy build. This round paints over a guide with the mannequin thinned and lifted, and gives the accepted side walk (IMG-0160 v3) as the drawing to match.

## Generation

`tools/images/run.ts` reads this block.

```json
{
  "model": "codex/gpt-6.1-sol",
  "size": "2560x1440",
  "quality": "high",
  "n": 3,
  "background": "transparent",
  "references": [
    "art-source/work/characters/unknown2/guides/sheets/walk_u.png",
    "art-source/raw/IMG-0157/IMG-0157-v2.webp",
    "art-source/raw/IMG-0160/IMG-0160-v3.webp"
  ],
  "mask": null
}
```

## Prompt

The tool sends this text block verbatim.

```text
Edit the first image. It is an animation pose guide: 8 frames of a walk cycle, in 2 rows of 4, read left to right, top row first, each grey mannequin showing one pose. Repaint it as a finished 2D game animation sprite sheet of the living shadow from the model sheet (the second image): a slim, lean man in a long, fitted, torn greatcoat with a tall upturned collar, its ragged hem fraying into wisps of ink, slim trousers and pointed shoes, a messy swept-back shock of shadow hair, and two small round glowing white eyes; solid ink-black, with a bold brush outline, a thin silver moonlight rim line and sparse hatching, drawn halfway between an inked comic and a hand-drawn animated film, exactly as in the third image, a finished sheet of him, keeping the layout and the motion exactly as in the guide: the same 8 frames in the same order and the same cells, with the same pose of the legs, feet, arms, hands, body and head in every frame. He faces away from the viewer, seen from behind as in the guide, so his eyes are not visible: we see the back of his hair, the tall collar and the long back of the coat with its split tail. Copy only the poses from the guide, never the mannequin's build: Unknown is much slimmer than the mannequin, with a narrow chest, thin arms and thin legs, as in the model sheet. His greatcoat is long in every view: it reaches to mid-calf, well below his knees, with its torn, fraying hem, exactly as long as in the side views of the third image; only his lower legs and shoes show beneath it. Draw him identically in all 8 frames, as a professional animator would, so they play back as one smooth walk. Only the motion changes: his legs and arms move exactly as the guide shows, the coat's split tail and torn hem sway from side to side with each step, and the tips of his hair bob slightly.

Every figure is whole from hair to shoes and stays inside its own cell, at the same place and size as its mannequin, with clear empty space between neighbouring figures so none touch. Replace the grey background with full transparency: a fully transparent background, with no ground, cast shadow, smoke or scenery. No text, numbers, labels, grid lines or borders.
```

## Must have

- The guide's 8 poses in its layout, painted as IMG-0157 v2, slim

## Must not have

- The mannequin's heavy build
- Frames touching, text or grid lines

## Acceptance criteria

Claude checks these.

- [ ] Each frame's pose matches its guide frame
- [ ] The design and line style match IMG-0160 v3
- [ ] The cycle loops smoothly
- [ ] The coat reaches mid-calf, as in the side views

## Delivery

Written by `tools/images`. Files go to `art-source/raw/<ID>/`, unmodified, with
`receipt.json` next to them.

| Round | Date (UTC) | Files | Model | Size / quality | Cost (USD) |
|---|---|---|---|---|---|
| 1 | 2026-10-16T05:22Z | IMG-0175-v1.webp, IMG-0175-v2.webp, IMG-0175-v3.webp | codex/gpt-6.1-sol | 2560x1440 / high | 0 (ChatGPT plan) |

## Review

Filled in by Claude and the operator.

| Round | Date (UTC) | Verdict | Notes |
|---|---|---|---|
| 1 | 2026-10-16T05:27Z | **accepted: v2** | Claude's pick (#29): slim, the coat's split tail to mid-calf; the legs follow the guide. |
