---
expected_outcome: "incident-response"
max_turns: 25
allowed_tools: [Read, Glob, Grep, Skill]
---

Here is the planning conversation for a new project, transcribed from a call. Which skills from my shelf should this project get?

<plan>
We're going on call for the billing service in January and there's nothing written down. The dashboards and alerts are already there in Grafana, they're fine, don't touch them. What I need is a page for each alert that tells whoever's awake what to do, who to call after how long, how we hand over on Mondays, and a template for writing it up afterwards. It's all documents. The service itself isn't changing.
</plan>
