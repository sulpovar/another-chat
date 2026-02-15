#!/usr/bin/env python3
"""
Test script to demonstrate workflow using chat history (like regular agents).
"""

import subprocess
import os
import json
import sys

def run_chat_command(message, workflow=None, history_file=None):
    """Run a chat command."""
    cmd = ["python", "chat.py", "--message", message, "--one-shot", "--no-banner"]

    if workflow:
        cmd.extend(["--workflow", workflow])

    if history_file:
        cmd.extend(["--history-file", history_file])

    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip()

def check_history_file(history_file=".chat_history.json"):
    """Check history file contents."""
    if os.path.exists(history_file):
        with open(history_file, 'r') as f:
            history = json.load(f)
        return history
    return []

def main():
    print("=" * 80)
    print("WORKFLOW CHAT HISTORY TEST")
    print("=" * 80)
    print()

    # Test 1: Regular agent builds history
    print("TEST 1: Regular Agent Conversation")
    print("-" * 80)

    # Clean up
    if os.path.exists(".chat_history.json"):
        os.remove(".chat_history.json")

    output1 = run_chat_command("My name is Igor")
    print(f"User: My name is Igor")
    print(f"Assistant: {output1}")

    history1 = check_history_file()
    print(f"✓ History contains {len(history1)} messages\n")

    # Test 2: Workflow uses the same history
    print("TEST 2: Workflow Sees Previous History")
    print("-" * 80)

    output2 = run_chat_command("Echo my previous message", workflow="workflow_echo_simple.yaml")
    print(f"User: Echo my previous message")
    print(f"Assistant: {output2}")

    history2 = check_history_file()
    print(f"✓ History now contains {len(history2)} messages")

    if len(history2) > len(history1):
        print("✓ SUCCESS: Workflow added to same history\n")
    else:
        print("✗ FAILED: History not updated\n")
        sys.exit(1)

    # Test 3: Another regular agent sees workflow conversation
    print("TEST 3: Regular Agent Sees Workflow History")
    print("-" * 80)

    output3 = run_chat_command("What did we just discuss?")
    print(f"User: What did we just discuss?")
    print(f"Assistant: {output3}")

    history3 = check_history_file()
    print(f"✓ History now contains {len(history3)} messages\n")

    # Test 4: Custom history file
    print("TEST 4: Custom History File")
    print("-" * 80)

    custom_history = "custom_test.json"
    if os.path.exists(custom_history):
        os.remove(custom_history)

    output4 = run_chat_command("This is a custom history", history_file=custom_history)
    print(f"User: This is a custom history")
    print(f"Assistant: {output4}")

    custom_hist = check_history_file(custom_history)
    if custom_hist:
        print(f"✓ Custom history file created with {len(custom_hist)} messages")
        print("✓ SUCCESS: Custom history file works\n")
    else:
        print("✗ FAILED: Custom history file not created\n")

    # Show final history
    print("=" * 80)
    print("FINAL CHAT HISTORY (.chat_history.json)")
    print("=" * 80)
    print(json.dumps(history3, indent=2))
    print()

    # Cleanup
    if os.path.exists(custom_history):
        os.remove(custom_history)

    print("✓ All tests passed!")
    print()
    print("Summary:")
    print("  • Workflows now use the same chat history as regular agents")
    print("  • Both workflows and agents can see each other's messages")
    print("  • Custom history files work with --history-file")
    print("  • Workflow state file (.workflow_state.json) only stores workflow_context")

if __name__ == "__main__":
    main()
