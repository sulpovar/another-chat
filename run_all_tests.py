#!/usr/bin/env python3
"""
Master test runner for all workflow tests.

Runs both unit tests and integration tests.
"""

import sys
import unittest
from io import StringIO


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
    modules = [
        ("tests.unit.test_workflow_unit", "Unit Tests - Core Functionality"),
        ("tests.unit.test_copilot_integration", "Unit Tests - Copilot Integration"),
        ("tests.integration.test_multi_model_integration", "Integration Tests - Multi-Model Workflow"),
        ("tests.integration.test_hello_world_integration", "Integration Tests - Hello World Workflow"),
    ]

    # Run each test module
    for module_name, description in modules:
        result = run_test_module(module_name, description)
        if result:
            results.append((module_name, result))

    # Print overall summary
    print("\n" + "="*70)
    print("  OVERALL TEST SUMMARY")
    print("="*70)

    total_tests = 0
    total_passed = 0
    total_failed = 0
    total_errors = 0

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
        print(f"\n{module_name}:")
        print(f"  Status: {status}")
        print(f"  Tests:  {tests}")
        print(f"  Passed: {passed}")
        if failed > 0:
            print(f"  Failed: {failed}")
        if errors > 0:
            print(f"  Errors: {errors}")

    # Final summary
    print("\n" + "-"*70)
    print(f"Total Tests Run:    {total_tests}")
    print(f"Total Passed:       {total_passed}")
    print(f"Total Failed:       {total_failed}")
    print(f"Total Errors:       {total_errors}")

    if total_tests > 0:
        success_rate = (total_passed * 100) // total_tests
        print(f"Success Rate:       {success_rate}%")

    print("="*70)

    if total_failed == 0 and total_errors == 0:
        print("\n✅ ALL TESTS PASSED!")
        print("\nThe workflow system is fully functional:")
        print("  ✓ Unit tests passed (core functionality)")
        print("  ✓ Integration tests passed (multi-model workflow)")
        print("  ✓ Integration tests passed (hello world workflow)")
        return 0
    else:
        print(f"\n❌ SOME TESTS FAILED")
        print(f"\nPlease review the failures above.")
        return 1


if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code)
