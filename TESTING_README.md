# Workflow Testing Guide

This document describes the complete test suite for the workflow system.

## Test Structure

The test suite consists of three types of tests organized into separate directories:

```
tests/
├── __init__.py
├── unit/
│   ├── __init__.py
│   ├── test_workflow_unit.py
│   └── test_copilot_integration.py
└── integration/
    ├── __init__.py
    ├── test_multi_model_integration.py
    └── test_hello_world_integration.py
```

### 1. Unit Tests (`tests/unit/test_workflow_unit.py`)
Fast-running tests that verify core functionality without running full workflows.

**Tests:**
- State reducer functions (6 tests)
- Workflow loader initialization (2 tests)
- Routing condition evaluation (4 tests)
- Workflow configuration loading (3 tests)
- Empty input handling (1 test)

**Total:** 15 tests
**Run time:** ~3 seconds

### 1b. Copilot Integration Tests (`tests/unit/test_copilot_integration.py`)
Fast-running tests that verify GitHub Copilot integration configuration.

**Tests:**
- Model name detection and normalization (2 tests)
- GitHub Copilot initialization (2 tests)
- Mixed model configuration (1 test)
- Temperature configuration (1 test)
- Error handling for missing package (1 test)

**Total:** 7 tests
**Run time:** ~27 seconds

### 2. Multi-Model Integration Tests (`tests/integration/test_multi_model_integration.py`)
End-to-end tests verifying per-agent model selection.

**Tests:**
- Orchestrator uses default model
- Agent A uses Sonnet model (from YAML)
- Agent B uses default model
- Agent C uses Opus model (from YAML)
- Combinator uses default model
- Workflow completes successfully
- All agents execute in correct order

**Total:** 7 tests
**Run time:** ~140 seconds

### 3. Hello World Integration Tests (`tests/integration/test_hello_world_integration.py`)
End-to-end tests verifying input validation and workflow processing.

**Positive Tests (Valid Inputs):**
- test_single_word_john
- test_single_word_alice
- test_single_word_bob
- test_single_word_charlie
- test_single_word_eve

**Negative Tests (Invalid Inputs):**
- test_multi_word_john_doe
- test_multi_word_alice_wonderland
- test_multi_word_bob_the_builder
- test_name_with_spaces

**Total:** 9 tests (+ 1 skipped for empty string)
**Run time:** ~180 seconds

## Test Summary

**Total Test Count:** 38 tests across all suites
- Unit tests: 22 tests (workflow + copilot)
- Integration tests: 16 tests (multi-model + hello world)

## Running Tests

### Run All Tests
Run the complete test suite (unit + integration):
```bash
python run_all_tests.py
```

### Run Individual Test Suites

#### Unit Tests Only
```bash
python tests/unit/test_workflow_unit.py
# or
python -m tests.unit.test_workflow_unit
```

#### Multi-Model Integration Tests Only
```bash
python tests/integration/test_multi_model_integration.py
# or
python -m tests.integration.test_multi_model_integration
```

#### Hello World Integration Tests Only
```bash
python tests/integration/test_hello_world_integration.py
# or
python -m tests.integration.test_hello_world_integration
```

### Run Specific Test Cases
```bash
# Run a specific test class
python -m unittest tests.unit.test_workflow_unit.TestStateReducers

# Run a specific test method
python -m unittest tests.unit.test_workflow_unit.TestStateReducers.test_update_current_agent

# Run all unit tests with verbose output
python -m unittest tests.unit.test_workflow_unit -v

# Run all integration tests
python -m unittest discover tests/integration -v
```

## Legacy Shell Scripts

The original bash test scripts are still available for backwards compatibility:

```bash
# Multi-model workflow test
bash test_multi_model_workflow.sh

# Hello world workflow test
bash test_hello_world_workflow.sh
```

**Note:** The Python unittest versions are preferred as they provide:
- Better error reporting
- Standardized test format
- Easier CI/CD integration
- More detailed assertions

## Test Requirements

### Python Dependencies
- Python 3.8+
- `unittest` (built-in)
- `subprocess` (built-in)
- `re` (built-in)

### Workflow Dependencies
- langchain
- langchain-community
- langchain-core
- langchain-litellm
- litellm
- python-dotenv
- pyyaml
- langgraph

Install with:
```bash
pip install -r requirements.txt
```

## Expected Results

All test suites should pass with 100% success rate:

```
OVERALL TEST SUMMARY
======================================================================

test_workflow_unit:
  Status: ✓ PASS
  Tests:  15
  Passed: 15

test_multi_model_integration:
  Status: ✓ PASS
  Tests:  7
  Passed: 7

test_hello_world_integration:
  Status: ✓ PASS
  Tests:  9
  Passed: 9

----------------------------------------------------------------------
Total Tests Run:    31
Total Passed:       31
Total Failed:       0
Total Errors:       0
Success Rate:       100%
======================================================================

✅ ALL TESTS PASSED!
```

## Continuous Integration

To integrate with CI/CD pipelines:

```yaml
# Example GitHub Actions workflow
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python run_all_tests.py
```

## Test Coverage

### Core Functionality
- ✅ State management (reducers)
- ✅ Workflow loading from YAML
- ✅ Routing conditions
- ✅ Per-agent model selection
- ✅ Conditional edges
- ✅ Empty input handling

### Integration Testing
- ✅ Multi-model workflow execution
- ✅ Model selection verification
- ✅ Workflow completion
- ✅ Input validation
- ✅ Error handling
- ✅ Agent execution order

## Troubleshooting

### Tests Timing Out
If integration tests timeout, increase the `TIMEOUT` value:
```python
# In test file
TIMEOUT = 300  # Increase from default 180
```

### API Rate Limits
If you hit API rate limits, run tests with delays:
```bash
# Run tests one at a time with delays
for test in test_*.py; do
    python "$test"
    sleep 10
done
```

### Empty String Test
The empty string test is skipped because Anthropic's API rejects empty message content. This is expected behavior and not a bug.

## Adding New Tests

### Adding Unit Tests
Create a new file in `tests/unit/` or add to `test_workflow_unit.py`:
```python
# tests/unit/test_new_feature.py
import unittest

class TestNewFeature(unittest.TestCase):
    def test_something(self):
        # Your test here
        self.assertEqual(expected, actual)
```

### Adding Integration Tests
Create a new file in `tests/integration/` or add to existing test file:
```python
# tests/integration/test_new_workflow.py
import unittest

class TestNewWorkflow(unittest.TestCase):
    def test_new_feature(self):
        output = self.run_workflow("test input")
        self.assertIn("expected output", output)
```

Don't forget to add new test modules to `run_all_tests.py` in the modules list.

## Test Best Practices

1. **Keep tests independent** - Each test should run in isolation
2. **Use descriptive names** - Test names should describe what they test
3. **Test both success and failure** - Cover positive and negative cases
4. **Use assertions effectively** - Provide clear failure messages
5. **Keep tests fast** - Unit tests should run in seconds
6. **Document edge cases** - Add comments for non-obvious behavior

## Support

For issues or questions about the test suite:
1. Check test output for specific failure details
2. Review test code for expected behavior
3. Verify all dependencies are installed
4. Check that workflows files are present and valid

## Version History

- **v1.0** - Initial unittest conversion
  - Converted bash scripts to Python unittest
  - Added unit tests for core functionality
  - Created master test runner
  - Added comprehensive documentation
