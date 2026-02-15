#!/usr/bin/env python3
"""
Simple standalone test for file reference pattern matching.
"""

import re
from pathlib import Path

def process_file_references(text, base_path):
    """Test implementation of file reference processing."""
    pattern = r'\{\{file:([^}]+)\}\}'

    def replace_file_ref(match):
        file_path = match.group(1).strip()
        full_path = base_path / file_path

        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except FileNotFoundError:
            raise FileNotFoundError(f"Referenced file not found: {full_path}")

    return re.sub(pattern, replace_file_ref, text)

# Test cases
print("Testing file reference pattern matching...")
print()

# Test 1: Simple file reference
test1 = "System prompt: {{file:prompts/planner_system.txt}}"
print("Test 1: Simple file reference")
print(f"Input: {test1}")
try:
    result1 = process_file_references(test1, Path("."))
    if "{{file:" not in result1 and len(result1) > 100:
        print("✅ PASSED: File loaded successfully")
        print(f"Preview: {result1[:100]}...")
    else:
        print("❌ FAILED: File not loaded properly")
except Exception as e:
    print(f"❌ FAILED: {e}")
print()

# Test 2: Mixed content
test2 = """You are an agent.

Guidelines:
{{file:prompts/code_guidelines.txt}}

End with COMPLETE."""
print("Test 2: Mixed inline and file content")
print("Input: [multiline string with file reference]")
try:
    result2 = process_file_references(test2, Path("."))
    if "{{file:" not in result2 and "Follow these coding guidelines" in result2:
        print("✅ PASSED: File embedded in mixed content")
        print(f"Result length: {len(result2)} chars")
    else:
        print("❌ FAILED: File not properly embedded")
except Exception as e:
    print(f"❌ FAILED: {e}")
print()

# Test 3: Multiple file references
test3 = "Part 1: {{file:prompts/planner_system.txt}}\n\nPart 2: {{file:prompts/executor_system.txt}}"
print("Test 3: Multiple file references")
print("Input: [string with 2 file references]")
try:
    result3 = process_file_references(test3, Path("."))
    if "{{file:" not in result3 and "planning agent" in result3.lower() and "execution agent" in result3.lower():
        print("✅ PASSED: Multiple files loaded")
        print(f"Result length: {len(result3)} chars")
    else:
        print("❌ FAILED: Not all files loaded")
except Exception as e:
    print(f"❌ FAILED: {e}")
print()

# Test 4: Non-existent file
test4 = "{{file:does_not_exist.txt}}"
print("Test 4: Non-existent file (should fail)")
print(f"Input: {test4}")
try:
    result4 = process_file_references(test4, Path("."))
    print("❌ FAILED: Should have raised FileNotFoundError")
except FileNotFoundError:
    print("✅ PASSED: Correctly raised FileNotFoundError")
except Exception as e:
    print(f"❌ FAILED with unexpected error: {e}")
print()

print("All tests completed!")
