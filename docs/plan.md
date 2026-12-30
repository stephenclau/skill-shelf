# Plan

## End result

A new project gets the two or three skills it needs, chosen from its planning conversation and approved by Stephen, and nothing else.

## Problem

There are thousands of public skills and most repeat each other. Installing them all fills every session with descriptions of skills the project will never use, and makes Claude more likely to load the wrong one.

## Solution, and why it fits best

One repo that is also a Claude Code plugin. The plugin loads two small tools, `pick` and `stock`. The merged skills sit in `shelf/`, where Claude Code doesn't look, until `pick` copies the approved ones into a project.

| Rejected | Why |
|---|---|
| Install every skill, rely on descriptions | The problem above |
| One plugin per skill | Needs a plugin install per project, and the reasons for the choice aren't recorded in the repo |
| Search by keyword or embeddings | Matches words, not intent. "We decided against Kubernetes" would match Kubernetes |
| Fork whole collections | Brings hundreds of weak skills, mixed licences and scripts nobody has read |

What makes the picker choose well:

1. **A card per skill that is separate from the skill's own description.** The card answers "does this project need it?", the description answers "does this task need it?"
2. **`skip_when` lines** that name the near misses: turned down, only read as evidence, already done by the template.
3. **A quote from the plan for every pick.** No quote, no pick.
4. **"None" is a good answer**, and gaps are reported instead of filled with something close.
5. **Sample plans with known answers**, so a change to a card can be measured.

## When the shelf has no match

The picker looks in this order: the shelf, then the Claude plugin directory, then other public skill repos, then its own judgment. A plugin is offered, and Stephen turns it on. A public skill is read in full, licence-checked and shown to Stephen before it's installed. A need that keeps coming back is worth stocking.

## Growing it

The picker reads the index, one line per skill, then only the cards that might match. At several hundred skills, split the index by topic.

## Sources set aside

| Source | Why |
|---|---|
| hashicorp/agent-skills | MPL-2.0. Its text shouldn't be merged into a file under other terms |
| trailofbits/skills | CC BY-SA 4.0. Merging would put the whole skill under that licence |
| anthropics/skills, doc-coauthoring skill | No licence file in the skill's folder |

## Tests that will prove it

See `docs/requirements.md`. `scripts/check.sh` covers the shelf and the installer. `scripts/eval.sh` covers the choices, and needs a signed-in Claude.
