---
name: gram-reel
description: >-
  Turns one idea into an Instagram Reel script in the user's own voice, with
  hooks from 26 formulas scored before filming. Use for "write me a reel",
  "reel script about...", "turn this into a reel". It never posts anything.
---

# Write a reel

1. **Voice.** Read `~/.claude/instagram/voice.md`. If it's missing, ask for
   three reel scripts or transcripts the user wrote, fill in
   `voice-template.md` (in this folder) from them, show it, and save it there.
2. **Hooks.** Write five hooks from different formulas in
   `../gram-hook/hooks.json` and score them:

   ```bash
   python3 ~/.claude/skills/gram-hook/hookcheck.py score hooks.txt
   ```

   Show the ranking. The user picks one.
3. **Script.** Hook, what it is, how to do it, the payoff, the ask. One idea,
   plain words, in the user's voice. Short beats more often than long.
4. **Clean it** with `/gram-human` and hand it over: the spoken lines and
   the text on screen. The user films and posts.

Never make up numbers, clients or results. Leave `[your number]` where the
user has to fill something in.
