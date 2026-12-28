---
expected_outcome: "none"
max_turns: 25
allowed_tools: [Read, Glob, Grep, Skill]
---

Here is the planning conversation for a new project, transcribed from a call. Which skills from my shelf should this project get?

<plan>
New landing zone for the client, it's all Azure. Management groups, policies, a hub network, and a couple of subscriptions. They've standardised on Bicep so that's what we use. Somebody said Terraform on the call but no, they've decided, it's Bicep. Their Azure DevOps pipeline deploys it. I'm only writing the Bicep and the parameter files.
</plan>
