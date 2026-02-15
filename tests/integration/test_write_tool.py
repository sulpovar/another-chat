#!/usr/bin/env python3
"""
Test the write_to_file tool logic.
"""

from pathlib import Path
import tempfile
import os

def write_to_file_impl(file_path: str, content: str) -> str:
    """
    Write content to a file. Creates the file if it doesn't exist, overwrites if it does.
    """
    try:
        path = Path(file_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        file_size = path.stat().st_size
        return f"Successfully wrote {file_size} bytes to {file_path}"
    except PermissionError:
        return f"Error: Permission denied to write to {file_path}"
    except Exception as e:
        return f"Error writing to file: {str(e)}"

def test_write_to_file():
    """Test the write_to_file tool."""
    print("Testing write_to_file tool...")
    print()

    # Test 1: Write to a simple file
    print("Test 1: Write to a simple file")
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = os.path.join(tmpdir, "test.txt")
        result = write_to_file_impl(test_file, "Hello, World!")
        print(f"Result: {result}")

        # Verify file was created and has correct content
        if Path(test_file).exists():
            with open(test_file, 'r') as f:
                content = f.read()
            if content == "Hello, World!":
                print("✅ PASSED: File created with correct content")
            else:
                print(f"❌ FAILED: Content mismatch. Expected 'Hello, World!', got '{content}'")
        else:
            print("❌ FAILED: File was not created")
    print()

    # Test 2: Write with nested directories
    print("Test 2: Write with nested directory creation")
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = os.path.join(tmpdir, "subdir", "nested", "test.txt")
        result = write_to_file_impl(test_file, "Nested content")
        print(f"Result: {result}")

        if Path(test_file).exists():
            with open(test_file, 'r') as f:
                content = f.read()
            if content == "Nested content":
                print("✅ PASSED: Nested directories created and file written")
            else:
                print("❌ FAILED: Content mismatch")
        else:
            print("❌ FAILED: File was not created in nested directory")
    print()

    # Test 3: Overwrite existing file
    print("Test 3: Overwrite existing file")
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = os.path.join(tmpdir, "overwrite.txt")

        # Write first time
        write_to_file_impl(test_file, "Original content")

        # Overwrite
        result = write_to_file_impl(test_file, "New content")
        print(f"Result: {result}")

        with open(test_file, 'r') as f:
            content = f.read()

        if content == "New content":
            print("✅ PASSED: File overwritten successfully")
        else:
            print(f"❌ FAILED: Expected 'New content', got '{content}'")
    print()

    # Test 4: Multi-line content
    print("Test 4: Multi-line content")
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = os.path.join(tmpdir, "multiline.txt")
        multiline = """Line 1
Line 2
Line 3"""
        result = write_to_file_impl(test_file, multiline)
        print(f"Result: {result}")

        with open(test_file, 'r') as f:
            content = f.read()

        if content == multiline:
            print("✅ PASSED: Multi-line content written correctly")
        else:
            print("❌ FAILED: Multi-line content mismatch")
    print()

    print("All tests completed!")

if __name__ == "__main__":
    test_write_to_file()
