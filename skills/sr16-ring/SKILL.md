---
name: sr16-ring
description: Nudge Loay on the SR16 ring with a CALLING display for attention reminders or a finished task. Use when he should refocus or a task is done.
---

# SR16 ring nudges

This ring firmware cannot show custom text. The official call command always displays **CALLING**. Use that as a physical nudge, and always say in chat what it means.

## When to fire

- Attention, refocus, or a gentle "come back to this" reminder: one CALLING pulse.
- Task finished, checked off, or a done milestone: two CALLING pulses a couple of seconds apart.

Do not spam. Send at most one nudge sequence per request unless he asks for a repeat. Never unbind the ring. Do not use the custom-text or generic message commands; they do not show on this firmware.

## How to send

On this Mac, run with the existing virtualenv:

```bash
/Users/loayyari/Documents/rwfit-ble/.venv/bin/python /Users/loayyari/Documents/rwfit-ble/nudge.py attention
```

For a finished task, use `done` instead of `attention`.

The script talks to the ring over Bluetooth, including when macOS has already connected it as a mouse. If the command exits with a non-zero status, tell him the ring was not found or the write failed.

## After sending

In chat, say clearly whether this was an attention reminder or a task-finished signal, because the ring itself will only show CALLING.
