# Skill shelf

A shelf of skills, each merged from the best public ones on its topic. They stay on the shelf until a project needs one.

## Use it

With [Stephen's project template](https://github.com/stephenclau/claude-project-template), there is nothing to install. Its machine install links this repo into `~/.claude/skills` and updates it when a session starts.

For cloud sessions, add this repo once to your Claude account: [Customize > Plugins](https://claude.ai/customize/plugins), **Add**, **Add marketplace**, `stephenclau/skill-shelf`, then turn on **Sync automatically**. Every new project then has it, with no repos to add.

Without the template, install once per machine:

```bash
claude plugin marketplace add stephenclau/skill-shelf
claude plugin install skill-shelf@skill-shelf
```

Then, once a project is planned, in that project:

```
/skill-shelf:pick
```

Or name a file: `/skill-shelf:pick docs/plan.md`. Claude reads the plan, shows a shortlist with your own words as the reason for each, says what it left out and what the shelf is missing, and waits. After your yes, it copies those skills into `.claude/skills/` and writes the reasons into `CLAUDE.md`. Commit them, and cloud sessions get them too.

When the shelf has nothing for a job, it looks in the Claude plugin directory, then in other public skill repos, and only then uses its own judgment. You turn plugins on yourself.

## What every new project gets

A new Claude project starts with no repos. Account plugins still load in its threads, so this one brings the template along:

| Part | How | Where it reaches |
|---|---|---|
| Global rules, fixed skill rule, how to start a repo | `hooks/cloud-start.sh` fetches them from the template on GitHub when a session starts | The project chat, cloud threads and sessions |
| The same, on request | `/skill-shelf:start` | Any session where the hook didn't run |
| The picker | `/skill-shelf:pick` | Everywhere the plugin loads |

The text stays in [claude-project-template](https://github.com/stephenclau/claude-project-template). Change it there and the next session has it. On a machine with the template installed, the hook does nothing.

## On the shelf

| Skill | Covers | Merged from |
|---|---|---|
| `app-security` | Threat modelling, hardening and security review for an app or API | addyosmani/agent-skills, wshobson/agents |
| `github-actions` | GitHub Actions workflows that deploy, promote, release and roll back | addyosmani/agent-skills, wshobson/agents |
| `incident-response` | Runbooks, live incidents, on-call handover and postmortems | wshobson/agents |
| `kubernetes` | Kubernetes manifests, Helm charts, cluster security and GitOps | wshobson/agents |
| `mcp-server` | Designing, building and evaluating an MCP server | anthropics/skills |
| `observability` | Logs, metrics, traces, dashboards, alerts and SLOs | addyosmani/agent-skills, wshobson/agents |
| `python-service` | Structure, settings, errors, async, tests and packaging for Python services and libraries | wshobson/agents |
| `terraform-aws` | Terraform or OpenTofu for AWS: IAM, modules, state, tests, plan and apply | antonbabenko/terraform-skill |
| `web-frontend` | Distinctive, accessible, responsive pages and app interfaces | anthropics/skills, addyosmani/agent-skills |

Each skill carries a `NOTICE.md` with links to the exact versions it came from, and the licences.

## Add to it

```
/skill-shelf:stock docker images
```

Run it in a clone of this repo. It finds sources, checks licences and safety, merges, writes the card and adds sample plans.

## When it picks wrong

1. Add the plan to `evals/` with the answer you wanted. Take out real names first, because this repo is meant to be public.
2. Change that skill's card in `shelf/cards/`, usually a `skip_when` line.
3. Run `skills/pick/shelf.py build`, then `scripts/eval.sh`.

## Limits

- A project gets a copy. When the shelf improves, projects that already have the skill don't change.
- The shelf holds text only, no scripts. The plugin itself runs one script when a cloud session starts, to fetch the template's text.
- `scripts/eval.sh` uses your Claude account. It runs each of the 10 plans once unless you ask for more.
- This repo uses Stephen's project template. How the pipeline works: [docs/pipeline.md](docs/pipeline.md)
