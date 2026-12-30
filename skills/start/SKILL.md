---
name: start
description: New repo, new project or freshly agreed plan? Use this first. Loads Stephen's global rules, project template and fixed skill rule from GitHub, in any project or chat, even with no repos attached. Not needed on his own machine, where the new-repo skill does this.
---

# Start from Stephen's template

Neither claude-project-template nor skill-shelf has to be in the project. Don't ask Stephen to add them.

Skip any part that is already in this conversation. Fetch the rest as raw text, not as a summary, from `https://raw.githubusercontent.com/stephenclau/claude-project-template/main/`:

| Part | File | When |
|---|---|---|
| Global rules | `.claude/how-stephen-works.md` | Always. Follow them from here on |
| Fixed skill rule | `CLAUDE.md`, the section that starts "Skills:" | Once a plan is agreed |
| New repo | `global/skills/new-repo/SKILL.md`, the cloud steps | When he asks for a repo, or agreed work needs one |

If you hand the work to a thread, tell it to use this skill first. If a file can't be fetched, say which one. Don't fill in the rules from memory.
