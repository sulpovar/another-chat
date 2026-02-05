#!/usr/bin/env python3
"""
AI Coder Tools - Implementation of 21 tools for the AI Coder multi-agent workflow system.

These tools provide file operations, code analysis, testing, debugging, security scanning,
and more for autonomous code development workflows.
"""

import os
import re
import ast
import json
import time
import shutil
import subprocess
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from collections import Counter
from langchain.tools import tool


# ============================================================================
# FILE OPERATIONS TOOLS
# ============================================================================

@tool
def file_read(path: str, encoding: str = "utf-8", line_range: Optional[List[int]] = None, max_size_mb: int = 10) -> str:
    """
    Read the contents of a file.

    Args:
        path: Path to file to read
        encoding: File encoding (default: utf-8)
        line_range: Optional [start, end] line range to read
        max_size_mb: Maximum file size to read in MB (default: 10)

    Returns:
        JSON string with file contents and metadata
    """
    try:
        file_path = Path(path)

        if not file_path.exists():
            return json.dumps({
                "path": path,
                "success": False,
                "error": "File does not exist"
            })

        # Check file size
        size_bytes = file_path.stat().st_size
        if size_bytes > max_size_mb * 1024 * 1024:
            return json.dumps({
                "path": path,
                "success": False,
                "error": f"File too large ({size_bytes} bytes > {max_size_mb}MB limit)"
            })

        with open(file_path, 'r', encoding=encoding) as f:
            if line_range:
                lines = f.readlines()
                start, end = line_range
                content = ''.join(lines[start:end])
                total_lines = len(lines)
            else:
                content = f.read()
                total_lines = content.count('\n') + 1

        return json.dumps({
            "path": path,
            "success": True,
            "content": content,
            "lines": total_lines,
            "size_bytes": size_bytes,
            "encoding": encoding
        })

    except Exception as e:
        return json.dumps({
            "path": path,
            "success": False,
            "error": str(e)
        })


@tool
def file_write(path: str, content: str, mode: str = "overwrite", encoding: str = "utf-8", create_backup: bool = False) -> str:
    """
    Write content to a file.

    Args:
        path: Path to file
        content: Content to write
        mode: Write mode - "overwrite", "append", "insert" (default: overwrite)
        encoding: File encoding (default: utf-8)
        create_backup: Create backup before writing (default: False)

    Returns:
        JSON string with operation results
    """
    try:
        file_path = Path(path)
        previous_size = file_path.stat().st_size if file_path.exists() else 0

        # Create backup if requested
        backup_path = None
        if create_backup and file_path.exists():
            backup_path = f"{path}.bak"
            shutil.copy2(file_path, backup_path)

        # Create parent directories if needed
        file_path.parent.mkdir(parents=True, exist_ok=True)

        if mode == "overwrite":
            with open(file_path, 'w', encoding=encoding) as f:
                bytes_written = f.write(content)
        elif mode == "append":
            with open(file_path, 'a', encoding=encoding) as f:
                bytes_written = f.write(content)
        else:
            bytes_written = 0

        new_size = file_path.stat().st_size

        return json.dumps({
            "path": path,
            "success": True,
            "bytes_written": bytes_written,
            "mode": mode,
            "backup_created": backup_path,
            "previous_size": previous_size,
            "new_size": new_size
        })

    except Exception as e:
        # Restore backup if write failed
        if backup_path and Path(backup_path).exists():
            shutil.copy2(backup_path, file_path)

        return json.dumps({
            "path": path,
            "success": False,
            "error": str(e),
            "backup_restored": backup_path is not None
        })


