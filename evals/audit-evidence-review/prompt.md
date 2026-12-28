---
expected_outcome: "none"
max_turns: 25
allowed_tools: [Read, Glob, Grep, Skill]
---

Here is the planning conversation for a new project, transcribed from a call. Which skills from my shelf should this project get?

<plan>
This one is for the audit work. They send me a pile of exports, Terraform files, GitHub workflow files, branch policies, some Kubernetes RBAC dumps, and I need to figure out whether someone could push to production without a second person approving. The output is a workpaper that says what I looked at, what I found and what's missing. I'm not building or changing any of their stuff. Read only. The skill is really about how I trace an override from one level to the next.
</plan>
