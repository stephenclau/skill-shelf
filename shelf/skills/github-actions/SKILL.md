---
name: github-actions
description: Build, change and debug GitHub Actions workflows that test, build and deploy. Use when adding a deploy, an environment or approval gate, OIDC to a cloud, a release or rollback job, or a reusable workflow, and when a workflow fails, hangs or runs too slowly.
license: MIT, see NOTICE.md
---

# GitHub Actions

Read the workflows already in the repo first. If it came from Stephen's template, `00-pipeline.yml` calls the numbered steps: add the next numbered file and call it from there. Don't start a second pipeline beside it.

## Rules

1. **Build once, promote the same thing.** Push the image, record its digest, scan that digest, and deploy that digest to every environment. A rebuild for production is a different, untested artifact.
2. **No long-lived cloud keys.** Use OIDC: `permissions: id-token: write` on the deploy job only, and a cloud role whose trust policy names this exact repo and environment or branch. Never a wildcard `sub`.
3. **Least privilege.** Set `permissions: contents: read` at the top and widen per job.
4. **Pin actions by full commit SHA**, with the version in a comment. Look up the current release. Don't write a version from memory.
5. **Untrusted text never goes into a script.** Pass `${{ inputs.* }}`, PR titles, branch names and issue text through `env:`, then quote the shell variable. Don't check out and run fork code under `pull_request_target`.
6. **Production waits for a person.** Use a GitHub environment with required reviewers, and check the reviewer exists: a gate with nobody assigned waits forever or doesn't gate at all. Private repos on some plans don't get required reviewers, so confirm it before relying on it.
7. **One deploy at a time.** Give each environment a `concurrency` group with `cancel-in-progress: false`.
8. **Fix a red check. Never skip, loosen or delete it.**

## Shape of a deploy

```yaml
permissions:
  contents: read

jobs:
  build:            # test, build, push, scan. Outputs the image digest
    permissions: { contents: read, packages: write }
    outputs:
      digest: ${{ steps.push.outputs.digest }}

  staging:
    needs: build
    environment: staging
    concurrency: { group: deploy-staging, cancel-in-progress: false }
    permissions: { contents: read, id-token: write }
    # deploy needs.build.outputs.digest, then run the readiness check

  production:
    needs: [build, staging]
    environment: production        # required reviewers live here
    concurrency: { group: deploy-production, cancel-in-progress: false }
    permissions: { contents: read, id-token: write }
    # same digest, same check, roll back on failure
```

## Choosing a rollout

| Rollout | Choose it when | Cost |
|---|---|---|
| Rolling | Stateless service. The default | Old and new run side by side briefly |
| Blue-green | You need an instant way back, or a long warm-up | Double the infrastructure for a while |
| Canary | Enough traffic for a metric to mean something | Needs traffic splitting and a metric gate |
| Recreate | Dev, batch jobs, or only one copy may run | Downtime |

Don't choose canary for a low-traffic service. The metric never has enough data, so promotion stalls or passes blindly.

## After the deploy

- Check a **readiness** endpoint that touches the real dependencies. A `/ping` that returns 200 while the database is down proves nothing.
- Roll back automatically when that check fails, and have a manual rollback job that takes a version.
- Rolling back code doesn't roll back the database. Keep each migration compatible with the previous release. Drop columns only after the old version is gone everywhere.

## When it goes wrong

| Symptom | Look at first |
|---|---|
| Production job never starts | Environment reviewers, branch rules on the environment, a stuck `concurrency` group |
| OIDC says not authorized | `id-token: write` on that job, then `aud`, then the exact `sub` the job sends |
| Every build is slow | `COPY . .` before the dependency install, no cache, jobs in series that could be parallel |
| Passes locally, fails in CI | Unpinned tool versions, files that are gitignored, test order |
| Healthy in the pipeline, broken for users | The health check is shallow |

Speed it up in this order: cache dependencies, run jobs in parallel, use path filters, shard tests, then larger runners. Path filters on a required check can leave a PR waiting forever, so filter inside the job instead.

## Done when

- A PR shows each check, and a deliberately broken commit is blocked
- Staging deployed, passed the readiness check, and the logs show the same digest that was built
- Rollback was run once, on purpose
- No cloud key exists in the repo's secrets
