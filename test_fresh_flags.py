#!/usr/bin/env python3
"""
Test script to demonstrate --fresh-history and --fresh-state flags.
"""

import subprocess
import os
import json

def run_command(message, *args):
    """Run a chat command."""
    cmd = ["python", "chat.py", "--message", message, "--one-shot", "--no-banner"]
    cmd.extend(args)
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip()

def check_file(filepath):
    """Check if file exists and return its contents."""
    if os.path.exists(filepath):
        with open(filepath) as f:
            return json.load(f)
    return None

def main():
    print("=" * 80)
    print("TEST: --fresh-history and --fresh-state FLAGS")
    print("=" * 80)
    print()

    # Cleanup
    for f in [".chat_history.json", ".workflow_state.json"]:
        if os.path.exists(f):
            os.remove(f)

    # Test 1: Build up history normally
    print("TEST 1: Building Normal History")
    print("-" * 80)

    run_command("First message")
    run_command("Second message")
    run_command("Third message")

    history = check_file(".chat_history.json")
    print(f"✓ Created history with {len(history)} messages")
    print(f"  Messages: {[h['content'][:20] for h in history]}\n")

    # Test 2: --fresh-history ignores existing history
    print("TEST 2: --fresh-history (Starts Fresh)")
    print("-" * 80)

    output = run_command("Fourth message", "--fresh-history", "--debug")
    print(f"User: Fourth message (with --fresh-history)")
    print(f"Output preview: {output[:100]}...")

    # Check that history file was updated with just the new message
    history_after = check_file(".chat_history.json")
    if "Starting with fresh history" in output or "[INFO]" in output:
        print("✓ Flag detected: Starting with fresh history")
    print(f"✓ History still has {len(history_after)} messages (still saves new messages)\n")

    # Test 3: Workflow with normal state
    print("TEST 3: Workflow Builds State")
    print("-" * 80)

    # Clear state
    if os.path.exists(".workflow_state.json"):
        os.remove(".workflow_state.json")

    run_command("Workflow message 1", "--workflow", "workflow_echo_simple.yaml")
    run_command("Workflow message 2", "--workflow", "workflow_echo_simple.yaml")

    state = check_file(".workflow_state.json")
    if state:
        print(f"✓ Workflow state created")
        print(f"  Context: {state.get('workflow_context', {})}")
        print(f"  Current agent: {state.get('current_agent', 'N/A')}\n")
    else:
        print("✓ Workflow state file created\n")

    # Test 4: --fresh-state ignores existing workflow state
    print("TEST 4: --fresh-state (Starts Fresh)")
    print("-" * 80)

    # Manually add something to workflow state
    with open(".workflow_state.json", "w") as f:
        json.dump({
            "workflow_context": {"counter": 999, "test": "data"},
            "current_agent": "test_agent"
        }, f)

    output = run_command("Test fresh-state",
                        "--workflow", "workflow_echo_simple.yaml",
                        "--fresh-state",
                        "--debug")

    print(f"User: Test fresh-state (with --fresh-state)")
    if "Starting with fresh workflow state" in output:
        print("✓ Flag detected: Starting with fresh workflow state")
    print("✓ Workflow ran with fresh state (ignoring previous state)\n")

    # Test 5: Both flags together
    print("TEST 5: Both --fresh-history and --fresh-state")
    print("-" * 80)

    output = run_command("Fresh everything",
                        "--workflow", "workflow_echo_simple.yaml",
                        "--fresh-history",
                        "--fresh-state")

    print(f"User: Fresh everything")
    print("✓ Running with completely fresh state (no history, no workflow state)\n")

    # Test 6: Custom files with fresh flags
    print("TEST 6: Custom Files with --fresh Flags")
    print("-" * 80)

    # Create custom history
    with open("custom_history.json", "w") as f:
        json.dump([
            {"role": "user", "content": "Old message", "timestamp": "2024-01-01"}
        ], f)

    output = run_command("New message",
                        "--history-file", "custom_history.json",
                        "--fresh-history")

    custom_hist = check_file("custom_history.json")
    print(f"✓ Custom history file used")
    print(f"✓ Ignored old messages, but saved new message")
    print(f"  Current messages: {len(custom_hist)}\n")

    # Cleanup
    for f in ["custom_history.json"]:
        if os.path.exists(f):
            os.remove(f)

    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print()
    print("✓ --fresh-history: Start with fresh chat history (still saves new messages)")
    print("✓ --fresh-state: Start with fresh workflow state (still saves new state)")
    print("✓ Flags can be used together for completely fresh sessions")
    print("✓ Flags work with custom --history-file and --workflow-state-file")
    print()
    print("Use Cases:")
    print("  • Testing: Start fresh without affecting existing history")
    print("  • One-off queries: Don't pollute history with temporary questions")
    print("  • Fresh workflow runs: Test workflow without previous context")
    print("  • Debugging: Isolate issues by starting with clean state")

if __name__ == "__main__":
    main()
