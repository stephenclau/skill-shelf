---
name: mcp-server
description: Design, build, test and evaluate an MCP (Model Context Protocol) server that lets Claude or another agent use an API, database or internal tool. Use for tool design, schemas, transports, authentication, or a server whose tools the model picks wrongly.
license: Apache-2.0, see NOTICE.md
---

# MCP server

The measure of a server is whether a model can finish real tasks with it, not how many endpoints it covers.

## Before building

1. **Check that one doesn't already exist**, from the vendor first. If it does, stop and tell Stephen.
2. Write five real tasks someone will ask for. Design tools for those, then widen.
3. Read the current docs. The SDKs move fast:
   - Protocol: `https://modelcontextprotocol.io/sitemap.xml`, then pages with `.md` added
   - Python: `https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/main/README.md`
   - TypeScript: `https://raw.githubusercontent.com/modelcontextprotocol/typescript-sdk/main/README.md`

| Choose | When | Read |
|---|---|---|
| Python | The default here, or the service is already Python | `references/python_mcp_server.md` |
| TypeScript | The project is TypeScript, or it ships to many clients | `references/node_mcp_server_v2.md` |
| stdio | One person, on their own machine. Never print to stdout, it breaks the protocol | |
| Streamable HTTP | Remote or shared. Not SSE, which is deprecated | |

If the live docs disagree with a reference file, the live docs win.

## Tools

- Name them `service_verb_thing`, such as `github_create_issue`, so they don't clash with other servers.
- The description says what it does, when to use it, when not to, and what comes back. The model chooses from this text alone.
- Prefer one tool that does a whole job over three that must be chained, but keep the simple ones for jobs you didn't foresee.
- Typed inputs with limits and an example in each field. Structured output with a schema.
- Return only useful fields. Page every list, 20 to 50 at a time, and say if there is more. Cap long text, and say it was cut.
- An error comes back as a tool result that says what to do next: "No project 'abc'. Call jira_list_projects to see the names."
- Set the hints: read-only, destructive, idempotent, open-world. They are hints, not protection.

## Safety

- Read-only first. Add writing tools one at a time, each with a reason.
- Permissions are enforced in the server, with the caller's own rights where possible, never one admin key for everyone.
- Remote servers use OAuth and accept only tokens issued for this server. Don't pass a caller's token on to another API.
- A local HTTP server listens on `127.0.0.1` and checks the `Origin` header.
- Validate every argument. Treat text fetched from the service as untrusted: it can carry instructions to the model.
- Keys come from the environment. Fail at startup if one is missing.

## Test it the way it's used

1. Call each tool by hand in the MCP Inspector, with good input, bad input and an empty result.
2. Connect it to Claude and try the five tasks, with only the tool descriptions to go on.
3. Write ten questions that need several read-only calls and have one fixed, checkable answer. Work out the answers yourself first.
4. When it picks the wrong tool, fix the description before the code.

More detail on naming, paging, transports and security is in `references/mcp_best_practices.md`.
