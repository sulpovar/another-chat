#!/bin/bash
# Test script for multi-model workflow
# Verifies that different agents can use different models

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

WORKFLOW="workflow_multi_model_test.yaml"
DEFAULT_MODEL="claude-opus-4-5-20251101"
TIMEOUT=60

echo -e "${BLUE}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Multi-Model Workflow Test Suite                   ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════╝${NC}"
echo ""

echo -e "${CYAN}Test Configuration:${NC}"
echo -e "  Workflow: ${WORKFLOW}"
echo -e "  Default Model: ${DEFAULT_MODEL}"
echo -e "  Expected Models:"
echo -e "    - orchestrator: default (${DEFAULT_MODEL})"
echo -e "    - agent_a: claude-sonnet-4-5-20250929"
echo -e "    - agent_b: default (${DEFAULT_MODEL})"
echo -e "    - agent_c: claude-opus-4-5-20251101"
echo -e "    - combinator: default (${DEFAULT_MODEL})"
echo ""

echo -e "${YELLOW}━━━ Running Multi-Model Workflow ━━━${NC}"
echo ""

# Run the workflow and capture full output
FULL_OUTPUT=$(timeout $TIMEOUT python chat.py \
    --mode full \
    --model "$DEFAULT_MODEL" \
    --no-banner \
    --one-shot \
    --workflow "$WORKFLOW" \
    --message "test" \
    2>&1)

# Extract model usage information
echo -e "${CYAN}Model Usage:${NC}"
echo "$FULL_OUTPUT" | grep -E "\[AGENT\] Executing agent:.*model:" | while read line; do
    echo "  $line"
done
echo ""

# Check if each agent used the correct model
echo -e "${YELLOW}━━━ Verification ━━━${NC}"
echo ""

PASSED=0
FAILED=0

# Test 1: Orchestrator uses default model
echo -n "Test 1: Orchestrator uses default model... "
if echo "$FULL_OUTPUT" | grep -q "Executing agent: orchestrator (model: default)"; then
    echo -e "${GREEN}✓ PASSED${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ FAILED${NC}"
    FAILED=$((FAILED + 1))
fi

# Test 2: Agent A uses Sonnet model (specified in YAML)
echo -n "Test 2: Agent A uses Sonnet model... "
if echo "$FULL_OUTPUT" | grep -q "Executing agent: agent_a (model: claude-sonnet-4-5-20250929)"; then
    echo -e "${GREEN}✓ PASSED${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ FAILED${NC}"
    FAILED=$((FAILED + 1))
fi

# Test 3: Agent B uses default model
echo -n "Test 3: Agent B uses default model... "
if echo "$FULL_OUTPUT" | grep -q "Executing agent: agent_b (model: default)"; then
    echo -e "${GREEN}✓ PASSED${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ FAILED${NC}"
    FAILED=$((FAILED + 1))
fi

# Test 4: Agent C uses Opus model (specified in YAML)
echo -n "Test 4: Agent C uses Opus model... "
if echo "$FULL_OUTPUT" | grep -q "Executing agent: agent_c (model: claude-opus-4-5-20251101)"; then
    echo -e "${GREEN}✓ PASSED${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ FAILED${NC}"
    FAILED=$((FAILED + 1))
fi

# Test 5: Combinator uses default model
echo -n "Test 5: Combinator uses default model... "
if echo "$FULL_OUTPUT" | grep -q "Executing agent: combinator (model: default)"; then
    echo -e "${GREEN}✓ PASSED${NC}"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ FAILED${NC}"
    FAILED=$((FAILED + 1))
fi

# Test 6: Workflow completes successfully
echo -n "Test 6: Workflow completes successfully... "
FINAL_OUTPUT=$(echo "$FULL_OUTPUT" | grep -E "^(All agents|Multi-model|completed|finished)" | tail -1)
if [ -n "$FINAL_OUTPUT" ]; then
    echo -e "${GREEN}✓ PASSED${NC}"
    echo "  Output: $FINAL_OUTPUT"
    PASSED=$((PASSED + 1))
else
    echo -e "${RED}✗ FAILED${NC}"
    FAILED=$((FAILED + 1))
fi

echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}TEST SUMMARY${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
TOTAL=$((PASSED + FAILED))
echo -e "Total Tests:  ${TOTAL}"
echo -e "${GREEN}Passed:       ${PASSED}${NC}"
echo -e "${RED}Failed:       ${FAILED}${NC}"

if [ $TOTAL -gt 0 ]; then
    SUCCESS_RATE=$((PASSED * 100 / TOTAL))
    echo -e "Success Rate: ${SUCCESS_RATE}%"
    echo ""

    if [ $FAILED -eq 0 ]; then
        echo -e "${GREEN}🎉 All tests passed! Multi-model support is working correctly.${NC}"
        exit 0
    else
        echo -e "${RED}⚠️  Some tests failed${NC}"
        exit 1
    fi
else
    echo -e "${RED}No tests were run${NC}"
    exit 1
fi
