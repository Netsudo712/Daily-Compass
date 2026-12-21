---
name: gram-caption
description: >-
  Writes the caption for a reel or post and checks it the way the feed shows
  it: the first line before "... more", plain search words, one ask, five
  hashtags at most. Use for "write the caption", "caption this", "fix my
  caption", or after /gram-reel.
---

# Write the caption

Write it in the user's voice: the news in the first line, then two or three
plain sentences, one ask, at most five hashtags. Then check it:

```bash
python3 ~/.claude/skills/gram-caption/captioncheck.py caption.txt --search "words people would search"
```

It shows what a stranger sees before "... more" and flags anything to fix.
Clean it with `/gram-human`.
