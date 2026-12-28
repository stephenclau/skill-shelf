---
name: app-security
description: Threat model, build and review the security of an app or API. Use when handling logins, sessions, permissions, user input, file uploads, webhooks, payments, personal data, secrets, new dependencies or LLM output, and when checking against the OWASP Top 10.
license: MIT, see NOTICE.md
---

# Application security

Two references hold the detail. `references/hardening-patterns.md` has code for each defence, in TypeScript, so translate it to the project's stack. `references/security-checklist.md` is the sign-off list and has the package manager tables.

## Threat model first

Spend five minutes before writing any defence. Put the answers in `docs/plan.md`.

1. **Boundaries.** Where does data from someone else come in? Forms, uploads, webhooks, other APIs, queues, file names, and LLM output. Trust depends on who wrote the value, not on how it arrived.
2. **Assets.** What is worth stealing or breaking?
3. **STRIDE at each boundary:**

| Threat | Ask |
|---|---|
| Spoofing | Can someone pretend to be another user or service? |
| Tampering | Can it be changed on the way, or at rest? |
| Repudiation | Could someone do this and deny it? |
| Information disclosure | Can it leak, including through errors and logs? |
| Denial of service | Can one caller use it all up? |
| Elevation of privilege | Can someone get rights they shouldn't have? |

4. **Turn each real threat into a requirement and a failing test**, before the fix.

## Always

- Check permission on every request, for this user and this record. Being logged in isn't permission. Missing this check is the most common serious hole.
- Parameterise every query. Never build SQL, shell commands or paths from input.
- Validate at the edge against an allowed shape and size. Reject the rest.
- Let the framework escape output.
- Use the framework's or provider's login. Don't write your own. Hash passwords with argon2, scrypt or bcrypt.
- Session cookies are `HttpOnly`, `Secure` and `SameSite`. No session tokens in local storage.
- Limit login and other costly endpoints. With more than one instance, count in a shared store.
- Before fetching a URL a user gave you, allowlist the host and block private addresses, including after DNS changes and redirects.
- Users see generic errors. Details go to the server log.

## Ask Stephen first

New login or permission logic, a new kind of personal or payment data, a new outside service that receives data, looser CORS, file uploads, or wider roles.

## Secrets

They come from the environment or a secret manager. Scan before each commit. **If one reaches a remote, it is burned: rotate it first, then clean the history.** Cleaning history is a rewrite, so ask.

## Dependencies

- Install from the lockfile in CI, with install scripts blocked unless reviewed.
- Rank a CVE by whether your code can reach it. Never force-upgrade blindly. If you accept one, write down why and set a date to look again.
- An audit only finds known problems. For a new package, check the exact name, owner, age and release history.

## Personal data

The safest data is data you never collected. For each field, write why you need it and when it is deleted. Deleting must reach backups, caches, logs and analytics copies. Which laws apply is a question for a person. Flag it.

## LLM features

- Treat model output like user input. Never run it, query with it or render it raw.
- Any text the model reads can contain instructions. Enforce permissions in code, not in the prompt.
- Keep secrets and other customers' data out of the context. Confirm before a tool does anything that can't be undone. Cap tokens, calls and loops.

## Done when

- Each threat has a test that failed before the fix and passes after
- One user can't read, change or list another user's records, tested on every endpoint
- `references/security-checklist.md` is worked through, and each "no" is written down with a reason
