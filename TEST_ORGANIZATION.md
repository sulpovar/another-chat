# Test Organization

## Summary of Changes

Reorganized all individual test scripts into the `tests/` directory for better organization and maintainability.

## Test Directory Structure

```
tests/
├── __init__.py
├── unit/
│   ├── __init__.py
│   ├── test_workflow_unit.py
│   └── test_copilot_integration.py
└── integration/
    ├── __init__.py
    ├── test_args.py                         [MOVED]
    ├── test_file_ref_simple.py              [MOVED]
    ├── test_file_references.py              [MOVED]
    ├── test_fresh_flags.py                  [MOVED]
    ├── test_hello_world_integration.py
    ├── test_multi_model_integration.py
    ├── test_workflow_chat_history.py        [MOVED]
    ├── test_workflow_state.py               [MOVED]
    └── test_write_tool.py                   [MOVED]
```

## Moved Test Scripts

The following 7 test scripts were moved from the root directory to `tests/integration/`:

1. **test_args.py** - Command line argument validation
2. **test_file_ref_simple.py** - Simple file reference tests
3. **test_file_references.py** - Full file reference integration
4. **test_fresh_flags.py** - Tests for `--fresh-history` and `--fresh-state` flags
5. **test_workflow_chat_history.py** - Workflow chat history integration
6. **test_workflow_state.py** - Workflow state persistence
7. **test_write_tool.py** - Write tool functionality

## Test Types

### UnitTest Modules

These are standard Python unittest modules that can be imported:

- `tests.unit.test_workflow_unit`
- `tests.unit.test_copilot_integration`
- `tests.integration.test_multi_model_integration`
- `tests.integration.test_hello_world_integration`

Run with unittest framework through `run_all_tests.py`.

### Standalone Test Scripts

These are executable Python scripts with `main()` functions:

- `tests/integration/test_args.py`
- `tests/integration/test_file_ref_simple.py`
- `tests/integration/test_file_references.py`
- `tests/integration/test_fresh_flags.py`
- `tests/integration/test_workflow_chat_history.py`
- `tests/integration/test_workflow_state.py`
- `tests/integration/test_write_tool.py`

Run as subprocess scripts through `run_all_tests.py`.

## Running Tests

### Run All Tests

```bash
python run_all_tests.py
```

This runs:
- All unittest modules (4 modules)
- All standalone test scripts (7 scripts)
- Provides comprehensive summary

### Run Individual Tests

**UnitTest modules:**
```bash
python -m pytest tests/unit/test_workflow_unit.py
python -m pytest tests/unit/test_copilot_integration.py
```

**Standalone scripts:**
```bash
python tests/integration/test_args.py
python tests/integration/test_fresh_flags.py
python tests/integration/test_workflow_chat_history.py
```

### Run by Category

**Unit tests only:**
```bash
python -m pytest tests/unit/
```

**Integration tests only:**
```bash
python -m pytest tests/integration/test_*.py  # unittest modules only
# or
for script in tests/integration/test_*.py; do python "$script"; done  # all scripts
```

## Updated Master Test Runner

`run_all_tests.py` now handles both types of tests:

### New Features

1. **Runs unittest modules** - Standard unittest discovery and execution
2. **Runs standalone scripts** - Executes scripts via subprocess
3. **Comprehensive reporting** - Separates unittest and standalone results
4. **Combined metrics** - Shows overall pass/fail across all tests

### Sample Output

```
======================================================================
  WORKFLOW TEST SUITE - COMPLETE
======================================================================

Running all unit and integration tests...

[... test execution output ...]

======================================================================
  OVERALL TEST SUMMARY
======================================================================

UnitTest Modules:
  test_workflow_unit:
    Status: ✓ PASS
    Tests:  15
    Passed: 15

  test_copilot_integration:
    Status: ✓ PASS
    Tests:  7
    Passed: 7

Standalone Test Scripts:
  test_args:
    Status: ✓ PASS

  test_fresh_flags:
    Status: ✓ PASS

  test_workflow_chat_history:
    Status: ✓ PASS

----------------------------------------------------------------------
UnitTest Modules:      4 modules, 22 tests
  Passed:              22
  Failed:              0
  Errors:              0

Standalone Scripts:    7 scripts
  Passed:              7
  Failed:              0

Combined Total:        29
  Passed:              29
  Failed:              0
  Success Rate:        100%
======================================================================

✅ ALL TESTS PASSED!

The workflow system is fully functional:
  ✓ 4 unittest modules passed
  ✓ 7 standalone test scripts passed
  ✓ All integration tests passed
```

## Benefits

### Organization
- ✅ All tests in one place (`tests/` directory)
- ✅ Clear separation of unit vs integration tests
- ✅ Easier to find and maintain tests

### Maintainability
- ✅ Consistent test structure
- ✅ No test scripts cluttering root directory
- ✅ Easy to add new tests in appropriate category

### Execution
- ✅ Single command to run all tests: `python run_all_tests.py`
- ✅ Supports both unittest and standalone scripts
- ✅ Comprehensive reporting across all test types

### CI/CD Ready
- ✅ Standard test directory structure
- ✅ Easy integration with pytest, unittest, or custom runners
- ✅ Clear pass/fail indicators

## Migration Notes

### Old Structure (Before)
```
project/
├── chat.py
├── test_args.py                    ← Root directory (messy)
├── test_fresh_flags.py             ← Root directory (messy)
├── test_workflow_state.py          ← Root directory (messy)
└── ...
```

### New Structure (After)
```
project/
├── chat.py
├── tests/
│   ├── integration/
│   │   ├── test_args.py            ← Organized
│   │   ├── test_fresh_flags.py     ← Organized
│   │   └── test_workflow_state.py  ← Organized
│   └── unit/
│       └── test_workflow_unit.py   ← Organized
└── run_all_tests.py                ← Updated
```

## For Developers

### Adding New Tests

**For unittest modules:**
1. Create test in `tests/unit/` or `tests/integration/`
2. Use standard unittest class structure
3. Add to `unittest_modules` list in `run_all_tests.py`

**For standalone scripts:**
1. Create script in `tests/integration/`
2. Include `main()` function
3. Add to `standalone_scripts` list in `run_all_tests.py`

### Test Naming Convention

- Prefix all tests with `test_`
- Use descriptive names: `test_feature_name.py`
- Group related tests by prefix: `test_workflow_*.py`

## Summary

✅ **7 test scripts moved** to `tests/integration/`
✅ **run_all_tests.py updated** to run both unittest modules and standalone scripts
✅ **Better organization** - all tests in `tests/` directory
✅ **Comprehensive reporting** - unified test results across all types
✅ **CI/CD ready** - standard test structure
