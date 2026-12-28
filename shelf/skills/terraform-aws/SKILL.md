---
name: terraform-aws
description: Write, review, refactor and debug Terraform or OpenTofu for AWS, including IAM, modules, remote state, tests and plan or apply in CI. Use for any .tf file, a plan that wants to destroy or replace something, a stuck state lock, drift, or an import.
license: Apache-2.0, see NOTICE.md
---

# Terraform on AWS

This file is the short version. The files in `references/` hold the depth. Load only the one that matches the job. If a reference disagrees with this file, this file wins.

## Hard stops

- **Never apply to a real environment without a saved plan that Stephen has seen and approved.** Apply that plan file, not a fresh plan.
- **Never destroy** without `terraform plan -destroy`, the full list of what goes (including dependents pulled in by locals and `for_each`), and a clear yes. Never `-auto-approve` a destroy.
- **IAM changes go through code and a PR**, never the console. Run IAM Access Analyzer policy validation on them before merge.
- **No long-lived AWS keys.** CI uses OIDC roles.
- Never edit state by hand. Back it up before `state mv`, `state rm` or `import`, and prefer `moved`, `removed` and `import` blocks, because they get reviewed.

## Start by finding out

Terraform or OpenTofu, and the exact version. Provider versions. Where state lives. Who runs apply, and from where. How critical the environment is. Say what you assumed if you can't find it. Check the version before using a newer feature:

| Feature | Terraform needs |
|---|---|
| `moved` blocks | 1.1 |
| `import` and `check` blocks | 1.5 |
| `terraform test` | 1.6 |
| Mock providers, `removed` blocks | 1.7 |
| S3 native locking (`use_lockfile`) | 1.10 |
| Write-only arguments | 1.11 |

OpenTofu numbers differ. Look them up.

## Find the failure, then the file

| What you see | What it is | Read |
|---|---|---|
| A refactor plans to destroy and recreate, or `count` items shuffle | Identity churn | `references/code-patterns.md` |
| Secrets in variables, state, plans or logs | Secret exposure | `references/security-compliance.md` |
| One state holds too much, or prod shares with dev | Blast radius | `references/state-management.md`, `references/module-patterns.md` |
| Stuck lock, backend move, drift, recovery | State trouble | `references/state-management.md` |
| CI plan differs from local, or apply re-plans | CI drift | `references/ci-cd-workflows.md` |
| Tests pass but the resource is wrong | Test blind spot | `references/testing-frameworks.md` |

## Defaults

- **Identity:** `for_each` with stable keys. `count` only for on or off. Rename with a `moved` block and check the plan shows 0 to destroy.
- **State:** S3 with versioning, encryption and native locking. One state per environment and component, such as `prod/networking`.
- **Versions:** pin the runtime and providers and commit `.terraform.lock.hcl`. Upgrade in a separate PR from feature changes. Look up current versions.
- **Modules:** small, one purpose, typed and described inputs, `validation` where a wrong value would hurt. Pin module versions exactly in production. Write a module when something is used twice, not before.
- **Secrets:** `sensitive = true` only hides the display. The value is still in state. Use write-only arguments, or have the app read Secrets Manager at runtime.
- **Security groups:** separate `aws_vpc_security_group_ingress_rule` and `_egress_rule` resources, no inline blocks, nothing open to `0.0.0.0/0` except a public load balancer on 443.
- **IAM:** name the actions and resources. No `*` on both. A role per workload. GitHub's OIDC trust names the exact repo and branch or environment in `sub`.
- **Tags:** set through `default_tags` on the provider.

## Check your work

```bash
terraform fmt -check -recursive
terraform validate
terraform test          # if tests exist
trivy config .
terraform plan -out=tfplan
```

Read the plan line by line. Every replace and destroy needs a reason you can say out loud.

## What to hand back

1. What you assumed: versions, backend, environment
2. The risk this change touches, and what you traded off
3. The plan summary: add, change, destroy
4. How to undo it, for anything that replaces, destroys or moves state
