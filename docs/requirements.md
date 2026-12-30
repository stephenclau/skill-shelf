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
| REQ-009 | Checks on a release PR start without a click or a token |
| REQ-101 | Every skill on the shelf has a card that says when a project should and shouldn't get it |
| REQ-102 | The index and the credits always match the cards |
| REQ-103 | The shelf holds only text, from sources whose licences allow merging, with credit kept |
| REQ-104 | A project gets only the skills that were approved, with the reason in CLAUDE.md, and nothing of its own is overwritten |
| REQ-105 | Skills on the shelf never load by themselves |
| REQ-106 | The picker can be tested against sample plans with known answers, including plans that need no skill |
| REQ-107 | Every cloud session gets Stephen's rules, template and skill rule, even in a project with no repos |
| REQ-108 | When the shelf has no match, the picker looks in the Claude plugin directory, then other public skill repos, and only then uses its own judgment |
