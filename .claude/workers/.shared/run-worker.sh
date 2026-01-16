#!/bin/bash
# run-worker.sh - Wrapper for isolated worker calls
#
# Workers are isolated Claude processes with dedicated MCP configuration.
# They are NOT the same as Task Tool Subagents (which inherit all MCP servers).
#
# Usage:
#   ./run-worker.sh <worker-name> [options] [prompt]
#
# Options (must come before prompt):
#   --model <model>     Model to use: sonnet (default), haiku, opus
#   --max-turns <n>     Maximum conversation turns (default: 50)
#   --log-name <name>   Custom log basename (without date/PID suffix)
#   <number>            Legacy: interpreted as max-turns
#
# Examples:
#   # CLAUDE.md only (worker defines its own task)
#   ./run-worker.sh research
#   ./run-worker.sh research --max-turns 50
#
#   # With specific model
#   ./run-worker.sh summarizer --model haiku "Summarize this text"
#
#   # CLAUDE.md + custom prompt (worker instructions + specific task)
#   ./run-worker.sh research "Search for topic X"
#   ./run-worker.sh research --max-turns 10 "Search for topic X"
#
#   # Legacy (still supported): number as max-turns
#   ./run-worker.sh research 10 "Search for topic X"
#
# Prompt logic:
#   - If CLAUDE.md exists: Always load via --append-system-prompt
#   - If custom prompt given: Use as concrete task
#   - If no custom prompt: Worker executes task defined in CLAUDE.md
#
# Expects:
#   .claude/workers/<worker-name>/
#   ├── CLAUDE.md       (recommended - defines worker instructions)
#   ├── .mcp.json       (required - dedicated MCP servers)
#   └── settings.json   (required - permissions/deny list)
#
# Logs are written to:
#   .claude/workers/.shared/logs/<worker-name>-YYYY-MM-DD-<PID>.jsonl

set -e
set -o pipefail

# Track child PIDs for cleanup
CHILD_PIDS=()

# Signal handling for clean shutdown
cleanup() {
    local exit_code=$?
    # Prevent re-entry
    trap - SIGTERM SIGINT SIGPIPE EXIT

    echo "" >> "$USER_LOG" 2>/dev/null || true
    echo "⚠️  Worker terminated (exit code: $exit_code)" >> "$USER_LOG" 2>/dev/null || true

    # Kill tracked child processes
    for pid in "${CHILD_PIDS[@]}"; do
        kill "$pid" 2>/dev/null || true
    done

    # Also try to kill any children of this script
    pkill -P $$ 2>/dev/null || true

    exit $exit_code
}
trap cleanup SIGTERM SIGINT SIGPIPE EXIT

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VAULT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
FILTER="$SCRIPT_DIR/stream-filter.jq"

# Arguments
WORKER_NAME="${1:?Usage: $0 <worker-name> [--model <model>] [--max-turns <n>] [prompt]}"
shift

# Defaults
MAX_TURNS=50
MODEL=""
CUSTOM_PROMPT=""
LOG_NAME=""

# Parse options
while [[ $# -gt 0 ]]; do
    case "$1" in
        --model)
            MODEL="$2"
            shift 2
            ;;
        --max-turns)
            MAX_TURNS="$2"
            shift 2
            ;;
        --log-name)
            LOG_NAME="$2"
            shift 2
            ;;
        [0-9]*)
            # Legacy: bare number is max-turns
            MAX_TURNS="$1"
            shift
            ;;
        *)
            # Everything else is the prompt
            CUSTOM_PROMPT="$1"
            shift
            break
            ;;
    esac
done

