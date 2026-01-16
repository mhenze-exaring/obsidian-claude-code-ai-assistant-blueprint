# Claude Code Stream-JSON Filter
# Transforms verbose stream-json output into readable terminal output
#
# Usage:
#   claude -p "..." --output-format stream-json --verbose 2>&1 | jq -rf stream-filter.jq
#
# Event Types:
#   - system: Session initialization (shows MCP servers, model)
#   - assistant: Model responses (text, tool_use)
#   - result: Final summary (duration, cost, turns)

if .type == "system" then
  "🚀 Session: \(.session_id[0:8])...\n   MCP: \(.mcp_servers | map(.name) | join(", "))\n   Model: \(.model)\n"

elif .type == "assistant" then
  (.message.content // [])[] |
  if .type == "text" then
    "\n💬 " + .text + "\n"
  elif .type == "tool_use" then
    "🔧 " + .name + (if .input then " → " + (.input | tostring | .[0:80]) else "" end)
  elif .type == "tool_result" then
    "   ↳ " + (.content | tostring | .[0:100]) + "..."
  else empty
  end

elif .type == "result" then
  "\n──────────────────────────────────────────────────\n✅ Completed in \(.duration_ms)ms (\(.num_turns) turns)\n💰 Cost: $\(.total_cost_usd | . * 100 | floor / 100)\n"

else empty
end
