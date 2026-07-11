#!/usr/bin/env python3
"""
Claude Code Pre-Tool-Use Hook: Block Dangerous Bash Commands

Intercepts dangerous commands before they are executed.
Blocks: rm -rf, DROP TABLE, git push --force, TRUNCATE, DELETE FROM (without WHERE)

Installation:
    mkdir -p ~/.claude/hooks
    cp dangerous_cmd_hook.py ~/.claude/hooks/pre_tool_use.py
"""

import re
import os
import sys
from datetime import datetime

# Dangerous patterns to block
DANGEROUS_PATTERNS = [
    # rm -rf pattern
    (r'\brm\s+-rf\b', 'rm -rf is dangerous and will delete all files recursively'),
    # SQL DROP TABLE
    (r'\bDROP\s+TABLE\b', 'DROP TABLE will permanently delete database tables'),
    # git push --force
    (r'\bgit\s+push\s+--force\b', 'git push --force can overwrite remote history dangerously'),
    # TRUNCATE
    (r'\bTRUNCATE\b', 'TRUNCATE will instantly delete all data from a table'),
    # DELETE FROM without WHERE
    (r'\bDELETE\s+FROM\b(?!.*\bWHERE\b)', 'DELETE FROM without WHERE clause will delete ALL rows'),
]

LOG_FILE = os.path.expanduser('~/.claude/hooks/blocked.log')

def log_blocked_attempt(command, project_path):
    """Log blocked command attempt to file."""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_entry = f"[{timestamp}] BLOCKED: {command} | Project: {project_path}\n"
    
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(log_entry)
    except Exception as e:
        # If logging fails, continue but warn
        print(f"Warning: Could not write to log file: {e}", file=sys.stderr)

def is_command_dangerous(command):
    """Check if a command matches any dangerous pattern."""
    for pattern, reason in DANGEROUS_PATTERNS:
        if re.search(pattern, command, re.IGNORECASE):
            return True, reason
    return False, None

def pre_tool_use(event):
    """
    Claude Code hook function - called before tool execution.
    
    Args:
        event: dict with keys like 'type', 'command', 'project_path'
    
    Returns:
        dict with 'block' key if command should be blocked, or None to allow
    """
    # Get the command from the event
    command = event.get('command', '')
    project_path = event.get('project_path', os.getcwd())
    
    if not command:
        return None
    
    # Check if command is dangerous
    is_dangerous, reason = is_command_dangerous(command)
    
    if is_dangerous:
        # Log the blocked attempt
        log_blocked_attempt(command, project_path)
        
        # Return block response
        return {
            'block': True,
            'message': f'⚠️ Command blocked by security hook:\n\n'
                      f'Command: {command}\n\n'
                      f'Reason: {reason}\n\n'
                      f'This command has been logged to: {LOG_FILE}'
        }
    
    # Allow the command to proceed
    return None
