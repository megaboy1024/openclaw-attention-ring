# OpenClaw Attention Ring

**Claw Hack Shenzhen · 5 December 2026 · Loay Yari**

**Slides:** [PDF](./openclaw-attention-ring.pdf) · [PowerPoint](./openclaw-attention-ring.pptx)

**One sentence:** OpenClaw buzzes a Huaqiangbei SR16 smart ring so you can put the phone down: FOCUS when it needs you, DONE when a task is finished.

## Problem

Long tasks and focus reminders usually live on the phone. You end up holding the screen and waiting, which breaks attention.

## Idea

OpenClaw is a self-hosted agent that can keep working in the background. When it needs you, or when a task finishes, the signal should be on your body — not only on a phone you have to watch. A cheap SR16 smart ring is that output.

## How it works

This ring’s firmware cannot show arbitrary custom text. It can show an official incoming-call alert. We send that official call notification and put a short word in the caller-name field:

1. **FOCUS** (one pulse) — “Look up, I need your attention.”
2. **DONE** (two pulses) — “The task is finished. You can put the phone away.”

Live tests on this SR16 (firmware V2.3.1) showed those words on the LED matrix.

## Demo

On the Mac that holds the Bluetooth link, keep the official RWFit app closed on the phone, then run:

- `nudge.py attention` — the ring shows **FOCUS**
- `nudge.py done` — the ring shows **DONE**, twice

The OpenClaw skill calls these same commands. The app is installed on this Mac; first-run is the remaining setup. Today’s live proof is the ring path the skill will use.

## Why it matters

You can walk away from the phone, stay in flow, and still know when to come back.