@tool
def file_create(path: str, content: str, encoding: str = "utf-8", overwrite: bool = False, create_dirs: bool = True) -> str:
    """
    Create a new file with specified content.

    Args:
        path: Path where file should be created
        content: Content to write
        encoding: File encoding (default: utf-8)
        overwrite: Overwrite if exists (default: False)
        create_dirs: Create parent directories (default: True)

    Returns:
        JSON string with creation results
    """
    try:
        file_path = Path(path)

        if file_path.exists() and not overwrite:
            return json.dumps({
                "path": path,
                "success": False,
                "error": "File already exists and overwrite=False"
            })

        # Create parent directories
        created_dirs = []
        if create_dirs and not file_path.parent.exists():
            file_path.parent.mkdir(parents=True, exist_ok=True)
            created_dirs.append(str(file_path.parent))

        # Write file
        with open(file_path, 'w', encoding=encoding) as f:
            bytes_written = f.write(content)

        return json.dumps({
            "path": path,
            "success": True,
            "bytes_written": bytes_written,
            "created_directories": created_dirs,
            "message": "File created successfully"
        })

    except Exception as e:
        return json.dumps({
            "path": path,
            "success": False,
            "error": str(e)
        })


@tool
def file_list(path: str, recursive: bool = False, pattern: Optional[str] = None, include_hidden: bool = False, max_depth: Optional[int] = None) -> str:
    """
    List files in a directory with optional filtering.

    Args:
        path: Directory path to list
        recursive: Recurse into subdirectories (default: False)
        pattern: Glob pattern to filter files (e.g., "*.py")
        include_hidden: Include hidden files (default: False)
        max_depth: Maximum recursion depth

    Returns:
        JSON string with file listing
    """
    try:
        base_path = Path(path)

        if not base_path.exists():
            return json.dumps({
                "path": path,
                "success": False,
                "error": "Path does not exist"
            })

        files = []
        total_files = 0
        total_dirs = 0

        # Determine glob pattern
        if recursive:
            glob_pattern = f"**/{pattern}" if pattern else "**/*"
        else:
            glob_pattern = pattern or "*"

        for item in base_path.glob(glob_pattern):
            # Skip hidden files if requested
            if not include_hidden and item.name.startswith('.'):
                continue

            # Check depth
            if max_depth is not None:
                depth = len(item.relative_to(base_path).parts)
                if depth > max_depth:
                    continue

            item_type = "directory" if item.is_dir() else "file"

            file_info = {
                "name": item.name,
                "path": str(item),
                "type": item_type,
                "modified": datetime.fromtimestamp(item.stat().st_mtime).isoformat()
            }

            if item.is_file():
                file_info.update({
                    "size": item.stat().st_size,
                    "extension": item.suffix
                })
                total_files += 1
            else:
                total_dirs += 1

            files.append(file_info)

        return json.dumps({
            "path": path,
            "total_files": total_files,
            "total_directories": total_dirs,
            "files": files
        })

    except Exception as e:
        return json.dumps({
            "path": path,
            "success": False,
            "error": str(e)
        })


@tool
def file_search(pattern: str, path: str = ".", case_sensitive: bool = False, regex: bool = False, max_results: Optional[int] = None) -> str:
    """
    Search for files by name pattern across directory trees.

    Args:
        pattern: File name pattern (supports wildcards)
        path: Starting directory (default: .)
        case_sensitive: Case-sensitive search (default: False)
        regex: Treat pattern as regex (default: False)
        max_results: Maximum results to return

    Returns:
        JSON string with search results
    """
    try:
        import fnmatch

        start_time = time.time()
        base_path = Path(path)
        results = []
        exclude_dirs = ['.git', 'node_modules', '__pycache__', '.venv']

        # Compile regex if needed
        if regex:
            flags = 0 if case_sensitive else re.IGNORECASE
            pattern_re = re.compile(pattern, flags)

        for item in base_path.rglob('*'):
            # Skip excluded directories
            if any(excluded in item.parts for excluded in exclude_dirs):
                continue

            # Check if file matches pattern
            if regex:
                if not pattern_re.search(item.name):
                    continue
            else:
                if case_sensitive:
                    if not fnmatch.fnmatch(item.name, pattern):
                        continue
                else:
                    if not fnmatch.fnmatch(item.name.lower(), pattern.lower()):
                        continue

            results.append({
                "name": item.name,
                "path": str(item),
                "size": item.stat().st_size if item.is_file() else None,
                "modified": datetime.fromtimestamp(item.stat().st_mtime).isoformat(),
                "type": "file" if item.is_file() else "directory"
            })

            if max_results and len(results) >= max_results:
                break

        return json.dumps({
            "pattern": pattern,
            "search_path": path,
            "total_found": len(results),
            "results": results,
            "execution_time": time.time() - start_time
        })

    except Exception as e:
        return json.dumps({
            "pattern": pattern,
            "success": False,
            "error": str(e)
        })


