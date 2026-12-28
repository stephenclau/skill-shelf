---
expected_outcome: "kubernetes, observability, python-service"
max_turns: 25
allowed_tools: [Read, Glob, Grep, Skill]
---

Here is the planning conversation for a new project, transcribed from a call. Which skills from my shelf should this project get?

<plan>
We're building the inventory API. FastAPI, talks to Postgres, runs forever, three teams will call it from inside the network. It goes on our Cooper Netties cluster, so I need a Helm chart for it, and Argo picks up the chart from Git, so no deploy from the pipeline. Only our own services can reach it, the mesh handles who can call what, and there's no personal data. The big thing for me: last time nobody could tell if it was slow or down, so I want proper metrics, traces and a couple of alerts from day one. The ops team writes the runbooks and takes the pages.
</plan>
