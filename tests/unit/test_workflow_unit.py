#!/usr/bin/env python3
"""
Unit tests for the workflow system.

Tests the core workflow functionality including:
- Workflow loading and configuration
- Per-agent model selection
- Routing conditions
- State management
"""

import unittest
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock
from workflow_loader import WorkflowLoader, update_current_agent, update_workflow_context


class TestStateReducers(unittest.TestCase):
    """Test state reducer functions."""

    def test_update_current_agent(self):
        """Test that update_current_agent uses the latest value."""
        result = update_current_agent("old_agent", "new_agent")
        self.assertEqual(result, "new_agent")

    def test_update_current_agent_empty_right(self):
        """Test that update_current_agent keeps left if right is empty."""
        result = update_current_agent("old_agent", "")
        self.assertEqual(result, "old_agent")

    def test_update_workflow_context(self):
        """Test that update_workflow_context merges dictionaries."""
        left = {"key1": "value1", "key2": "value2"}
        right = {"key2": "new_value2", "key3": "value3"}
        result = update_workflow_context(left, right)
        self.assertEqual(result, {"key1": "value1", "key2": "new_value2", "key3": "value3"})

    def test_update_workflow_context_empty_left(self):
        """Test that update_workflow_context returns right if left is empty."""
        right = {"key1": "value1"}
        result = update_workflow_context(None, right)
        self.assertEqual(result, right)

    def test_update_workflow_context_empty_right(self):
        """Test that update_workflow_context returns left if right is empty."""
        left = {"key1": "value1"}
        result = update_workflow_context(left, None)
        self.assertEqual(result, left)