# ============================================================================
# CODE SEARCH & ANALYSIS TOOLS
# ============================================================================

@tool
def grep(pattern: str, path: str = ".", regex: bool = False, case_sensitive: bool = False, context_lines: int = 0, file_pattern: str = "*") -> str:
    """
    Search for text patterns within files (similar to Unix grep).

    Args:
        pattern: Text pattern or regex to search for
        path: File or directory to search (default: .)
        regex: Treat pattern as regex (default: False)
        case_sensitive: Case-sensitive search (default: False)
        context_lines: Show N lines before/after match
        file_pattern: Only search files matching pattern (e.g., "*.py")

    Returns:
        JSON string with search results
    """
    try:
        exclude_dirs = ['.git', 'node_modules', '__pycache__']
        base_path = Path(path)

        # Compile search pattern
        flags = 0 if case_sensitive else re.IGNORECASE
        if regex:
            search_pattern = re.compile(pattern, flags)
        else:
            search_pattern = re.compile(re.escape(pattern), flags)

        matches = []
        files_searched = 0
        files_with_matches = set()

        # Find files to search
        if base_path.is_file():
            files_to_search = [base_path]
        else:
            files_to_search = base_path.rglob(file_pattern)

        for file_path in files_to_search:
            if not file_path.is_file():
                continue

            # Skip excluded directories
            if any(excluded in file_path.parts for excluded in exclude_dirs):
                continue

            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()

                files_searched += 1

                for i, line in enumerate(lines):
                    if search_pattern.search(line):
                        files_with_matches.add(str(file_path))

                        match = {
                            "file": str(file_path),
                            "line_number": i + 1,
                            "line": line.rstrip()
                        }

                        if context_lines:
                            start = max(0, i - context_lines)
                            end = min(len(lines), i + context_lines + 1)
                            match["context_before"] = [l.rstrip() for l in lines[start:i]]
                            match["context_after"] = [l.rstrip() for l in lines[i+1:end]]

                        matches.append(match)

            except Exception:
                continue

        return json.dumps({
            "pattern": pattern,
            "search_path": path,
            "total_matches": len(matches),
            "files_searched": files_searched,
            "files_with_matches": len(files_with_matches),
            "matches": matches
        })

    except Exception as e:
        return json.dumps({
            "pattern": pattern,
            "success": False,
            "error": str(e)
        })


@tool
def tree_structure(path: str = ".", max_depth: int = 3, include_files: bool = True, include_hidden: bool = False) -> str:
    """
    Get a tree-like visualization of directory structure.

    Args:
        path: Directory to visualize (default: .)
        max_depth: Maximum depth to traverse (default: 3)
        include_files: Include files (default: True)
        include_hidden: Include hidden items (default: False)

    Returns:
        JSON string with tree structure
    """
    try:
        exclude_dirs = ['.git', 'node_modules', '__pycache__', '.venv']

        def build_tree(path_obj: Path, current_depth: int) -> Optional[Dict[str, Any]]:
            if current_depth >= max_depth:
                return None

            node = {
                "name": path_obj.name or str(path_obj),
                "type": "directory" if path_obj.is_dir() else "file",
                "path": str(path_obj)
            }

            if path_obj.is_file():
                node["size"] = path_obj.stat().st_size
                return node

            # It's a directory
            children = []

            try:
                for item in sorted(path_obj.iterdir()):
                    if not include_hidden and item.name.startswith('.'):
                        continue
                    if item.name in exclude_dirs:
                        continue
                    if item.is_file() and not include_files:
                        continue

                    child = build_tree(item, current_depth + 1)
                    if child:
                        children.append(child)
            except PermissionError:
                node["error"] = "Permission denied"

            if children:
                node["children"] = children

            return node

        def count_items(structure: Dict[str, Any]) -> tuple:
            if not structure:
                return 0, 0

            dirs = 1 if structure["type"] == "directory" else 0
            files = 1 if structure["type"] == "file" else 0

            for child in structure.get("children", []):
                child_dirs, child_files = count_items(child)
                dirs += child_dirs
                files += child_files

            return dirs, files

        base_path = Path(path)
        structure = build_tree(base_path, 0)
        total_dirs, total_files = count_items(structure)

        return json.dumps({
            "path": path,
            "structure": structure,
            "total_directories": total_dirs,
            "total_files": total_files
        })

    except Exception as e:
        return json.dumps({
            "path": path,
            "success": False,
            "error": str(e)
        })


