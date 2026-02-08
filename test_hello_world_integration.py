#!/usr/bin/env python3
"""
Integration tests for Hello World workflow.

Tests end-to-end functionality including:
- Input validation
- Name processing
- Error handling
"""

import unittest
import subprocess
import sys


class TestHelloWorldWorkflow(unittest.TestCase):
    """Integration tests for Hello World workflow."""

    MODEL = "claude-sonnet-4-5-20250929"
    WORKFLOW = "workflow_test_hello_world.yaml"
    TIMEOUT = 180

    def run_workflow(self, message):
        """Helper to run the workflow with given message."""
        cmd = [
            "python", "chat.py",
            "--mode", "full",
            "--model", self.MODEL,
            "--no-banner",
            "--one-shot",
            "--workflow", self.WORKFLOW,
            "--message", message
        ]

        try:
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=self.TIMEOUT
            )
            return result.stdout
        except subprocess.TimeoutExpired:
            self.fail(f"Workflow timed out after {self.TIMEOUT}s for input: {repr(message)}")

    def get_final_output(self, full_output):
        """Extract the final output line from workflow output."""
        lines = [line.strip() for line in full_output.strip().split('\n') if line.strip()]
        if not lines:
            return ""

        # Look for SUCCESS, ERROR, or FAILED lines
        for line in reversed(lines):
            if any(keyword in line for keyword in ["SUCCESS", "ERROR", "FAILED"]):
                return line

        # Return last non-empty line
        return lines[-1] if lines else ""


class TestPositiveCases(TestHelloWorldWorkflow):
    """Test cases for valid single-word inputs."""

    def test_single_word_john(self):
        """Test single word name: john."""
        output = self.run_workflow("john")
        final = self.get_final_output(output)
        self.assertIn("hello world and john", final.lower(),
                     f"Expected 'hello world and john', got: {final}")
        self.assertIn("SUCCESS", final,
                     f"Expected SUCCESS status, got: {final}")

    def test_single_word_alice(self):
        """Test single word name: alice."""
        output = self.run_workflow("alice")
        final = self.get_final_output(output)
        self.assertIn("hello world and alice", final.lower(),
                     f"Expected 'hello world and alice', got: {final}")
        self.assertIn("SUCCESS", final,
                     f"Expected SUCCESS status, got: {final}")

    def test_single_word_bob(self):
        """Test single word name: bob."""
        output = self.run_workflow("bob")
        final = self.get_final_output(output)
        self.assertIn("hello world and bob", final.lower(),
                     f"Expected 'hello world and bob', got: {final}")
        self.assertIn("SUCCESS", final,
                     f"Expected SUCCESS status, got: {final}")

    def test_single_word_charlie(self):
        """Test single word name: charlie."""
        output = self.run_workflow("charlie")
        final = self.get_final_output(output)
        self.assertIn("hello world and charlie", final.lower(),
                     f"Expected 'hello world and charlie', got: {final}")
        self.assertIn("SUCCESS", final,
                     f"Expected SUCCESS status, got: {final}")

    def test_single_word_eve(self):
        """Test single word name: eve."""
        output = self.run_workflow("eve")
        final = self.get_final_output(output)
        self.assertIn("hello world and eve", final.lower(),
                     f"Expected 'hello world and eve', got: {final}")
        self.assertIn("SUCCESS", final,
                     f"Expected SUCCESS status, got: {final}")


class TestNegativeCases(TestHelloWorldWorkflow):
    """Test cases for invalid inputs that should be rejected."""

    def test_multi_word_john_doe(self):
        """Test multi-word input: john doe (should be rejected)."""
        output = self.run_workflow("john doe")
        final = self.get_final_output(output)
        self.assertIn("ERROR", final,
                     f"Expected ERROR for multi-word input, got: {final}")
        self.assertIn("single word", final.lower(),
                     f"Error message should mention 'single word', got: {final}")

    def test_multi_word_alice_wonderland(self):
        """Test multi-word input: alice wonderland (should be rejected)."""
        output = self.run_workflow("alice wonderland")
        final = self.get_final_output(output)
        self.assertIn("ERROR", final,
                     f"Expected ERROR for multi-word input, got: {final}")

    def test_multi_word_bob_the_builder(self):
        """Test multi-word input: bob the builder (should be rejected)."""
        output = self.run_workflow("bob the builder")
        final = self.get_final_output(output)
        self.assertIn("ERROR", final,
                     f"Expected ERROR for multi-word input, got: {final}")

    def test_name_with_spaces(self):
        """Test name with leading/trailing spaces: ' test ' (should be rejected)."""
        output = self.run_workflow(" test ")
        final = self.get_final_output(output)
        self.assertIn("ERROR", final,
                     f"Expected ERROR for input with spaces, got: {final}")


class TestHelloWorldWorkflowSuite(unittest.TestCase):
    """Test suite setup and summary."""

    @classmethod
    def setUpClass(cls):
        """Set up test suite."""
        print("\n" + "="*60)
        print("  Hello World Workflow Integration Test Suite")
        print("="*60)
        print(f"\nTest Configuration:")
        print(f"  Model: {TestHelloWorldWorkflow.MODEL}")
        print(f"  Workflow: {TestHelloWorldWorkflow.WORKFLOW}")
        print(f"  Timeout: {TestHelloWorldWorkflow.TIMEOUT}s")
        print("\nNote: Empty string test skipped (API limitation)")
        print()


def run_tests():
    """Run all integration tests."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add setup suite first
    suite.addTests(loader.loadTestsFromTestCase(TestHelloWorldWorkflowSuite))

    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestPositiveCases))
    suite.addTests(loader.loadTestsFromTestCase(TestNegativeCases))

    # Run with verbose output
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    total = result.testsRun
    passed = total - len(result.failures) - len(result.errors)
    failed = len(result.failures) + len(result.errors)
    skipped = 1  # Empty string test

    print(f"Total Tests:  {total + skipped}")
    print(f"Passed:       {passed}")
    print(f"Failed:       {failed}")
    print(f"Skipped:      {skipped} (empty string - API limitation)")

    if failed == 0:
        print(f"Success Rate: 100% (of runnable tests)")
        print("\n🎉 All tests passed!")
    else:
        print(f"Success Rate: {passed * 100 // total}%")

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
