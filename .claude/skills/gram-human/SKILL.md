---
name: gram-human
description: >-
  The humanizer. Takes the AI tells out of a script, caption, reply or DM: em
  dashes, stock AI words, filler and the hidden characters AI text carries,
  then scores it. Use for "humanize this", "this sounds like AI", "make it
  sound like me", and before any draft from another gram- skill goes out.
---

# Humanize

```bash
python3 ~/.claude/skills/gram-human/humanizer.py clean draft.txt -o clean.txt
python3 ~/.claude/skills/gram-human/humanizer.py score draft.txt clean.txt
```

(Plugin or project install: `find ~/.claude . -path '*gram-human/humanizer.py' 2>/dev/null | head -1`.)

Then read it once more as the user would say it out loud and fix what still
sounds written. The word lists are in `words.json`: edit them.
