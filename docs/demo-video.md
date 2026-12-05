# Demo

Live demo is on-site at Claw Hack Shenzhen. This page is the stable demo link from the submission form and will stay at this URL if a recording is added later.

## What to show

Keep the official RWFit app closed on the phone. Put the SR16 ring on your finger. On the Mac that holds the Bluetooth link, from the repository root (use the project virtualenv if needed):

```bash
python nudge.py attention
```

The ring should scroll **FOCUS** — “look up, the agent needs you.”

Then:

```bash
python nudge.py done
```

The ring should scroll **DONE** twice — “the task is finished, you can put the phone down.”

If the LED stays dark, set the ring on its charger for a few seconds and run the command again. The ring may appear as a Bluetooth mouse on macOS; that is okay. Do not Unbind.

## What to say

You should not have to hold the phone and wait for a task to finish. OpenClaw can keep working in the background and nudge the ring instead of the screen. This firmware cannot show arbitrary custom text, so we use the official incoming-call notification and put FOCUS or DONE in the caller-name field.

The OpenClaw skill is ready in `skills/sr16-ring/SKILL.md`. It will call these same two commands. First-run on this Mac is the remaining setup.
