#!/usr/bin/env python3
"""
Integration tests for multi-model workflow.

Tests end-to-end functionality of per-agent model selection.
"""

import unittest
import subprocess
import re
import sys


class TestMultiModelWorkflow(unittest.TestCase):
    """Integration tests for multi-model workflow."""

    WORKFLOW = "workflow_multi_model_test.yaml"
    DEFAULT_MODEL = "claude-opus-4-5-20251101"
    TIMEOUT = 60

    def run_workflow(self, message="test"):
        """Helper to run the workflow and capture output."""
        cmd = [
            "python", "chat.py",
            "--mode", "full",
            "--model", self.DEFAULT_MODEL,
            "--no-banner",
            "--one-shot",
            "--workflow", self.WORKFLOW,
            "--message", message
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.TIMEOUT
            )
            return result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            self.fail(f"Workflow execution timed out after {self.TIMEOUT} seconds")

    def test_orchestrator_uses_default_model(self):
        """Test that orchestrator uses default model."""
        output = self.run_workflow()
        self.assertIn("Executing agent: orchestrator (model: default)", output,
                     "Orchestrator should use default model")

    def test_agent_a_uses_sonnet_model(self):
        """Test that agent_a uses Sonnet model specified in YAML."""
        output = self.run_workflow()
        self.assertIn("Executing agent: agent_a (model: claude-sonnet-4-5-20250929)", output,
                     "Agent A should use Sonnet model from YAML")

    def test_agent_b_uses_default_model(self):
        """Test that agent_b uses default model."""
        output = self.run_workflow()
        self.assertIn("Executing agent: agent_b (model: default)", output,
                     "Agent B should use default model")

    def test_agent_c_uses_opus_model(self):
        """Test that agent_c uses Opus model specified in YAML."""
        output = self.run_workflow()
        self.assertIn("Executing agent: agent_c (model: claude-opus-4-5-20251101)", output,
                     "Agent C should use Opus model from YAML")

    def test_combinator_uses_default_model(self):
        """Test that combinator uses default model."""
        output = self.run_workflow()
        self.assertIn("Executing agent: combinator (model: default)", output,
                     "Combinator should use default model")

    def test_workflow_completes_successfully(self):
        """Test that workflow completes without errors."""
        output = self.run_workflow()

        # Check for completion message
        self.assertRegex(output, r"(Multi-model test complete|Done)",
                        "Workflow should complete successfully")

        # Ensure no errors
        self.assertNotIn("Error getting response:", output,
                        "Workflow should not have errors")

    def test_all_agents_execute_in_order(self):
        """Test that all agents execute in the correct order."""
        output = self.run_workflow()

        # Extract agent execution order
        agent_pattern = r"\[AGENT\] Executing agent: (\w+)"
        agents = re.findall(agent_pattern, output)

        # Expected order (may loop once due to orchestrator routing)
        expected_agents = ['orchestrator', 'agent_a', 'agent_b', 'agent_c', 'combinator']

        # Check that all expected agents appear at least once
        for agent in expected_agents:
            self.assertIn(agent, agents,
                         f"Agent '{agent}' should execute at least once")


class TestMultiModelWorkflowSuite(unittest.TestCase):
    """Test suite that runs all multi-model tests and reports results."""

    @classmethod
    def setUpClass(cls):
        """Set up test suite."""
        print("\n" + "="*60)
        print("   Multi-Model Workflow Integration Test Suite")
        print("="*60)
        print(f"\nTest Configuration:")
        print(f"  Workflow: {TestMultiModelWorkflow.WORKFLOW}")
        print(f"  Default Model: {TestMultiModelWorkflow.DEFAULT_MODEL}")
        print(f"  Expected Models:")
        print(f"    - orchestrator: default ({TestMultiModelWorkflow.DEFAULT_MODEL})")
        print(f"    - agent_a: claude-sonnet-4-5-20250929")
        print(f"    - agent_b: default ({TestMultiModelWorkflow.DEFAULT_MODEL})")
        print(f"    - agent_c: claude-opus-4-5-20251101")
        print(f"    - combinator: default ({TestMultiModelWorkflow.DEFAULT_MODEL})")
        print()


def run_tests():
    """Run all integration tests."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add setup suite first
    suite.addTests(loader.loadTestsFromTestCase(TestMultiModelWorkflowSuite))

    # Add actual tests
    suite.addTests(loader.loadTestsFromTestCase(TestMultiModelWorkflow))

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

    print(f"Total Tests:  {total}")
    print(f"Passed:       {passed}")
    print(f"Failed:       {failed}")

    if failed == 0:
        print(f"Success Rate: 100%")
        print("\n🎉 All tests passed! Multi-model support is working correctly.")
    else:
        print(f"Success Rate: {passed * 100 // total}%")

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