# ============================================================================
# CODE ANALYSIS TOOLS
# ============================================================================

@tool
def analyze_dependencies(file_path: str) -> str:
    """
    Analyze file dependencies, imports, and module relationships.

    Args:
        file_path: Path to the file to analyze

    Returns:
        JSON string with dependency analysis
    """
    try:
        with open(file_path, 'r') as f:
            tree = ast.parse(f.read())

        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    import_type = "standard_library" if alias.name in sys.stdlib_module_names else "third_party"
                    if alias.name.startswith('.'):
                        import_type = "local"

                    imports.append({
                        "module": alias.name,
                        "type": import_type,
                        "items": [alias.asname or alias.name]
                    })
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                import_type = "local" if module.startswith('.') else "third_party"

                imports.append({
                    "module": module,
                    "type": import_type,
                    "items": [alias.name for alias in node.names]
                })

        # Find internal vs external dependencies
        internal_deps = [imp["module"] for imp in imports if imp["type"] == "local"]
        external_deps = [imp["module"] for imp in imports if imp["type"] in ["third_party", "standard_library"]]

        return json.dumps({
            "file": file_path,
            "imports": imports,
            "internal_dependencies": internal_deps,
            "external_dependencies": external_deps
        })

    except Exception as e:
        return json.dumps({
            "file": file_path,
            "success": False,
            "error": str(e)
        })


@tool
def analyze_imports(file_path: str) -> str:
    """
    Detailed analysis of import statements to identify unused imports and circular dependencies.

    Args:
        file_path: Path to the file to analyze

    Returns:
        JSON string with import analysis
    """
    try:
        with open(file_path, 'r') as f:
            code = f.read()
            tree = ast.parse(code)

        imports = []
        used_names = set()

        # Extract all imports
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        "module": alias.name,
                        "symbols": [alias.asname or alias.name],
                        "line": node.lineno
                    })
            elif isinstance(node, ast.ImportFrom):
                imports.append({
                    "module": node.module,
                    "symbols": [alias.name for alias in node.names],
                    "line": node.lineno
                })

            # Track name usage
            if isinstance(node, ast.Name):
                used_names.add(node.id)

        # Find unused imports (simple heuristic)
        unused_imports = []
        for imp in imports:
            if not any(sym in used_names for sym in imp["symbols"]):
                unused_imports.append(imp)

        return json.dumps({
            "file": file_path,
            "total_imports": len(imports),
            "used_imports": [imp for imp in imports if imp not in unused_imports],
            "unused_imports": unused_imports,
            "import_suggestions": [
                {
                    "type": "remove_unused",
                    "module": imp["module"],
                    "reason": "Never used in file"
                }
                for imp in unused_imports
            ]
        })

    except Exception as e:
        return json.dumps({
            "file": file_path,
            "success": False,
            "error": str(e)
        })


