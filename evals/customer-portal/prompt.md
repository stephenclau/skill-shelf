---
expected_outcome: "app-security, python-service, web-frontend"
max_turns: 25
allowed_tools: [Read, Glob, Grep, Skill]
---

Here is the planning conversation for a new project, transcribed from a call. Which skills from my shelf should this project get?

<plan>
The customer portal. People sign up, log in, upload their insurance documents, and see the status of their claim. React on the front, and a Python API behind it that we'll be running for years. There's going to be health information in those documents. The platform team takes the image and deploys it, and they own the logging and monitoring, so we stop at the image. It has to work with a screen reader, that's in the contract.
</plan>
