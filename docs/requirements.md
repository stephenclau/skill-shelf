# Requirements

One row per requirement. Every ID needs at least one passing test, or CI fails.
IDs 001 to 099 belong to the template. Start project requirements at REQ-101.

| ID | Requirement |
|---|---|
| REQ-001 | Claude cannot run commands that delete the code base or rewrite shared history |
| REQ-002 | PR titles follow the agreed prefixes |
| REQ-003 | CI fails when a requirement has no passing test, or a test has no requirement |
| REQ-004 | Workflow files are numbered with two digits and match their display names |
| REQ-005 | The pipeline detects the languages and Dockerfile in the repo |
| REQ-006 | GitHub blocks history loss on branches and release tags, even if the Claude guard is bypassed |
| REQ-010 | Cloud sessions load the latest rules, or the repo's copy when GitHub can't be reached |
| REQ-011 | A merged change to the rules, guard, skills or permissions reaches the machine at the next session |
| REQ-007 | One request creates a repo that is personalized, pushed and protected, with no manual steps |
| REQ-008 | The global install adds the rules, guard and skill without losing existing settings |
| REQ-009 | Checks on a release PR start without a click or a token |
