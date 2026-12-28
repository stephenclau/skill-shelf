---
name: incident-response
description: Write runbooks, run a live incident, hand over on-call and write blameless postmortems. Use during an outage, when preparing for on-call, when setting severity levels or escalation, or when reviewing what went wrong.
license: MIT, see NOTICE.md
---

# Incident response

## Which job is it?

| Situation | Go to |
|---|---|
| It's broken now | Live incident |
| Getting ready | Runbook |
| Someone else is taking over | Handover |
| It's over | Postmortem |

## One rule for all of them

**Only call something the cause when it was reproduced, or when changing that one thing fixed it.** Otherwise write "Cause: not yet confirmed", list the theories, and say what would confirm each one. Recovering soon after a rollback doesn't prove the rollback fixed it. Keep what you did apart from why it broke.

## Live incident

1. Say how bad it is, who is affected, and since when.
2. Name one person in charge and one person who posts updates. If you're alone, post first, then work.
3. Ask what changed. Look at deploys, config, flags, traffic and outside services.
4. **Stop the harm before finding the cause.** Prefer steps you can undo: roll back, turn off a flag, shed load.
5. Claude can look at anything read-only. A change to production needs Stephen's yes each time, with the command, what it affects and how to undo it.
6. Post on a schedule, even with no news: status, impact, what is happening now, time of the next update.
7. Keep a timeline as you go, with times and the time zone.

| Level | Means | First response |
|---|---|---|
| SEV1 | Down for everyone, data loss or a breach | Now |
| SEV2 | A main feature is badly degraded | Within 30 minutes |
| SEV3 | Small impact, or there is a workaround | Same day |

These are starting values. Use the project's own if it has them. If a breach is possible, save logs and evidence before cleaning up, and bring in security and legal, because deadlines may already be running.

## Runbook

Write it for a tired person at 3 AM who has never seen the system. One file per alert, in `docs/runbooks/`, named after the alert.

```markdown
# <Alert name>
Owner: <role>   Last tested: <date>
**Means:** what users are seeing
**Check first:** one read-only command, and what good and bad look like
**If bad:** the step, what it affects, how to undo it, and what to do if the command itself fails
**Fixed when:** what to look at, and for how long
**Escalate to:** who, and after how many minutes
```

- Put a read-only check in front of every destructive command, and say what number makes it safe to go on.
- Test it in a drill. A runbook nobody has run is a guess.
- Start with the three lines that matter. Add steps only after an incident shows they're needed.

## Handover

Cover each heading, writing "none" where there is nothing: broken now, being looked into (tried, ruled out, next step), changed recently, known problems and workarounds, coming up. Mid-incident, also say who is in charge and which changes are still half done. The new person repeats it back, and a test page reaches them before the old one leaves.

## Postmortem

Write one for every SEV1 and SEV2, any data loss or breach, and near misses that could have been either. Draft it within two days.

1. **Summary:** what happened, who it affected, how long, in three sentences
2. **Timeline:** started, noticed, stopped, fixed. The gap from started to noticed is often the best lesson
3. **Cause:** confirmed, or not yet, following the rule at the top. Ask why until the evidence runs out, then stop
4. **What helped and what got in the way**
5. **Actions:** few and specific, each with an owner and a date. At least one makes it be noticed sooner, or hurt less

Write about systems, not people. "The deploy tool allowed it", not "X forgot". If an action is "be more careful", replace it with a check.
