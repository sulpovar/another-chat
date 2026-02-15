#!/usr/bin/env python3
"""
Test script to demonstrate workflow state persistence.
"""

import subprocess
import os
import json
import sys

def run_workflow_chat(message):
    """Run a single workflow chat command."""
    cmd = [
        "python", "chat.py",
        "--workflow", "workflow_echo_simple.yaml",
        "--message", message,
        "--one-shot",
        "--no-banner"
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout

def check_state_file():
    """Check if state file exists and show its contents."""
    state_file = ".workflow_state.json"
    if os.path.exists(state_file):
        with open(state_file, 'r') as f:
            state = json.load(f)
        return state
    return None

def main():
    state_file = ".workflow_state.json"

    # Clean up any existing state
    if os.path.exists(state_file):
        os.remove(state_file)
        print("✓ Cleaned up previous state file\n")

    print("=" * 80)
    print("WORKFLOW STATE PERSISTENCE TEST")
    print("=" * 80)
    print()

    # First run
    print("RUN 1: First message")
    print("-" * 80)
    output1 = run_workflow_chat("Hello, I am Igor")
    print(output1)

    # Check state after first run
    state1 = check_state_file()
    if state1:
        msg_count1 = len(state1.get("messages", []))
        print(f"✓ State saved: {msg_count1} messages in state file\n")
    else:
        print("✗ ERROR: State file not created!\n")
        sys.exit(1)

    # Second run
    print("RUN 2: Second message (should see previous context)")
    print("-" * 80)
    output2 = run_workflow_chat("What did I say my name was?")
    print(output2)

    # Check state after second run
    state2 = check_state_file()
    if state2:
        msg_count2 = len(state2.get("messages", []))
        print(f"✓ State updated: {msg_count2} messages in state file\n")

        if msg_count2 > msg_count1:
            print(f"✓ SUCCESS: Messages accumulated ({msg_count1} → {msg_count2})")
        else:
            print(f"✗ WARNING: Message count didn't increase as expected")
    else:
        print("✗ ERROR: State file disappeared!\n")
        sys.exit(1)

    # Show final state
    print()
    print("=" * 80)
    print("FINAL STATE FILE CONTENTS")
    print("=" * 80)
    print(json.dumps(state2, indent=2))
    print()

    print("✓ Test completed successfully!")
    print(f"State file: {state_file}")
    print("Run with --workflow-state-file to specify a custom state file path")

if __name__ == "__main__":
    main()