# If there are remaining args, append to prompt
if [[ $# -gt 0 ]]; then
    CUSTOM_PROMPT="$CUSTOM_PROMPT $*"
fi

# Paths (absolute)
WORKER_DIR="$VAULT_ROOT/.claude/workers/$WORKER_NAME"
MCP_CONFIG="$WORKER_DIR/.mcp.json"
SETTINGS="$WORKER_DIR/settings.json"
LOG_DIR="$VAULT_ROOT/.claude/workers/.shared/logs"
# Use custom log name if provided (as-is), otherwise use worker name with date+PID
if [[ -n "$LOG_NAME" ]]; then
    LOG_BASENAME="${LOG_NAME}"
else
    LOG_BASENAME="${WORKER_NAME}-$(date +%Y-%m-%d)-$$"
fi
STREAM_LOG="$LOG_DIR/${LOG_BASENAME}.jsonl"
USER_LOG="$LOG_DIR/${LOG_BASENAME}.txt"

# Validate paths
if [[ ! -f "$MCP_CONFIG" ]]; then
    echo "❌ MCP config not found: $MCP_CONFIG" >&2
    exit 1
fi

if [[ ! -f "$SETTINGS" ]]; then
    echo "❌ Settings not found: $SETTINGS" >&2
    exit 1
fi

if [[ ! -f "$FILTER" ]]; then
    echo "❌ jq filter not found: $FILTER" >&2
    exit 1
fi

# Check for CLAUDE.md (worker instructions)
CLAUDE_MD="$WORKER_DIR/CLAUDE.md"
HAS_CLAUDE_MD=false
[[ -f "$CLAUDE_MD" ]] && HAS_CLAUDE_MD=true

# Build prompt and system prompt args
# CWD stays at vault root - CLAUDE.md is loaded via --append-system-prompt
SYSTEM_PROMPT_ARG=""
if [[ "$HAS_CLAUDE_MD" == true ]]; then
    SYSTEM_PROMPT_ARG="--append-system-prompt"
    SYSTEM_PROMPT_CONTENT="$(cat "$CLAUDE_MD")"
fi

if [[ -n "$CUSTOM_PROMPT" ]]; then
    PROMPT="$CUSTOM_PROMPT"
    PROMPT_SOURCE="task prompt"
    [[ "$HAS_CLAUDE_MD" == true ]] && PROMPT_SOURCE="task prompt + CLAUDE.md"
elif [[ "$HAS_CLAUDE_MD" == true ]]; then
    # No custom prompt but CLAUDE.md exists - worker defines its own task
    PROMPT="Execute your task as defined in your instructions."
    PROMPT_SOURCE="CLAUDE.md only"
else
    echo "❌ No prompt provided and no CLAUDE.md found in: $WORKER_DIR" >&2
    echo "   Either provide a prompt as argument or create CLAUDE.md" >&2
    exit 1
fi

# Prepare log directory
mkdir -p "$LOG_DIR"

# Build model argument - pass through directly, claude CLI resolves aliases
MODEL_ARG=""
if [[ -n "$MODEL" ]]; then
    MODEL_ARG="--model $MODEL"
fi

# Run worker
echo "🚀 Starting worker: $WORKER_NAME" | tee -a "$USER_LOG" 
echo "   Prompt: $PROMPT_SOURCE" | tee -a "$USER_LOG"
echo "   Max turns: $MAX_TURNS" | tee -a "$USER_LOG"
[[ -n "$MODEL" ]] && echo "   Model: $MODEL" | tee -a "$USER_LOG"
echo "   MCP config: $MCP_CONFIG" | tee -a "$USER_LOG"
echo "   User-Log: $USER_LOG" | tee -a "$USER_LOG"
echo "   Stream-Log: $STREAM_LOG" | tee -a "$USER_LOG"
echo ""

# Run the pipeline with explicit error handling
# - pipefail ensures we catch claude failures
# - jq errors are logged but don't abort the stream capture
# - CWD stays at vault root for consistent relative paths
{
    claude -p "$PROMPT" \
        --mcp-config "$MCP_CONFIG" \
        --settings "$SETTINGS" \
        --dangerously-skip-permissions \
        --output-format stream-json \
        --verbose \
        --max-turns "$MAX_TURNS" \
        $MODEL_ARG \
        ${SYSTEM_PROMPT_ARG:+"$SYSTEM_PROMPT_ARG" "$SYSTEM_PROMPT_CONTENT"} 2>&1 | \
        tee -a "$STREAM_LOG" | \
        jq -rf "$FILTER" 2>>"$USER_LOG" | \
        tee -a "$USER_LOG"
} || {
    exit_code=$?
    echo "" | tee -a "$USER_LOG"
    echo "⚠️  Pipeline exited with code: $exit_code" | tee -a "$USER_LOG"
    # Check for jq errors
    if [[ -s "$USER_LOG.jq-errors" ]]; then
        echo "   jq errors:" | tee -a "$USER_LOG"
        cat "$USER_LOG.jq-errors" | tee -a "$USER_LOG"
    fi
}

# Extract and output final result
RESULT_FILTER="$SCRIPT_DIR/extract-result.jq"
if [[ -f "$RESULT_FILTER" ]] && [[ -f "$STREAM_LOG" ]]; then
    # Extract final assistant text
    FINAL_RESULT=$(jq -rsf "$RESULT_FILTER" "$STREAM_LOG" 2>/dev/null)
    if [[ -n "$FINAL_RESULT" ]]; then
        # Output with marker (both stdout and log)
        echo "" | tee -a "$USER_LOG"
        echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" | tee -a "$USER_LOG"
        echo "📤 RESULT:" | tee -a "$USER_LOG"
        echo "$FINAL_RESULT" | tee -a "$USER_LOG"
    else
        echo "" >> "$USER_LOG"
        echo "(No text result found)" >> "$USER_LOG"
    fi
fi

# Summary (to log only, not stdout)
echo "" >> "$USER_LOG"
echo "📁 Logs: $STREAM_LOG" >> "$USER_LOG"
