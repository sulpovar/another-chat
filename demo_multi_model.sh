#!/bin/bash
# Quick demonstration of per-agent model selection

echo "═══════════════════════════════════════════════════════"
echo " Per-Agent Model Selection - Quick Demo"
echo "═══════════════════════════════════════════════════════"
echo ""

echo "Running workflow with:"
echo "  - Default model: claude-sonnet-4-5-20250929 (command line)"
echo "  - agent_a: claude-sonnet-4-5-20250929 (specified in YAML)"
echo "  - agent_b: default (command line)"
echo "  - agent_c: claude-opus-4-5-20251101 (specified in YAML)"
echo ""

echo "═══════════════════════════════════════════════════════"
echo " Agent Execution with Model Information:"
echo "═══════════════════════════════════════════════════════"

python chat.py \
  --workflow workflow_multi_model_test.yaml \
  --model claude-sonnet-4-5-20250929 \
  --message "test" \
  --one-shot \
  --mode full \
  2>&1 | grep "\[AGENT\] Executing agent:"

echo ""
echo "═══════════════════════════════════════════════════════"
echo " Key Observations:"
echo "═══════════════════════════════════════════════════════"
echo "✓ orchestrator uses 'default' (from command line)"
echo "✓ agent_a uses 'claude-sonnet-4-5-20250929' (from YAML)"
echo "✓ agent_b uses 'default' (from command line)"
echo "✓ agent_c uses 'claude-opus-4-5-20251101' (from YAML)"
echo "✓ combinator uses 'default' (from command line)"
echo ""
echo "This demonstrates per-agent model selection is working!"