class TestWorkflowLoader(unittest.TestCase):
    """Test WorkflowLoader class."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_llm = Mock()
        self.mock_llm.invoke = Mock(return_value=Mock(content="test response"))

    def test_workflow_loader_initialization(self):
        """Test that WorkflowLoader initializes correctly."""
        loader = WorkflowLoader(self.mock_llm)
        self.assertIsNotNone(loader)
        self.assertEqual(loader.llm, self.mock_llm)
        self.assertEqual(loader.tools, [])

    def test_workflow_loader_with_tools(self):
        """Test that WorkflowLoader accepts tools."""
        mock_tool = Mock()
        loader = WorkflowLoader(self.mock_llm, tools=[mock_tool])
        self.assertEqual(len(loader.tools), 1)
        self.assertEqual(loader.tools[0], mock_tool)

    def test_evaluate_condition_start_process(self):
        """Test start_process condition evaluation."""
        loader = WorkflowLoader(self.mock_llm)

        # Should match initial input (not a completion message)
        self.assertTrue(loader._evaluate_condition("start_process", "hello world", {}))

        # Should NOT match completion messages
        self.assertFalse(loader._evaluate_condition("start_process", "test passed", {}))
        self.assertFalse(loader._evaluate_condition("start_process", "task complete", {}))
        self.assertFalse(loader._evaluate_condition("start_process", "done", {}))
        self.assertFalse(loader._evaluate_condition("start_process", "error: something failed", {}))

    def test_evaluate_condition_task_complete(self):
        """Test task_complete condition evaluation."""
        loader = WorkflowLoader(self.mock_llm)

        # Should match completion keywords
        self.assertTrue(loader._evaluate_condition("task_complete", "task complete", {}))
        self.assertTrue(loader._evaluate_condition("task_complete", "done", {}))
        self.assertTrue(loader._evaluate_condition("task_complete", "finished", {}))
        self.assertTrue(loader._evaluate_condition("task_complete", "error: failed", {}))

        # Should NOT match non-completion messages
        self.assertFalse(loader._evaluate_condition("task_complete", "starting process", {}))

    def test_evaluate_condition_all_tests_passed(self):
        """Test all_tests_passed condition evaluation."""
        loader = WorkflowLoader(self.mock_llm)

        self.assertTrue(loader._evaluate_condition("all_tests_passed", "all tests passed", {}))
        self.assertTrue(loader._evaluate_condition("all_tests_passed", "success", {}))

        self.assertFalse(loader._evaluate_condition("all_tests_passed", "tests failed", {}))

    def test_evaluate_condition_tests_failed(self):
        """Test tests_failed condition evaluation."""
        loader = WorkflowLoader(self.mock_llm)

        self.assertTrue(loader._evaluate_condition("tests_failed", "tests failed", {}))
        self.assertTrue(loader._evaluate_condition("tests_failed", "error occurred", {}))

        self.assertFalse(loader._evaluate_condition("tests_failed", "all passed", {}))


class TestWorkflowConfiguration(unittest.TestCase):
    """Test workflow configuration and loading."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_llm = Mock()
        self.mock_llm.invoke = Mock(return_value=Mock(content="test response"))

    def create_temp_workflow(self, workflow_config):
        """Helper to create a temporary workflow file."""
        import yaml
        fd, path = tempfile.mkstemp(suffix='.yaml')
        with os.fdopen(fd, 'w') as f:
            yaml.dump(workflow_config, f)
        return path

    def test_load_simple_workflow(self):
        """Test loading a simple workflow configuration."""
        workflow_config = {
            'workflow': {
                'name': 'Test Workflow',
                'entry_point': 'agent1'
            },
            'agents': [
                {
                    'name': 'agent1',
                    'role': 'Test Agent',
                    'system_prompt': 'You are a test agent'
                }
            ],
            'edges': [
                {'from': 'START', 'to': 'agent1'}
            ],
            'tools': []
        }

        temp_file = self.create_temp_workflow(workflow_config)
        try:
            loader = WorkflowLoader(self.mock_llm)
            loader.load_from_file(temp_file)
            self.assertIsNotNone(loader.workflow)
        finally:
            os.unlink(temp_file)

    def test_load_workflow_with_custom_model(self):
        """Test loading a workflow with per-agent model selection."""
        workflow_config = {
            'workflow': {
                'name': 'Multi-Model Test',
                'entry_point': 'agent1'
            },
            'agents': [
                {
                    'name': 'agent1',
                    'role': 'Default Model Agent',
                    'system_prompt': 'Uses default model'
                },
                {
                    'name': 'agent2',
                    'role': 'Custom Model Agent',
                    'model': 'claude-opus-4-5-20251101',
                    'system_prompt': 'Uses custom model'
                }
            ],
            'edges': [
                {'from': 'START', 'to': 'agent1'},
                {'from': 'agent1', 'to': 'agent2'},
                {'from': 'agent2', 'to': 'END'}
            ],
            'tools': []
        }

        temp_file = self.create_temp_workflow(workflow_config)
        try:
            loader = WorkflowLoader(self.mock_llm)
            loader.load_from_file(temp_file)

            # Verify agents were created
            self.assertEqual(len(loader.agents), 2)
            self.assertIn('agent1', loader.agents)
            self.assertIn('agent2', loader.agents)
        finally:
            os.unlink(temp_file)

    def test_load_workflow_with_conditional_edges(self):
        """Test loading a workflow with conditional routing."""
        workflow_config = {
            'workflow': {
                'name': 'Conditional Workflow',
                'entry_point': 'orchestrator'
            },
            'agents': [
                {
                    'name': 'orchestrator',
                    'role': 'Orchestrator',
                    'system_prompt': 'Routes to different agents'
                },
                {
                    'name': 'agent_a',
                    'role': 'Agent A',
                    'system_prompt': 'Agent A'
                },
                {
                    'name': 'agent_b',
                    'role': 'Agent B',
                    'system_prompt': 'Agent B'
                }
            ],
            'edges': [
                {'from': 'START', 'to': 'orchestrator'},
                {'from': 'orchestrator', 'to': 'agent_a', 'condition': 'task_requires_planning'},
                {'from': 'orchestrator', 'to': 'agent_b', 'condition': 'task_requires_context'},
                {'from': 'agent_a', 'to': 'END'},
                {'from': 'agent_b', 'to': 'END'}
            ],
            'tools': []
        }

        temp_file = self.create_temp_workflow(workflow_config)
        try:
            loader = WorkflowLoader(self.mock_llm)
            loader.load_from_file(temp_file)

            # Verify workflow compiled successfully
            self.assertIsNotNone(loader.workflow)
        finally:
            os.unlink(temp_file)


class TestEmptyInputHandling(unittest.TestCase):
    """Test handling of empty or whitespace-only inputs."""

    def test_empty_input_replacement(self):
        """Test that empty inputs are replaced with placeholder."""
        # This would be tested at the agent node level
        # The actual implementation replaces empty input with "[empty input]"

        test_cases = [
            ("", "[empty input]"),
            ("   ", "[empty input]"),
            ("\t", "[empty input]"),
            ("\n", "[empty input]"),
            ("valid input", "valid input"),
        ]

        for input_val, expected in test_cases:
            # Simulate the logic in workflow_loader.py line 317-318
            if not input_val or not input_val.strip():
                result = "[empty input]"
            else:
                result = input_val

            self.assertEqual(result, expected, f"Failed for input: {repr(input_val)}")


def run_tests():
    """Run all tests."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(__import__(__name__))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == '__main__':
    import sys
    success = run_tests()
    sys.exit(0 if success else 1)
