# OpenClaw Attention Ring

Claw Hack Shenzhen (5 Dec 2026) — solo project by Loay Yari.

OpenClaw buzzes a Huaqiangbei SR16 smart ring with a CALLING pulse to pull you back to work, and a double pulse when a task is done. You can put the phone down and stay in flow until the ring calls.

## Why CALLING?

This SR16 firmware (V2.3.1) does not support custom LED text. The official incoming-call notification does work and scrolls **CALLING**. We use that on purpose as a physical nudge:

- **1 pulse** — attention / refocus / the agent needs you
- **2 pulses** — the background task is finished

OpenClaw says in chat which one it was. The ring itself always shows CALLING.

## Live demo (Mac, ring nearby)

Keep the official RWFit app closed on the phone. The ring may appear as a Bluetooth mouse on macOS; that is okay. Do not Unbind.

```bash
cd /Users/loayyari/Documents/rwfit-ble
.venv/bin/python nudge.py attention
.venv/bin/python nudge.py done
```

If the LED stays dark, put the ring on its charger for a few seconds and run the command again.

## OpenClaw hook

The skill is in `skills/sr16-ring/SKILL.md`. After OpenClaw first-run on this Mac (the machine that talks to the ring), copy it to `~/.openclaw/workspace/skills/sr16-ring/`. The agent then runs `nudge.py attention` or `nudge.py done`.

Use official ChatGPT sign-in or a local model with OpenClaw. Do not attach Cursor, Claude, or Google subscription accounts.

## Links

- Pitch: [docs/deck.md](docs/deck.md)
- Demo video (same URL, updated when the recording is ready): [docs/demo-video.md](docs/demo-video.md)
