# OpenClaw Attention Ring

Claw Hack Shenzhen (5 Dec 2026) — solo project by Loay Yari.

OpenClaw buzzes a Huaqiangbei SR16 smart ring so you can put the phone down: the LED shows **FOCUS** when the agent needs you, and **DONE** when a task is finished.

## The problem

To know when a long task finishes, or when you should refocus, you usually have to hold the phone and watch the screen. That keeps you waiting and breaks attention.

## The idea

OpenClaw is a self-hosted agent that can keep working in the background. Its signal should not live only on the phone. A ring on your finger can nudge you, so you can put the phone down until you are actually needed.

## How the nudge works

This SR16 firmware (V2.3.1) cannot show arbitrary custom text, but it can show an official incoming-call alert. We send that official call notification with a fake caller name:

- **FOCUS** — one pulse: look up, the agent needs your attention
- **DONE** — two pulses: the task is finished, you can put the phone away

Live tests on this ring showed those words on the LED matrix.

## Live demo (Mac, ring nearby)

Keep the official RWFit app closed on the phone. The ring may appear as a Bluetooth mouse on macOS; that is okay. Do not Unbind.

From the repository root, using the project virtualenv if needed:

```bash
python nudge.py attention
python nudge.py done
```

If the LED stays dark, put the ring on its charger for a few seconds and run the command again.

## OpenClaw hook

The skill is in [`skills/sr16-ring/SKILL.md`](skills/sr16-ring/SKILL.md). After OpenClaw first-run on this Mac (the machine that talks to the ring), copy it to `~/.openclaw/workspace/skills/sr16-ring/`. The agent then runs `nudge.py attention` or `nudge.py done`.

Use official ChatGPT sign-in or a local model with OpenClaw. Do not attach Cursor, Claude, or Google subscription accounts.

## Links

- Pitch: [docs/deck.md](docs/deck.md)
- Demo: [docs/demo-video.md](docs/demo-video.md)
