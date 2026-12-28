---
expected_outcome: "github-actions, terraform-aws"
max_turns: 25
allowed_tools: [Read, Glob, Grep, Skill]
---

Here is the planning conversation for a new project, transcribed from a call. Which skills from my shelf should this project get?

<plan>
Okay so here's the plan. The app already exists, it's a container image another team hands me. What I need is the whole AWS side as code. VPC, ECS Fargate, an RDS Postgres, the IAM roles, all in Terraform, and I don't want to click anything in the console. When I merge, GitHub should push it to staging, and then I approve production. No access keys sitting in the repo, it should use that OIDC thing. I'm not touching the app code at all and monitoring is handled by the other team.
</plan>
