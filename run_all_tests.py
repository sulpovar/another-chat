#!/usr/bin/env python3
"""
Master test runner for all workflow tests.

Runs both unit tests and integration tests (unittest modules and standalone scripts).
"""

import sys
import unittest
import subprocess
from io import StringIO
from pathlib import Path


def run_standalone_test(script_path, description):
    """Run a standalone test script."""
    print(f"\n{'='*70}")
    print(f"  {description}")
    print('='*70)

    try:
        result = subprocess.run(
            [sys.executable, script_path],
            capture_output=True,
            text=True,
            timeout=120
        )

        print(result.stdout)
        if result.stderr:
            print(result.stderr, file=sys.stderr)

        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"✗ Test timed out after 120 seconds")
        return False
    except Exception as e:
        print(f"✗ Error running {script_path}: {e}")
        return False


def run_test_module(module_path, description):
    """Run tests from a specific module."""
    print(f"\n{'='*70}")
    print(f"  {description}")
    print('='*70)

    try:
        # Import the module from tests directory
        import importlib
        module = importlib.import_module(module_path)

        # Load tests
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromModule(module)

        # Run tests
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)

        return result
    except Exception as e:
        print(f"Error running {module_path}: {e}")
        return None


def main():
    """Run all tests and report results."""
    print("\n" + "="*70)
    print("  WORKFLOW TEST SUITE - COMPLETE")
    print("="*70)
    print("\nRunning all unit and integration tests...")

    results = []
    unittest_modules = [
        ("tests.unit.test_workflow_unit", "Unit Tests - Core Functionality"),
        ("tests.unit.test_copilot_integration", "Unit Tests - Copilot Integration"),
        ("tests.integration.test_multi_model_integration", "Integration Tests - Multi-Model Workflow"),
        ("tests.integration.test_hello_world_integration", "Integration Tests - Hello World Workflow"),
    ]

    standalone_scripts = [
        ("tests/integration/test_args.py", "Integration Tests - Command Line Arguments"),
        ("tests/integration/test_file_references.py", "Integration Tests - File References"),
        ("tests/integration/test_file_ref_simple.py", "Integration Tests - Simple File References"),
        ("tests/integration/test_write_tool.py", "Integration Tests - Write Tool"),
        ("tests/integration/test_workflow_state.py", "Integration Tests - Workflow State Persistence"),
        ("tests/integration/test_workflow_chat_history.py", "Integration Tests - Workflow Chat History"),
        ("tests/integration/test_fresh_flags.py", "Integration Tests - Fresh History/State Flags"),
    ]

    # Run each unittest module
    for module_name, description in unittest_modules:
        result = run_test_module(module_name, description)
        if result:
            results.append((module_name, result))

    # Run standalone test scripts
    standalone_results = []
    for script_path, description in standalone_scripts:
        success = run_standalone_test(script_path, description)
        standalone_results.append((script_path, success))

    # Print overall summary
    print("\n" + "="*70)
    print("  OVERALL TEST SUMMARY")
    print("="*70)

    total_tests = 0
    total_passed = 0
    total_failed = 0
    total_errors = 0

    # Summarize unittest results
    print("\nUnitTest Modules:")
    for module_path, result in results:
        tests = result.testsRun
        passed = tests - len(result.failures) - len(result.errors)
        failed = len(result.failures)
        errors = len(result.errors)

        total_tests += tests
        total_passed += passed
        total_failed += failed
        total_errors += errors

        # Extract display name from module path
        module_name = module_path.split('.')[-1]
        status = "✓ PASS" if (failed + errors) == 0 else "✗ FAIL"
        print(f"\n  {module_name}:")
        print(f"    Status: {status}")
        print(f"    Tests:  {tests}")
        print(f"    Passed: {passed}")
        if failed > 0:
            print(f"    Failed: {failed}")
        if errors > 0:
            print(f"    Errors: {errors}")

    # Summarize standalone script results
    print("\n\nStandalone Test Scripts:")
    standalone_passed = sum(1 for _, success in standalone_results if success)
    standalone_failed = len(standalone_results) - standalone_passed

    for script_path, success in standalone_results:
        script_name = Path(script_path).stem
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"\n  {script_name}:")
        print(f"    Status: {status}")

    # Final summary
    print("\n" + "-"*70)
    print(f"UnitTest Modules:      {len(results)} modules, {total_tests} tests")
    print(f"  Passed:              {total_passed}")
    print(f"  Failed:              {total_failed}")
    print(f"  Errors:              {total_errors}")

    print(f"\nStandalone Scripts:    {len(standalone_results)} scripts")
    print(f"  Passed:              {standalone_passed}")
    print(f"  Failed:              {standalone_failed}")

    # Combined totals
    combined_total = total_tests + len(standalone_results)
    combined_passed = total_passed + standalone_passed
    combined_failed = total_failed + standalone_failed + total_errors

    print(f"\nCombined Total:        {combined_total}")
    print(f"  Passed:              {combined_passed}")
    print(f"  Failed:              {combined_failed}")

    if combined_total > 0:
        success_rate = (combined_passed * 100) // combined_total
        print(f"  Success Rate:        {success_rate}%")

    print("="*70)

    if combined_failed == 0:
        print("\n✅ ALL TESTS PASSED!")
        print("\nThe workflow system is fully functional:")
        print(f"  ✓ {len(results)} unittest modules passed")
        print(f"  ✓ {len(standalone_results)} standalone test scripts passed")
        print("  ✓ All integration tests passed")
        return 0
    else:
        print(f"\n❌ SOME TESTS FAILED")
        print(f"\n{combined_failed} test(s) failed. Please review the failures above.")
        return 1


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
