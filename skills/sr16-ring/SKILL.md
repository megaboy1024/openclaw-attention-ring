---
name: sr16-ring
description: Nudge the SR16 ring with FOCUS when attention is needed and DONE when a task is finished. Use for a refocus reminder or a completed task.
---

# SR16 ring nudges

This ring firmware cannot show arbitrary custom text. It can show an official incoming-call alert. Send that notification with a short word in the caller-name field, and say in chat what it means.

## When to fire

- Attention, refocus, or a gentle "come back to this" reminder: one **FOCUS** pulse (`attention`).
- Task finished, checked off, or a done milestone: two **DONE** pulses (`done`).

Do not spam. Send at most one nudge sequence per request unless asked for a repeat. Never unbind the ring. Do not use the custom-text or generic message commands; they do not show on this firmware.

## How to send

From the repository root, using the project virtualenv if needed:

```bash
python nudge.py attention
```

For a finished task:

```bash
python nudge.py done
```

The script talks to the ring over Bluetooth, including when macOS has already connected it as a mouse. If the command exits with a non-zero status, say the ring was not found or the write failed.

## After sending

In chat, say clearly whether this was an attention reminder (**FOCUS**) or a task-finished signal (**DONE**). The ring shows that word.
