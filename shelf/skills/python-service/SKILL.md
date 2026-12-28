---
name: python-service
description: Structure, write, test and package a Python service, API, worker or library. Use for project layout, uv and pyproject, typed settings, error handling, retries, async code, pytest fixtures and mocks, or a Python Dockerfile.
license: MIT, see NOTICE.md
---

# Python service

Follow what the repo already does. These defaults are for new code and for places where the repo has no habit yet.

## Layout

```
pyproject.toml      # one source of metadata, dependencies and tool settings
uv.lock             # committed
src/my_app/
  config.py         # the only place that reads the environment
  api/              # HTTP in and out. No business rules
  services/         # business rules. No HTTP, no SQL
  repositories/     # data access
tests/
```

Dependencies point inward: `api` calls `services`, never the other way. Keep it flat, and split by business area (`orders/`, `users/`) only when there really are several. A script or small tool needs none of these folders.

## Rules

1. **Lock everything.** `uv add` to add, `uv sync --locked` in CI, so an out-of-date lockfile fails the build. Look up current versions.
2. **Settings are typed and fail at startup.** One `pydantic-settings` class. No default for a secret. Use `SecretStr` so it can't be printed by accident.
3. **Type every public function**, and run the type checker in CI.
4. **Validate at the edge.** Parse input into a model once, then trust the type inside. Return response models, never database rows.
5. **Catch only what you can handle.** Name the exception, add context, `raise ... from err`. Never `except Exception: pass`.
6. **Every network call has a timeout.** Retry in one layer only, only on temporary errors, only if repeating is safe, with backoff and jitter.
7. **A batch reports each failure.** One bad item doesn't stop the rest, and doesn't vanish either.
8. **Close what you open** with `with` or `async with`.
9. **Log events with fields**, not sentences. Never log secrets or whole request bodies.

## Async

Choose async when the work is mostly waiting on many connections at once. Otherwise plain functions are simpler, and a thread pool often does the job.

- Never block the loop. No `requests`, `time.sleep` or heavy CPU work inside `async def`. Use an async client, `asyncio.sleep`, or `asyncio.to_thread`.
- Use `asyncio.TaskGroup` for work that belongs together, and a semaphore to cap how much runs at once.
- Let `CancelledError` through.

## Tests

Stephen's order: requirement, then test, then code. Tag each test with its requirement ID.

- Name what should happen: `test_login_with_expired_token_is_refused`.
- Test the failures: bad input, timeout, duplicate, empty, partial.
- Mock only what you don't own, at the edge. If a test needs four mocks, the code mixes rules with I/O. Split the code.
- Use the real database in a container for repository tests. SQLite standing in for Postgres hides bugs.
- Use `parametrize` instead of copied tests, a fixed clock instead of `sleep`, and Hypothesis for parsers and anything that converts back and forth.
- Coverage shows what was never run. It isn't the goal.

## Container

- Two stages: build the environment with uv, then copy only `.venv` and the app into a slim image.
- Copy `pyproject.toml` and `uv.lock` before the code, so dependencies stay cached.
- Run as a non-root user, with the command in list form so it receives stop signals.
- Finish work in progress when asked to stop.

## Before you call it done

- [ ] A fresh clone runs with the commands in the README
- [ ] Starting without a required setting fails at once and names the setting
- [ ] Format, lint, types and tests pass, with the output shown
- [ ] The slowest dependency was made to time out, and the service coped