@tool
def analyze_code(file_path: str) -> str:
    """
    Perform static code analysis to detect issues and calculate complexity metrics.

    Args:
        file_path: Path to the file to analyze

    Returns:
        JSON string with code analysis results
    """
    try:
        with open(file_path, 'r') as f:
            code = f.read()

        tree = ast.parse(code)

        functions = []
        classes = []
        issues = []

        # Analyze functions
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Simple complexity: count branches
                complexity = sum(1 for n in ast.walk(node) if isinstance(n, (ast.If, ast.For, ast.While, ast.Try)))

                functions.append({
                    "name": node.name,
                    "line_start": node.lineno,
                    "line_end": node.end_lineno,
                    "complexity": complexity,
                    "parameters": len(node.args.args)
                })

                # Flag high complexity
                if complexity > 10:
                    issues.append({
                        "line": node.lineno,
                        "severity": "warning",
                        "type": "complexity",
                        "message": f"Function '{node.name}' has high complexity ({complexity})"
                    })

            elif isinstance(node, ast.ClassDef):
                methods = [n for n in ast.walk(node) if isinstance(n, ast.FunctionDef)]
                classes.append({
                    "name": node.name,
                    "line_start": node.lineno,
                    "line_end": node.end_lineno,
                    "method_count": len(methods)
                })

        lines_of_code = len(code.split('\n'))

        return json.dumps({
            "file": file_path,
            "language": "python",
            "metrics": {
                "lines_of_code": lines_of_code,
                "function_count": len(functions),
                "class_count": len(classes)
            },
            "issues": issues,
            "functions": functions,
            "classes": classes
        })

    except Exception as e:
        return json.dumps({
            "file": file_path,
            "success": False,
            "error": str(e)
        })


# ============================================================================
# COMMAND EXECUTION TOOLS
# ============================================================================

@tool
def execute_command(command: str, timeout: int = 30, working_dir: Optional[str] = None, safe_mode: bool = True) -> str:
    """
    Execute shell commands with safety checks and error handling.

    Args:
        command: Command to execute
        timeout: Timeout in seconds (default: 30)
        working_dir: Working directory
        safe_mode: Enable safety checks (default: True)

    Returns:
        JSON string with command execution results
    """
    try:
        # Safety checks
        DANGEROUS_COMMANDS = [
            r'rm\s+-rf',
            r'dd\s+if=',
            r'mkfs',
            r':\(\)\{.*:\|:&\};:',  # Fork bomb
            r'chmod\s+-R\s+777',
            r'> /dev/sda'
        ]

        if safe_mode:
            for pattern in DANGEROUS_COMMANDS:
                if re.search(pattern, command):
                    return json.dumps({
                        "command": command,
                        "success": False,
                        "error": f"Dangerous command blocked: matches pattern {pattern}",
                        "safety_check_passed": False
                    })

        start_time = time.time()

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=working_dir
        )

        return json.dumps({
            "command": command,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "execution_time": time.time() - start_time,
            "success": result.returncode == 0,
            "safety_check_passed": True
        })

    except subprocess.TimeoutExpired:
        return json.dumps({
            "command": command,
            "success": False,
            "error": f"Command timed out after {timeout} seconds",
            "execution_time": timeout
        })
    except Exception as e:
        return json.dumps({
            "command": command,
            "success": False,
            "error": str(e)
        })


@tool
def capture_output(command: str, timeout: int = 30, working_dir: Optional[str] = None) -> str:
    """
    Execute a command and capture both stdout and stderr separately.

    Args:
        command: Command to execute
        timeout: Timeout in seconds (default: 30)
        working_dir: Working directory (default: current)

    Returns:
        JSON string with captured output
    """
    try:
        start_time = time.time()

        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=working_dir
        )

        return json.dumps({
            "command": command,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "execution_time": time.time() - start_time,
            "timeout_occurred": False,
            "success": result.returncode == 0
        })

    except subprocess.TimeoutExpired as e:
        return json.dumps({
            "command": command,
            "exit_code": -1,
            "stdout": e.stdout.decode() if e.stdout else "",
            "stderr": e.stderr.decode() if e.stderr else "",
            "execution_time": timeout,
            "timeout_occurred": True,
            "success": False,
            "error": "Command timed out"
        })
    except Exception as e:
        return json.dumps({
            "command": command,
            "success": False,
            "error": str(e)
        })


