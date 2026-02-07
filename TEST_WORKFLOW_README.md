# Hello World Workflow - Automated Testing

## Overview

This automated test suite validates the Hello World workflow with comprehensive test coverage including both positive and negative test cases.

## Test Script

**File:** `test_hello_world_workflow.sh`

### Features

- ✅ **Automated Testing**: Runs 10 test cases automatically
- ✅ **Positive Tests**: 5 valid single-word names
- ✅ **Negative Tests**: 5 invalid multi-word inputs
- ✅ **Color-Coded Output**: Easy to read results
- ✅ **Success Metrics**: Pass/fail counts and success rate
- ✅ **Exit Codes**: Returns 0 on success, 1 on failure

## Running the Tests

### Full Test Suite

```bash
./test_hello_world_workflow.sh
```

This runs all 10 tests:
- 5 positive tests (valid single-word names)
- 5 negative tests (invalid inputs that should be rejected)

### Expected Output

```
╔═══════════════════════════════════════════════════╗
║  Hello World Workflow - Automated Test Suite     ║
╚═══════════════════════════════════════════════════╝

━━━ POSITIVE TEST CASES (Valid Inputs) ━━━

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Test #1: Single word name: john
  Input: 'john'
  Expected: hello world and john
  Output: 'SUCCESS! Result: hello world and john'
✓ PASSED

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Test #2: Single word name: alice
  Input: 'alice'
  Expected: hello world and alice
  Output: 'SUCCESS! Result: hello world and alice'
✓ PASSED

... (more tests)

━━━ NEGATIVE TEST CASES (Invalid Inputs) ━━━

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Test #6: Multi-word input: john doe
  Input: 'john doe'
  Expected: ERROR|FAILED
  Output: 'ERROR: Please provide a single word name only.'
✓ PASSED - Correctly rejected invalid input

... (more tests)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
TEST SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total Tests:  10
Passed:       10
Failed:       0
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Success Rate: 100%

🎉 All tests passed!
```

## Test Cases

### Positive Tests (Valid Inputs)

| Test | Input | Expected Output |
|------|-------|----------------|
| 1 | `john` | `SUCCESS! Result: hello world and john` |
| 2 | `alice` | `SUCCESS! Result: hello world and alice` |
| 3 | `bob` | `SUCCESS! Result: hello world and bob` |
| 4 | `charlie` | `SUCCESS! Result: hello world and charlie` |
| 5 | `eve` | `SUCCESS! Result: hello world and eve` |

### Negative Tests (Invalid Inputs)

| Test | Input | Expected Behavior |
|------|-------|------------------|
| 6 | `john doe` | Should reject (multi-word) |
| 7 | `alice wonderland` | Should reject (multi-word) |
| 8 | `bob the builder` | Should reject (multi-word) |
| 9 | (empty string) | Should reject (empty) |
| 10 | `  test  ` | Should reject (has spaces) |

## Workflow Validation

The workflow validates:

1. **Input Format**: Must be a single word
2. **Combination**: Produces `hello world and [name]`
3. **Order**: Correct sequence of words
4. **Strictness**: No extra words allowed
5. **Variations**: Allows minor spacing/punctuation/case differences

## Configuration

Edit these variables in the script to customize:

```bash
MODEL="claude-sonnet-4-5-20250929"  # LLM model to use
WORKFLOW="workflow_test_hello_world.yaml"  # Workflow file
TIMEOUT=30  # Timeout per test (seconds)
```

## Integration

### CI/CD Pipeline

```yaml
# Example GitHub Actions
- name: Test Workflow
  run: |
    chmod +x test_hello_world_workflow.sh
    ./test_hello_world_workflow.sh
```

### Exit Codes

- `0`: All tests passed
- `1`: One or more tests failed

## Quick Demo

For a quick 2-test demonstration:

```bash
# Test with two names
for name in alice bob; do
  python chat.py --workflow workflow_test_hello_world.yaml \
    --message "$name" --one-shot --no-banner \
    --model claude-sonnet-4-5-20250929 2>/dev/null | grep SUCCESS
done
```

## Troubleshooting

### Tests Taking Too Long

Increase the timeout:
```bash
TIMEOUT=60 ./test_hello_world_workflow.sh
```

### Missing Dependencies

Ensure all requirements are installed:
```bash
pip install -r requirements.txt
```

### Workflow Not Found

Make sure you're in the correct directory:
```bash
cd /Users/igor/20260129-another-chat
./test_hello_world_workflow.sh
```

## Files

- `test_hello_world_workflow.sh` - Main test script
- `workflow_test_hello_world.yaml` - Workflow definition
- `chat.py` - Chat application
- `workflow_loader.py` - Workflow loader

## Manual Testing

To test manually:

```bash
# Valid input
python chat.py --workflow workflow_test_hello_world.yaml \
  --message "yourname" --one-shot --no-banner \
  --model claude-sonnet-4-5-20250929 2>/dev/null

# Invalid input (should error)
python chat.py --workflow workflow_test_hello_world.yaml \
  --message "first last" --one-shot --no-banner \
  --model claude-sonnet-4-5-20250929 2>/dev/null
```

## Success Criteria

A successful test run should show:
- ✅ All 5 positive tests pass with correct output
- ✅ All 5 negative tests correctly reject invalid input
- ✅ 100% success rate
- ✅ Exit code 0
