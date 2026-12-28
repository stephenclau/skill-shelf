---
name: kubernetes
description: Write, secure and debug Kubernetes manifests, Helm charts and GitOps setups with Argo CD or Flux. Use for Deployments, Services, ingress or gateway, RBAC, network policies, pod security, chart values, sync problems, or pods that won't start.
license: MIT, see NOTICE.md
---

# Kubernetes

Look at the cluster's version, what already deploys to it (Helm, Kustomize, Argo CD, Flux, plain YAML) and follow that. Check API versions against the cluster with `kubectl api-resources`. Old examples use removed ones.

**Changing a live cluster needs Stephen's approval.** Reading, `kubectl diff` and `--dry-run=server` don't. Check `kubectl config current-context` before every command that writes.

## Every workload has

```yaml
spec:
  serviceAccountName: my-app              # its own, not default
  automountServiceAccountToken: false     # unless it calls the Kubernetes API
  securityContext:
    runAsNonRoot: true
    seccompProfile: { type: RuntimeDefault }
  containers:
    - name: app
      image: registry.example.com/my-app@sha256:...   # a digest, never :latest
      resources:
        requests: { cpu: 100m, memory: 128Mi }        # from measurement
        limits: { memory: 256Mi }
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities: { drop: [ALL] }
      readinessProbe: { httpGet: { path: /health/ready, port: 8080 } }
      livenessProbe: { httpGet: { path: /health/live, port: 8080 } }
```

- **Readiness** checks dependencies and takes the pod out of traffic. **Liveness** checks only the process. If liveness checks the database, a database blip restarts every pod at once.
- Always set a memory limit. A CPU limit is a choice: it throttles, so set one only when neighbours need protecting.
- More than one replica also needs a PodDisruptionBudget and a topology spread.
- Use the standard `app.kubernetes.io/*` labels. A Deployment's selector can't be changed later.

## Security

- Label each namespace with Pod Security Standards. Aim for `restricted`, and use `warn` first on an existing namespace.
- Start network policy from deny-all, then allow what is needed, including DNS on UDP and TCP 53. Check that the cluster's network plugin enforces policies. Some accept them and do nothing.
- RBAC: a Role before a ClusterRole, named resources, no `*`. Being able to `list` secrets is being able to read them all. Being able to create pods in a namespace is being able to use any secret in it.
- A Kubernetes Secret is encoded, not encrypted. Keep real values in a secret manager with External Secrets, or commit only sealed ones.

## Packaging

| Use | When |
|---|---|
| Plain YAML | One environment, a handful of files |
| Kustomize | Same app, small differences per environment |
| Helm | Others install it, or it needs real templating |

For Helm: document every value, keep a `values.schema.json`, pin dependency versions, and keep logic out of templates. Check with `helm lint`, then `helm template ... | kubectl apply --dry-run=server -f -`.

## GitOps

- Git is the only way in. If someone fixes the cluster by hand, put it in Git or lose it.
- Keep the app's code and its deploy config apart, and separate environments by folder, not branch.
- `prune` deletes what leaves Git, and `selfHeal` reverts hand changes. Turn both on for non-production first. For production, start with manual sync.
- CI writes the new image digest to Git. It doesn't need cluster credentials.

## When a pod won't run

Start with `kubectl describe pod` and read the events. Then:

| State | Usual cause |
|---|---|
| Pending | Requests too big, no matching node, or an unbound volume |
| ImagePullBackOff | Wrong name or digest, or no pull credentials |
| CrashLoopBackOff | `kubectl logs --previous`. Often missing config or a bad liveness probe |
| OOMKilled | The memory limit is under real use, or there's a leak |
| Running but no traffic | `kubectl get endpointslices`. Empty means the selector or readiness is wrong |
| Forbidden | `kubectl auth can-i VERB RESOURCE --as system:serviceaccount:NS:NAME` |

## Done when

- Server-side dry run passes, and `kubectl diff` shows only what you meant
- The rollout finished, and a deliberately bad image was stopped by readiness without an outage
- `kubectl rollout undo`, or a Git revert under GitOps, was tried once
