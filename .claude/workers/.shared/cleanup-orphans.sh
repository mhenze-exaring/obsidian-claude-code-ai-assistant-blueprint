#!/bin/bash
# cleanup-orphans.sh - Kill orphaned MCP server processes
#
# Finds MCP server processes whose parent Claude process is gone
# Safe to run periodically via cron or manually
#
# Usage:
#   ./cleanup-orphans.sh        # Dry-run (show what would be killed)
#   ./cleanup-orphans.sh --kill # Actually kill orphaned processes

set -e

DRY_RUN=true
[[ "$1" == "--kill" ]] && DRY_RUN=false

echo "🔍 Scanning for orphaned MCP processes..."
echo ""

# Find MCP-related processes (obsidian, atlassian, slack, etc.)
# that have init (PID 1) or systemd as parent (orphaned)
orphans=()

while IFS= read -r line; do
    pid=$(echo "$line" | awk '{print $2}')
    ppid=$(echo "$line" | awk '{print $3}')
    cmd=$(echo "$line" | awk '{for(i=11;i<=NF;i++) printf $i" "; print ""}')

    # Check if parent is init/systemd (PPID 1) or if parent doesn't exist
    if [[ "$ppid" == "1" ]] || ! ps -p "$ppid" > /dev/null 2>&1; then
        # Filter for MCP-related processes
        if echo "$cmd" | grep -qE "mcp-server|obsidian-mcp|mcp-atlassian|slack-mcp"; then
            orphans+=("$pid:$cmd")
        fi
    fi
done < <(ps aux | grep -E "mcp|obsidian.*plugin" | grep -v grep | grep -v "cleanup-orphans")

if [[ ${#orphans[@]} -eq 0 ]]; then
    echo "✅ No orphaned MCP processes found"
    exit 0
fi

echo "Found ${#orphans[@]} orphaned MCP process(es):"
echo ""

for entry in "${orphans[@]}"; do
    pid="${entry%%:*}"
    cmd="${entry#*:}"
    echo "  PID $pid: ${cmd:0:80}..."
done

echo ""

if [[ "$DRY_RUN" == true ]]; then
    echo "ℹ️  Dry-run mode. Run with --kill to terminate these processes."
else
    echo "🔪 Killing orphaned processes..."
    for entry in "${orphans[@]}"; do
        pid="${entry%%:*}"
        kill "$pid" 2>/dev/null && echo "   Killed PID $pid" || echo "   Failed to kill PID $pid"
    done
    echo ""
    echo "✅ Done"
fi
