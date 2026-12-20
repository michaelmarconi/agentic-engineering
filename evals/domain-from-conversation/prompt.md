---
tags: [domain, known-flaky]
# Flaky: the inbox's entry sometimes defines it by what happens to a task, such as "waits until
# sorted" or "moved there from the inbox", and the review lets it through; 1 of 3 runs failed
# grader 09 in each of two runs on 2026-12-20, and all 3 passed in another.
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Agent]
---

Here's what we settled this morning about our task app, pasted in:

> **Me:** A task is one physical thing you can do in one go, like "call the dentist". It has a title, notes and maybe a due date.
> **Me:** A project is an outcome that takes more than one task, like "moved into the new flat". A task is part of at most one project, and a project has any number of tasks.
> **Me:** The inbox is the list where everything newly captured waits until it's sorted. Every task sits on exactly one list.
> **Me:** People keep calling tasks "todos". I don't want that word anywhere.
> **Me:** When you capture a task it goes straight into the inbox.
> **Me:** We'll store task IDs as UUIDs, by the way.

Please write our domain model now. I'm away today, so leave whatever you can't decide as questions.
