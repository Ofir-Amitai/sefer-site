---
name: clickup-api
description: ClickUp tasks through a compact API script instead of the ClickUp MCP. Use to read, list, create or update ClickUp tasks, change status or tags, or read and add comments.
---

`scripts/cu.sh` in this skill's folder calls the ClickUp REST API and prints only the fields that matter, so it costs far fewer tokens than the MCP tools. Run it with `bash <this folder>/scripts/cu.sh <command>`; `cu.sh` with no arguments prints the usage.

| Need | Command |
| --- | --- |
| One task: details, subtasks, custom fields, description | `task <id>` |
| Tasks in a list, one line each (id, status, name, assignees, url) | `tasks <list_id> [--status S] [--tag T] [--closed]` |
| New task or subtask | `create <list_id> "<name>" [--status S] [--parent ID] [--tag T] [--field ID=VALUE] [--desc-file F]` |
| Status, name or description | `update <id> [--status S] [--name N] [--desc-file F]` |
| Comments | `comments <id>`, `comment <id> "<text>"` or `comment <id> --file F` |
| Tags | `tag add <id> <tag>`, `tag remove <id> <tag>` |
| Custom fields and their option ids | `raw GET /list/<list_id>/field --jq '.fields[] | {id, name, options: [.type_config.options[]? | {id, name}]}'` |
| Set a custom field (dropdown: the option id) | `raw POST /task/<id>/field/<field_id> '{"value":"..."}' --jq .` |
| Every task in a list with description, status and dependencies | `raw GET "/list/<list_id>/task?subtasks=true&include_markdown_description=true&page=0" --jq '{last_page, tasks: [.tasks[] | {id, name, url, status: .status.status, parent, dependencies, description: .markdown_description}]}'`; raise `page` until `last_page` is true |
| Statuses of a list | `raw GET /list/<list_id> --jq '[.statuses[].status]'` |
| My user id | `raw GET /user --jq .user.id` |
| Assign a task | `raw PUT /task/<id> '{"assignees":{"add":[<user_id>]}}' --jq .id` |
| Task `<id>` waits on another task | `raw POST /task/<id>/dependency '{"depends_on":"<blocker_id>"}' --jq .` |
| Link related tasks | `raw POST /task/<id>/link/<other_id> --jq .task.id` |
| Anything else in API v2 | `raw <METHOD> <path> [json] --jq '<filter>'`, always with a `--jq` filter that keeps only the fields you need |

- Write long descriptions and comments to a scratch file and pass `--desc-file` / `--file`; quoting multi-line text on the command line breaks.
- Task ids, list ids and status names come from the project config (`AGENTS.md` / `CLAUDE.md`, **ClickUp Integration**) or `docs/agents/clickup-git-workflow.md`. Status names must match the list's statuses exactly.
- Link a task in replies as `[Task name](url)`.
- Use the ClickUp MCP only for what API v2 cannot do: adding or renaming a dropdown option (such as a new Version), full-text search across the workspace, uploading a file attachment, and ClickUp Brain.

**Token:** the script reads `CLICKUP_API_TOKEN`, then the macOS Keychain items `clickup-api-token` and `factory-clickup-token` (Software Factory's). When it exits with "no token", do the work through the ClickUp MCP if it is connected, and mention once that a token makes this cheaper; if it is not connected, stop. Either way, tell the user how to create a personal token (ClickUp → avatar → Settings → Apps → API Token, starts with `pk_`) and store it with `security add-generic-password -U -a "$USER" -s clickup-api-token -w`, which prompts for it. Never ask them to paste the token into the chat.
