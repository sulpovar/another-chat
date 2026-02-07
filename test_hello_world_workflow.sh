#!/bin/bash
# Automated test script for Hello World workflow
# Tests both valid single-word names and invalid multi-word inputs

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Test configuration
MODEL="claude-sonnet-4-5-20250929"
WORKFLOW="workflow_test_hello_world.yaml"
TIMEOUT=180

# Counters
PASSED=0
FAILED=0
TOTAL=0

# Function to run a test case
run_test() {
    local test_name="$1"
    local input="$2"
    local expected_pattern="$3"
    local should_succeed="$4"  # "true" or "false"

    TOTAL=$((TOTAL + 1))
    echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
    echo -e "${YELLOW}Test #${TOTAL}: ${test_name}${NC}"
    echo -e "  Input: '${input}'"
    echo -e "  Expected: ${expected_pattern}"

    # Run the workflow and capture output
    FULL_OUTPUT=$(timeout $TIMEOUT python chat.py \
        --mode full \
        --model "$MODEL" \
        --no-banner \
        --one-shot \
        --workflow "$WORKFLOW" \
        --message "$input" \
        2>/dev/null)

    # Extract the final result line (SUCCESS, ERROR, or FAILED)
    OUTPUT=$(echo "$FULL_OUTPUT" | grep -E "^(SUCCESS|ERROR|FAILED)" | tail -1)

    # If no match found, try getting lines with the keywords
    if [ -z "$OUTPUT" ]; then
        OUTPUT=$(echo "$FULL_OUTPUT" | grep -iE "success|error|failed" | tail -1)
    fi

    # If still no match, get the last non-empty line
    if [ -z "$OUTPUT" ]; then
        OUTPUT=$(echo "$FULL_OUTPUT" | grep -v "^\s*$" | tail -1)
    fi

    echo -e "  Output: '${OUTPUT}'"

    # Check the result
    if [ "$should_succeed" = "true" ]; then
        # For valid inputs, check if output matches expected pattern
        if echo "$OUTPUT" | grep -q "$expected_pattern"; then
            echo -e "${GREEN}✓ PASSED${NC}"
            PASSED=$((PASSED + 1))
        else
            echo -e "${RED}✗ FAILED${NC} - Output doesn't match expected pattern"
            FAILED=$((FAILED + 1))
        fi
    else
        # For invalid inputs, check if error or validation message appears
        if echo "$OUTPUT" | grep -qi "error\|invalid\|failed\|terminated"; then
            echo -e "${GREEN}✓ PASSED${NC} - Correctly rejected invalid input"
            PASSED=$((PASSED + 1))
        else
            # If it didn't error, it's a failure (should have rejected the input)
            echo -e "${RED}✗ FAILED${NC} - Should have rejected invalid input"
            FAILED=$((FAILED + 1))
        fi
    fi
    echo ""
}

# Print header
echo -e "${BLUE}╔═══════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  Hello World Workflow - Automated Test Suite     ║${NC}"
echo -e "${BLUE}╚═══════════════════════════════════════════════════╝${NC}"
echo ""

# Positive test cases - valid single-word names
echo -e "${GREEN}━━━ POSITIVE TEST CASES (Valid Inputs) ━━━${NC}"
echo ""

run_test "Single word name: john" \
    "john" \
    "hello world and john" \
    "true"

run_test "Single word name: alice" \
    "alice" \
    "hello world and alice" \
    "true"

run_test "Single word name: bob" \
    "bob" \
    "hello world and bob" \
    "true"

run_test "Single word name: charlie" \
    "charlie" \
    "hello world and charlie" \
    "true"

run_test "Single word name: eve" \
    "eve" \
    "hello world and eve" \
    "true"

# Negative test cases - invalid inputs
echo -e "${RED}━━━ NEGATIVE TEST CASES (Invalid Inputs) ━━━${NC}"
echo ""

run_test "Multi-word input: john doe" \
    "john doe" \
    "ERROR\|FAILED" \
    "false"

run_test "Multi-word input: alice wonderland" \
    "alice wonderland" \
    "ERROR\|FAILED" \
    "false"

run_test "Multi-word input: bob the builder" \
    "bob the builder" \
    "ERROR\|FAILED" \
    "false"

run_test "Name with spaces: ' test '" \
    " test " \
    "ERROR\|FAILED" \
    "false"

# Note: Skipping empty string test due to API limitation
# (Anthropic API doesn't accept empty messages)
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
TOTAL=$((TOTAL + 1))
echo -e "${YELLOW}Test #${TOTAL}: Empty string (skipped)${NC}"
echo -e "  Note: Anthropic API rejects empty message content"
echo -e "${YELLOW}⊘ SKIPPED${NC}"
echo ""

# Print summary
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}TEST SUMMARY${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "Total Tests:  ${TOTAL}"
echo -e "${GREEN}Passed:       ${PASSED}${NC}"
echo -e "${RED}Failed:       ${FAILED}${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"

# Calculate success rate
if [ $TOTAL -gt 0 ]; then
    SUCCESS_RATE=$((PASSED * 100 / TOTAL))
    echo -e "Success Rate: ${SUCCESS_RATE}%"
    echo ""

    if [ $FAILED -eq 0 ]; then
        echo -e "${GREEN}🎉 All tests passed!${NC}"
        exit 0
    else
        echo -e "${RED}⚠️  Some tests failed${NC}"
        exit 1
    fi
else
    echo -e "${RED}No tests were run${NC}"
    exit 1
fi
