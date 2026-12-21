---
name: gram-viral
description: >-
  Finds the reels blowing up in the user's niche right now, works out why
  they went viral, and turns that into brand-new scripts in the user's own
  voice. Reads Instagram through the user's own Chrome (the Claude in Chrome
  connector). Use for "find the reels blowing up in my niche", "what's going
  viral", "give me ideas from what's working".
---

# Find what's blowing up

## Chrome

This needs Claude connected to the user's Chrome: in Claude, **Customize,
then Connectors, then Chrome**, with the user signed in to Instagram there.
If it isn't connected, say how and stop. Never ask for a password.

## Collect

Ask for the niche and a few accounts in it (or find them from a search).
Open each account's reels in Chrome at a person's pace and note, for about
ten reels each: views, link, and the first line said or shown. Only read:
never like, follow, comment or message. Save them as `reels.tsv` (account,
views, url, first_line) and run:

```bash
python3 ~/.claude/skills/gram-viral/outliers.py reels.tsv --md ~/.claude/instagram/viral.md
```

It ranks every reel against its own account's usual views, so a big account
doing its normal numbers doesn't count as viral.

## Explain and write

For the top reels, say in a line each why it went viral: the hook, the
subject, the format. Then write three scripts on the user's own subject in
their voice (`/gram-reel`), borrowing the pattern, never the words.
