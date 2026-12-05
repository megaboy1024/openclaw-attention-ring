# 2-minute judge demo

1. Put the ring on your finger. Leave RWFit closed on the phone.
2. Say the story: you should not have to hold the phone and wait for a task to finish. OpenClaw works in the background and nudges the ring instead.
3. From the repository root, run `python nudge.py attention` — the ring shows **FOCUS**: “I need your attention.” Use the project virtualenv if needed.
4. Run `python nudge.py done` — the ring shows **DONE** twice: “the task is finished.”
5. If asked about custom text: this firmware cannot do arbitrary words, so we use the official call notification and put FOCUS or DONE in the caller-name field.
6. If asked about OpenClaw: the app is on this Mac; the skill is ready; first-run is the remaining setup. Today’s live proof is the ring path the skill will call.