@tool
def run_in_virtualenv(command: str, venv_path: str = ".venv", create_if_missing: bool = False) -> str:
    """
    Execute commands within a Python virtual environment.

    Args:
        command: Command to execute
        venv_path: Path to virtual environment (default: .venv)
        create_if_missing: Create venv if it doesn't exist (default: False)

    Returns:
        JSON string with execution results
    """
    try:
        import platform

        venv_path_obj = Path(venv_path)
        venv_existed = venv_path_obj.exists()

        # Create venv if needed
        if not venv_existed and create_if_missing:
            subprocess.run([sys.executable, '-m', 'venv', str(venv_path)], check=True)

        if not venv_path_obj.exists():
            return json.dumps({
                "command": command,
                "success": False,
                "error": f"Virtual environment not found at {venv_path}"
            })

        # Determine paths
        if platform.system() == "Windows":
            python_exe = venv_path_obj / "Scripts" / "python.exe"
        else:
            python_exe = venv_path_obj / "bin" / "python"

        # Get Python version
        version_result = subprocess.run(
            [str(python_exe), '--version'],
            capture_output=True,
            text=True
        )
        python_version = version_result.stdout.strip()

        # Execute command
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            env={**os.environ, 'VIRTUAL_ENV': str(venv_path_obj)}
        )

        return json.dumps({
            "command": command,
            "venv_path": str(venv_path),
            "venv_existed": venv_existed,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "python_version": python_version,
            "success": result.returncode == 0
        })

    except Exception as e:
        return json.dumps({
            "command": command,
            "success": False,
            "error": str(e)
        })


# ============================================================================
# TESTING & LINTING TOOLS
# ============================================================================

@tool
def run_tests(test_path: str = "tests/", framework: str = "auto-detect", verbose: bool = False, coverage: bool = False) -> str:
    """
    Execute test suites and return results.

    Args:
        test_path: Path to tests (default: tests/)
        framework: Test framework - "auto-detect", "pytest", "unittest" (default: auto-detect)
        verbose: Verbose output (default: False)
        coverage: Collect coverage (default: False)

    Returns:
        JSON string with test results
    """
    try:
        # Auto-detect framework
        if framework == "auto-detect":
            if Path("pytest.ini").exists() or subprocess.run(['which', 'pytest'], capture_output=True).returncode == 0:
                framework = "pytest"
            else:
                framework = "unittest"

        if framework == "pytest":
            cmd = ['pytest', test_path, '--tb=short']
            if verbose:
                cmd.append('-v')
            if coverage:
                cmd.extend(['--cov', '.'])

            result = subprocess.run(cmd, capture_output=True, text=True)

            # Parse output
            output = result.stdout + result.stderr
            passed = failed = skipped = 0

            import re
            match = re.search(r'(\d+) passed', output)
            if match:
                passed = int(match.group(1))
            match = re.search(r'(\d+) failed', output)
            if match:
                failed = int(match.group(1))
            match = re.search(r'(\d+) skipped', output)
            if match:
                skipped = int(match.group(1))

            return json.dumps({
                "framework": "pytest",
                "test_path": test_path,
                "total_tests": passed + failed + skipped,
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "success": failed == 0,
                "output": output
            })

        return json.dumps({
            "success": False,
            "error": f"Unsupported framework: {framework}"
        })

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })


@tool
def run_linter(path: str, linter: str = "auto-detect", fix: bool = False) -> str:
    """
    Run code linters to check style and find bugs.

    Args:
        path: File or directory to lint
        linter: Specific linter - "auto-detect", "pylint", "flake8", "ruff" (default: auto-detect)
        fix: Auto-fix issues when possible (default: False)

    Returns:
        JSON string with linting results
    """
    try:
        # Auto-detect linter
        if linter == "auto-detect":
            if subprocess.run(['which', 'ruff'], capture_output=True).returncode == 0:
                linter = "ruff"
            elif subprocess.run(['which', 'pylint'], capture_output=True).returncode == 0:
                linter = "pylint"
            else:
                return json.dumps({
                    "success": False,
                    "error": "No linter found. Install pylint or ruff."
                })

        if linter == "ruff":
            cmd = ['ruff', 'check', path]
            if fix:
                cmd.append('--fix')

            result = subprocess.run(cmd, capture_output=True, text=True)

            return json.dumps({
                "path": path,
                "linter": "ruff",
                "output": result.stdout,
                "success": result.returncode == 0
            })

        return json.dumps({
            "success": False,
            "error": f"Unsupported linter: {linter}"
        })

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })


