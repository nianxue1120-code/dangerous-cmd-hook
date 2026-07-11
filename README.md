# Claude Code Dangerous Command Blocker Hook

A pre-tool-use hook for [Claude Code](https://docs.anthropic.com/claude-code/hooks) that intercepts and blocks dangerous bash commands before they are executed.

## Features

- Blocks m -rf commands
- Blocks DROP TABLE SQL statements
- Blocks git push --force
- Blocks TRUNCATE table commands
- Blocks DELETE FROM without WHERE clause
- Logs all blocked attempts with timestamp, command, and project path
- Displays clear warning message to Claude

## Installation

Install in **2 commands**:

`ash
mkdir -p ~/.claude/hooks
cp dangerous_cmd_hook.py ~/.claude/hooks/pre_tool_use.py
`

That's it! The hook will automatically activate when you run Claude Code.

## How It Works

The hook registers as a pre_tool_use hook in Claude Code's hook system. Before any tool execution, it:

1. Extracts the command being executed
2. Checks against a list of dangerous patterns using regex
3. If a match is found, blocks the command and logs the attempt
4. Allows safe commands to proceed normally

## Blocked Patterns

| Pattern | Reason |
|---------|--------|
| m -rf | Recursive force delete can destroy entire directory trees |
| DROP TABLE | Permanently deletes database tables |
| git push --force | Overwrites remote history, can cause data loss |
| TRUNCATE | Instantly deletes all data from a table |
| DELETE FROM (no WHERE) | Deletes ALL rows from a table |

## Logging

All blocked attempts are logged to ~/.claude/hooks/blocked.log with:
- Timestamp
- The attempted command
- The project path

Example log entry:
`
[2026-07-11 16:47:00] BLOCKED: rm -rf /tmp/data | Project: /home/user/project
`

## License

MIT License
