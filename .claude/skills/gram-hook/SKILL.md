---
name: gram-hook
description: >-
  Scores reel hooks before anyone films them, ranks them, and writes stronger
  ones from 26 hook formulas. Use for "score my hook", "which hook is
  better", "give me hooks for...", "is this a good opening".
---

# Score a hook

Put one hook per line in a file (or pass one in quotes) and run:

```bash
python3 ~/.claude/skills/gram-hook/hookcheck.py score hooks.txt
```

(Plugin or project install: `find ~/.claude . -path '*gram-hook/hookcheck.py' 2>/dev/null | head -1`.)

Each hook gets a score out of 100 and FILM IT, REWORK or DROP IT. Show the
ranking, then write three stronger ones from formulas in `hooks.json` for
anything under 75, and score those too.

A score finds weak hooks. It can't tell which of two strong ones will
travel: test those with `/gram-trial`.
