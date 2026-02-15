#!/usr/bin/env python3
"""
Simple test script to verify file reference functionality in workflow loader.
"""

import json
import yaml
from pathlib import Path
from workflow_loader import WorkflowLoader

def test_file_references():
    """Test that file references are properly resolved."""

    # Create a simple test configuration
    config = {
        "workflow": {
            "name": "Test Workflow",
            "entry_point": "agent1"
        },
        "agents": [
            {
                "name": "agent1",
                "role": "Test Agent",
                "system_prompt": "{{file:prompts/planner_system.txt}}",
                "tools": []
            }
        ],
        "edges": [
            {"from": "agent1", "to": "END"}
        ]
    }

    # Create a mock LLM (we won't actually use it)
    class MockLLM:
        def __init__(self):
            pass

    # Test the file reference processing
    loader = WorkflowLoader(MockLLM(), [])

    try:
        # Process file references
        base_path = Path(".")
        processed_config = loader._process_file_references(config, base_path)

        # Check if file reference was replaced
        agent_prompt = processed_config["agents"][0]["system_prompt"]

        if "{{file:" in agent_prompt:
            print("❌ FAILED: File reference was not replaced")
            print(f"   Prompt still contains: {agent_prompt[:100]}...")
            return False

        if "planning agent" in agent_prompt.lower():
            print("✅ PASSED: File reference was successfully replaced")
            print(f"   Prompt preview: {agent_prompt[:100]}...")
            return True
        else:
            print("⚠️  WARNING: File reference replaced but content unexpected")
            print(f"   Prompt preview: {agent_prompt[:100]}...")
            return False

    except FileNotFoundError as e:
        print(f"❌ FAILED: {e}")
        return False
    except Exception as e:
        print(f"❌ FAILED with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Testing file reference functionality...\n")
    success = test_file_references()
    print("\nTest completed:", "SUCCESS" if success else "FAILURE")
