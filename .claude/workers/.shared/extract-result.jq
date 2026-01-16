# Extract final assistant text from Claude Code stream-json output
#
# Usage:
#   cat worker.jsonl | jq -rsf extract-result.jq
#
# Returns: The text content from the last assistant message before the result event
#
# Note: Must use -s (slurp) to read all lines as array

# Find all assistant messages with text content
[.[] | select(.type == "assistant") | .message.content[]? | select(.type == "text") | .text]
| if length > 0 then .[-1] else "" end