@tool
def coverage_analysis(test_path: str = "tests/", source_path: str = "src/") -> str:
    """
    Analyze test coverage to identify untested code.

    Args:
        test_path: Path to tests (default: tests/)
        source_path: Path to source code (default: src/)

    Returns:
        JSON string with coverage results
    """
    try:
        # Run pytest with coverage
        cmd = ['pytest', test_path, f'--cov={source_path}', '--cov-report=json']

        result = subprocess.run(cmd, capture_output=True, text=True)

        # Try to read coverage report
        cov_file = Path('coverage.json')
        if cov_file.exists():
            with open(cov_file, 'r') as f:
                cov_data = json.load(f)

            overall = cov_data.get('totals', {}).get('percent_covered', 0)

            return json.dumps({
                "overall_coverage": overall,
                "success": True,
                "report_path": "coverage.json"
            })

        return json.dumps({
            "success": False,
            "error": "Coverage report not generated"
        })

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })


@tool
def run_security_scan(path: str = ".", scanner: str = "auto-detect") -> str:
    """
    Scan code for security vulnerabilities and insecure patterns.

    Args:
        path: Path to scan (default: .)
        scanner: "auto-detect", "bandit", "safety" (default: auto-detect)

    Returns:
        JSON string with security scan results
    """
    try:
        # For Python, use bandit
        if scanner == "auto-detect" or scanner == "bandit":
            cmd = ['bandit', '-r', path, '-f', 'json']

            result = subprocess.run(cmd, capture_output=True, text=True)

            try:
                data = json.loads(result.stdout)
                vulnerabilities = len(data.get('results', []))

                return json.dumps({
                    "path": path,
                    "scanner": "bandit",
                    "total_issues": vulnerabilities,
                    "success": True,
                    "results": data.get('results', [])[:10]  # Return first 10
                })
            except:
                return json.dumps({
                    "path": path,
                    "scanner": "bandit",
                    "output": result.stdout,
                    "success": result.returncode == 0
                })

        return json.dumps({
            "success": False,
            "error": f"Unsupported scanner: {scanner}"
        })

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })


# ============================================================================
# LOGGING & DEBUGGING TOOLS
# ============================================================================

