---
name: observability
description: Add and fix logs, metrics, traces, dashboards, alerts and service level objectives (SLOs), with OpenTelemetry, Prometheus or Grafana. Use when instrumenting a service, when nobody can tell what production is doing, or when alerts are noisy or missing.
license: MIT, see NOTICE.md
---

# Observability

## Start with the questions

Before adding anything, write two to four questions someone will ask when this breaks at night, such as "what share of payments fail, and is it us or the provider?" Every signal must help answer one. If you can't name the questions, stop and ask.

| Signal | Answers | Cost |
|---|---|---|
| Metric | Is something wrong, and how much? | Low, unless labels explode |
| Trace | Where did the time go? | Medium, so sample |
| Log | What happened in this one case? | Grows with traffic |

Use OpenTelemetry in the code, so the backend can change later. Use whatever backend the project already has.

## Logs

- One JSON object per event: a stable event name plus fields. No sentences with values pasted in.
- Put a request ID on every line, and the trace ID when there is one, and pass it on through HTTP headers and queue messages. Also record how the run started (schedule, webhook, by hand), because an ID alone doesn't tell you.
- `error` means a person may need to act. `warn` means it was handled. `info` is a business event. `debug` is off in production.
- Choose which fields to log. Never whole bodies, tokens, passwords or personal data.

## Metrics

- For anything that takes requests, and for each outside dependency: rate, errors, duration.
- For queues, pools and machines: how busy, how backed up, errors.
- Duration is a histogram. Read p95 and p99, never the average.
- **Labels come from short fixed lists:** the route template, the status class, the provider. A user ID, full URL or error message as a label creates a new series each time and can take the metrics system down.
- Counters end in `_total`, and units go in the name: `_seconds`, `_bytes`.

## Traces

Turn on automatic instrumentation first. Add your own spans only around work that matters. Carry the trace context across queues and jobs, or the trace breaks there. If the backend can choose after the fact, keep every error and slow trace and sample the rest.

## Alerts

- Page on what users feel: error rate, latency, work not getting done. High CPU belongs on a dashboard.
- Two levels only. **Page:** act now. **Ticket:** act this week.
- Every alert has an action, a duration, and a link to a runbook that says what it means, what to check first and who to call. If the action is "ignore it", delete the alert.
- Alert when data stops arriving. A dead exporter looks the same as a quiet, healthy service.

## Service level objectives

- The measure is good events divided by all events, as users see them.
- **Never invent the target.** Measure what it is today, propose a number, and mark it "proposed" until Stephen or the owner agrees. Don't copy 99.9% from an example.
- The error budget is 1 minus the target. Agree in advance what stops when it runs out.
- Alert on how fast the budget is burning, using a short and a long window together, so a blip doesn't page and a slow leak still shows.

## Dashboards

One per service. Top row: is it healthy for users? Next row: rate, errors, duration. Below that: dependencies and resources. Mark deploys on the graphs. Keep dashboards and alert rules in the repo.

## Prove it works

- [ ] Force an error, then find it from its request ID alone
- [ ] Follow one request across every service without a gap
- [ ] Fire each new alert once, and check it reached the right place with a working runbook link
- [ ] Search real log output for secrets and personal data
- [ ] Someone who didn't write it answers the opening questions from the dashboard
