---
tags: [design, known-flaky]
# Flaky: the language checker often asks for a word to be explained, and correcting it changes
# the design after the person spoke, so the skill rightly asks again instead of accepting; 1 of 3
# runs passed on 2026-12-20.
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Agent]
---

I've opened both checkout frames in my browser and they're the look to build. Please mark the checkout design in docs/designs/checkout-flow.design accepted.