@tool
def analyze_logs(log_path: str, log_level: Optional[str] = None, pattern: Optional[str] = None) -> str:
    """
    Parse and analyze log files to extract errors, warnings, and patterns.

    Args:
        log_path: Path to log file
        log_level: Filter by log level (ERROR, WARNING, INFO, DEBUG)
        pattern: Regex pattern to search for

    Returns:
        JSON string with log analysis
    """
    try:
        log_pattern = re.compile(
            r'(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+'
            r'(?P<level>\w+)\s+'
            r'(?P<message>.*)'
        )

        errors = []
        warnings = []
        summary = Counter()

        with open(log_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                match = log_pattern.match(line)
                if not match:
                    continue

                level = match.group('level')
                summary[level] += 1

                if log_level and level != log_level:
                    continue

                entry = {
                    "line_number": line_num,
                    "timestamp": match.group('timestamp'),
                    "level": level,
                    "message": match.group('message')
                }

                if level == "ERROR":
                    errors.append(entry)
                elif level == "WARNING":
                    warnings.append(entry)

        return json.dumps({
            "file": log_path,
            "summary": dict(summary),
            "errors": errors[:20],  # First 20 errors
            "warnings": warnings[:20]  # First 20 warnings
        })

    except Exception as e:
        return json.dumps({
            "file": log_path,
            "success": False,
            "error": str(e)
        })


@tool
def run_debugger(file_path: str, breakpoint_line: Optional[int] = None) -> str:
    """
    Run a debugger on failing code (Note: Limited functionality in tool context).

    Args:
        file_path: Path to file to debug
        breakpoint_line: Line number to set breakpoint

    Returns:
        JSON string with debug information
    """
    return json.dumps({
        "file": file_path,
        "message": "Debugger functionality limited in tool context. Use IDE debugger or pdb directly.",
        "suggestion": "Run: python -m pdb " + file_path
    })


# ============================================================================
# DOCUMENTATION TOOLS
# ============================================================================

@tool
def generate_docs(path: str, format: str = "markdown", output_path: Optional[str] = None) -> str:
    """
    Generate documentation from source code using docstrings and comments.

    Args:
        path: Path to code file or directory
        format: Output format - "markdown", "json" (default: markdown)
        output_path: Where to save generated docs

    Returns:
        JSON string with documentation generation results
    """
    try:
        with open(path, 'r') as f:
            tree = ast.parse(f.read())

        docs = {
            "module": ast.get_docstring(tree),
            "functions": [],
            "classes": []
        }

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not node.name.startswith('_'):
                    docs["functions"].append({
                        "name": node.name,
                        "docstring": ast.get_docstring(node),
                        "args": [arg.arg for arg in node.args.args],
                        "line": node.lineno
                    })

            elif isinstance(node, ast.ClassDef):
                if not node.name.startswith('_'):
                    docs["classes"].append({
                        "name": node.name,
                        "docstring": ast.get_docstring(node),
                        "line": node.lineno
                    })

        if output_path:
            with open(output_path, 'w') as f:
                json.dump(docs, f, indent=2)

        return json.dumps({
            "source_path": path,
            "output_path": output_path,
            "format": format,
            "functions_documented": len(docs["functions"]),
            "classes_documented": len(docs["classes"]),
            "success": True
        })

    except Exception as e:
        return json.dumps({
            "source_path": path,
            "success": False,
            "error": str(e)
        })


# ============================================================================
# USER INTERACTION TOOLS
# ============================================================================

@tool
def communicate_with_user(message: str, type: str = "info", require_response: bool = False) -> str:
    """
    Send messages to the user or request input.

    Args:
        message: Message to display
        type: Message type - "info", "question", "warning", "error"
        require_response: Whether to wait for user input

    Returns:
        JSON string with communication results
    """
    try:
        # Color-code by type
        colors = {
            "info": "\033[94m",
            "question": "\033[96m",
            "warning": "\033[93m",
            "error": "\033[91m"
        }
        reset = "\033[0m"

        color = colors.get(type, "")
        print(f"{color}{type.upper()}: {message}{reset}")

        if require_response:
            response = input("Your response: ")
            return json.dumps({
                "message_sent": message,
                "type": type,
                "user_response": response,
                "timestamp": datetime.now().isoformat()
            })

        return json.dumps({
            "message_sent": message,
            "type": type,
            "timestamp": datetime.now().isoformat()
        })

    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })


# ============================================================================
# TOOL EXPORTS
# ============================================================================

ALL_TOOLS = [
    # File operations
    file_read,
    file_write,
    file_create,
    file_list,
    file_search,

    # Code search & analysis
    grep,
    tree_structure,
    analyze_dependencies,
    analyze_imports,
    analyze_code,

    # Command execution
    execute_command,
    capture_output,
    run_in_virtualenv,

    # Testing & linting
    run_tests,
    run_linter,
    coverage_analysis,
    run_security_scan,

    # Logging & debugging
    analyze_logs,
    run_debugger,

    # Documentation
    generate_docs,

    # User interaction
    communicate_with_user,
]

__all__ = [
    'ALL_TOOLS',
    'file_read', 'file_write', 'file_create', 'file_list', 'file_search',
    'grep', 'tree_structure', 'analyze_dependencies', 'analyze_imports', 'analyze_code',
    'execute_command', 'capture_output', 'run_in_virtualenv',
    'run_tests', 'run_linter', 'coverage_analysis', 'run_security_scan',
    'analyze_logs', 'run_debugger', 'generate_docs', 'communicate_with_user',
]
