---
tags: [domain]
max_turns: 60
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Agent]
---

/agentic:domain Write the domain model for our kitchen app. It works with: a recipe, an ingredient, a step of a recipe, a serving, a cuisine, a meal, a meal plan, a week of the plan, a shopping list, an item on the list, a shop, and a pantry of what's at home. A recipe has ingredients and steps; a meal plan has weeks, each week has meals, each meal uses one recipe; a shopping list has items, each item is one ingredient and is bought at one shop; the pantry holds ingredients. I'm away today, so leave whatever you can't decide as questions.
