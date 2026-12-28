---
expected_outcome: "mcp-server"
max_turns: 25
allowed_tools: [Read, Glob, Grep, Skill]
---

Here is the planning conversation for a new project, transcribed from a call. Which skills from my shelf should this project get?

<plan>
I'm sick of copying tickets. I want Claude to be able to look up our Jira tickets, search them, and add a comment, so build me a server for that, in Python. I checked and the vendor's own one is blocked for us. It just runs on my laptop, it's only me, I'll put my own API token in an environment variable. No web page or anything.
</plan>
