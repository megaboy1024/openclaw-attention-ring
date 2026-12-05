# OpenClaw Attention Ring

**One sentence:** OpenClaw buzzes a Huaqiangbei SR16 smart ring with a CALLING pulse to pull you back to work, and a double pulse when a task is done.

## Problem

To know when a long task finishes, or when you should refocus, you usually have to hold the phone and watch the screen. That breaks attention and keeps you waiting.

## Idea

OpenClaw is a self-hosted agent that can keep working in the background. Its output should not only be a phone notification. A ring on your finger can nudge you, so you can put the phone down until you are actually needed.

## What we learned on this hardware

The SR16 LED matrix cannot show custom text on current firmware. The official call reminder can, and it scrolls CALLING. We mapped that into two signals:

1. One CALLING pulse — “look up, I need your attention.”
2. Two CALLING pulses — “the task is done.”

## Demo

On the Mac that holds the Bluetooth link, run `nudge.py attention` and `nudge.py done`. The same commands are what the OpenClaw skill will call.

## What’s next

Finish OpenClaw first-run on this Mac, drop in the `sr16-ring` skill, and let the agent fire these nudges when a task needs you or when it finishes.
