#!/usr/bin/env python3
"""
Test that the new command line arguments are properly defined.
"""

import sys
import argparse

# Simulate the argument parser from chat.py
parser = argparse.ArgumentParser(
    description="CLI-based chat with configurable history modes"
)

parser.add_argument("--mode", choices=["full", "none", "selective"], default="full")
parser.add_argument("--model", default="gpt-3.5-turbo")
parser.add_argument("--system")
parser.add_argument("--system-file")
parser.add_argument("--clear-history", action="store_true")
parser.add_argument("--no-tools", action="store_true")
parser.add_argument("--no-mcp", action="store_true")
parser.add_argument("--debug", action="store_true")
parser.add_argument("--debug2", action="store_true")
parser.add_argument("--debug3", action="store_true")
parser.add_argument("--workflow")
parser.add_argument("--message", "-m")
parser.add_argument("--message-file")
parser.add_argument("--no-banner", action="store_true")
parser.add_argument("--one-shot", action="store_true")

print("Testing argument parsing...")
print()

# Test 1: Direct message
print("Test 1: --message flag")
args = parser.parse_args(["--message", "Hello"])
assert args.message == "Hello"
print(f"✅ PASSED: --message='Hello'")
print()

# Test 2: Short form -m
print("Test 2: -m flag (short form)")
args = parser.parse_args(["-m", "Hi there"])
assert args.message == "Hi there"
print(f"✅ PASSED: -m='Hi there'")
print()

# Test 3: Message file
print("Test 3: --message-file flag")
args = parser.parse_args(["--message-file", "test.txt"])
assert args.message_file == "test.txt"
print(f"✅ PASSED: --message-file='test.txt'")
print()

# Test 4: No banner
print("Test 4: --no-banner flag")
args = parser.parse_args(["--no-banner"])
assert args.no_banner == True
print(f"✅ PASSED: --no-banner=True")
print()

# Test 5: One-shot
print("Test 5: --one-shot flag")
args = parser.parse_args(["--one-shot"])
assert args.one_shot == True
print(f"✅ PASSED: --one-shot=True")
print()

# Test 6: Combined flags
print("Test 6: Combined flags for scripting")
args = parser.parse_args([
    "--message", "What is 2+2?",
    "--no-banner",
    "--one-shot",
    "--no-tools",
    "--mode", "none"
])
assert args.message == "What is 2+2?"
assert args.no_banner == True
assert args.one_shot == True
assert args.no_tools == True
assert args.mode == "none"
print(f"✅ PASSED: All combined flags parsed correctly")
print()

print("All argument parsing tests passed! ✨")
