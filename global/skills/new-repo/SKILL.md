---
name: new-repo
description: Create and fully set up a new GitHub repo from Stephen's project template. Use whenever he asks to spin up, start, create or make a new repo, project or app, including by voice.
allowed-tools: Bash("${CLAUDE_SKILL_DIR}/new-repo.sh" *)
---

# Spin up a new repo

Do every step yourself. Never hand Stephen commands or GitHub clicks.

1. **Name:** pick a short lowercase name with hyphens from what he said. He often dictates, so use the likely spelling. Tell him the name, don't ask.
2. **Public or private:** if he didn't say, ask. This is the only question allowed before creating the repo. On his free GitHub plan, private repos get no branch protection, CodeQL or Pages. Suggest private for anything with client, financial, health or employer information.
3. **Create it:**

   ```bash
   "${CLAUDE_SKILL_DIR}/new-repo.sh" NAME --public "One-line description"
   ```

   Use `--private` instead when that is the answer. Never put private details in the description of a public repo.
4. **Report:** the repo link, the folder, and any `WARN` line in plain words. If the script fails, fix what you can and say what is left. Don't delete a repo to retry.
5. **Keep going:** work in the new folder, and read its `CLAUDE.md`. Ask "to what end?" and agree on the end result. Then fill in `docs/requirements.md` and `docs/plan.md` on a branch, show him the plan, build it, and open a PR.
