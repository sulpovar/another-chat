# AI Coder Tools Specification

This document describes all 21 tools used in the AI Coder multi-agent workflow system. Each tool includes its purpose, parameters, return format, implementation approach, and references to existing libraries where applicable.

---

## 1. analyze_code

**Purpose**: Perform static code analysis to detect issues, calculate complexity metrics, and identify code smells.

**Parameters**:
- `file_path` (string, required): Path to the file to analyze

**Returns**:
```json
{
  "file": "path/to/file.py",
  "language": "python",
  "metrics": {
    "lines_of_code": 150,
    "cyclomatic_complexity": 8,
    "maintainability_index": 72.5,
    "halstead_metrics": {...}
  },
  "issues": [
    {
      "line": 45,
      "severity": "warning",
      "type": "complexity",
      "message": "Function has too many branches (complexity: 12)"
    }
  ],
  "functions": [
    {
      "name": "process_user",
      "line_start": 10,
      "line_end": 25,
      "complexity": 5,
      "parameters": 3
    }
  ],
  "classes": [...]
}
```

**Implementation Approach**:

**Use Existing Libraries**:
- **Python**: `radon` (complexity metrics), `pylint` (code analysis), `bandit` (security)
- **JavaScript**: `eslint` with complexity plugins, `jscpd` (code duplication)
- **General**: `tree-sitter` for language-agnostic parsing

```python
# Example implementation using existing tools
import radon.complexity as radon_cc
import radon.metrics as radon_metrics
from radon.raw import analyze
import ast

def analyze_code(file_path):
    with open(file_path, 'r') as f:
        code = f.read()
    
    # Get complexity metrics
    complexity = radon_cc.cc_visit(code)
    
    # Get raw metrics
    raw_metrics = analyze(code)
    
    # Get maintainability index
    mi = radon_metrics.mi_visit(code, multi=True)
    
    # Parse AST for structure
    tree = ast.parse(code)
    
    return {
        "file": file_path,
        "language": detect_language(file_path),
        "metrics": {
            "lines_of_code": raw_metrics.loc,
            "cyclomatic_complexity": sum(c.complexity for c in complexity),
            "maintainability_index": mi
        },
        "functions": extract_functions(tree),
        "classes": extract_classes(tree)
    }
```

**Libraries to Install**:
- `pip install radon pylint bandit`
- `npm install eslint jscpd`

---

## 2. analyze_dependencies

**Purpose**: Analyze file dependencies, imports, and module relationships to understand code structure.

**Parameters**:
- `file_path` (string, required): Path to the file to analyze

**Returns**:
```json
{
  "file": "path/to/file.py",
  "imports": [
    {
      "module": "os",
      "type": "standard_library",
      "items": ["path", "environ"]
    },
    {
      "module": "requests",
      "type": "third_party",
      "items": ["get", "post"]
    },
    {
      "module": "./utils/helpers",
      "type": "local",
      "items": ["process_data"]
    }
  ],
  "exports": ["MyClass", "helper_function"],
  "internal_dependencies": [
    "utils/helpers.py",
    "models/user.py"
  ],
  "external_dependencies": [
    "requests",
    "sqlalchemy"
  ],
  "dependency_graph": {
    "nodes": ["file.py", "utils/helpers.py", "models/user.py"],
    "edges": [
      {"from": "file.py", "to": "utils/helpers.py"},
      {"from": "file.py", "to": "models/user.py"}
    ]
  }
}
```

**Implementation Approach**:

**Use Existing Libraries**:
- **Python**: `modulefinder`, `ast`, `pipreqs`, `pydeps`
- **JavaScript**: `dependency-cruiser`, `madge`, `detective`
- **General**: `tree-sitter` for parsing

```python
# Example implementation
import ast
import os
from pathlib import Path

def analyze_dependencies(file_path):
    with open(file_path, 'r') as f:
        tree = ast.parse(f.read())
    
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append({
                    "module": alias.name,
                    "type": classify_import(alias.name),
                    "items": [alias.asname or alias.name]
                })
        elif isinstance(node, ast.ImportFrom):
            imports.append({
                "module": node.module,
                "type": classify_import(node.module),
                "items": [alias.name for alias in node.names]
            })
    
    return {
        "file": file_path,
        "imports": imports,
        "internal_dependencies": find_local_imports(imports, file_path),
        "external_dependencies": find_external_imports(imports)
    }

def classify_import(module_name):
    # Check if standard library, third-party, or local
    if module_name.startswith('.'):
        return "local"
    elif is_stdlib(module_name):
        return "standard_library"
    else:
        return "third_party"
```

**Libraries to Install**:
- `pip install pydeps pipreqs`
- `npm install dependency-cruiser madge`

---

## 3. analyze_imports

**Purpose**: Detailed analysis of import statements to identify unused imports, circular dependencies, and import optimization opportunities.

**Parameters**:
- `file_path` (string, required): Path to the file to analyze

**Returns**:
```json
{
  "file": "path/to/file.py",
  "total_imports": 15,
  "used_imports": [
    {"module": "os", "symbols": ["path"], "line": 1}
  ],
  "unused_imports": [
    {"module": "sys", "symbols": ["argv"], "line": 2}
  ],
  "circular_dependencies": [
    ["module_a.py", "module_b.py", "module_a.py"]
  ],
  "import_suggestions": [
    {
      "type": "remove_unused",
      "module": "sys",
      "reason": "Never used in file"
    },
    {
      "type": "combine_imports",
      "modules": ["os.path", "os.environ"],
      "suggestion": "from os import path, environ"
    }
  ]
}
```

**Implementation Approach**:

**Use Existing Libraries**:
- **Python**: `autoflake` (remove unused imports), `isort` (organize imports), `vulture` (find dead code)
- **JavaScript**: `eslint-plugin-import`, `depcheck`

```python
# Example implementation
import ast
import subprocess

def analyze_imports(file_path):
    # Use autoflake to detect unused imports
    result = subprocess.run(
        ['autoflake', '--check', file_path],
        capture_output=True,
        text=True
    )
    
    # Parse the file
    with open(file_path, 'r') as f:
        tree = ast.parse(f.read())
    
    imports = extract_imports(tree)
    used_symbols = find_used_symbols(tree)
    
    unused = find_unused_imports(imports, used_symbols)
    
    return {
        "file": file_path,
        "total_imports": len(imports),
        "unused_imports": unused,
        "import_suggestions": generate_suggestions(imports, unused)
    }
```

**Libraries to Install**:
- `pip install autoflake isort vulture`
- `npm install eslint-plugin-import depcheck`

---

## 4. analyze_logs

**Purpose**: Parse and analyze log files to extract errors, warnings, patterns, and anomalies.

**Parameters**:
- `log_path` (string, required): Path to log file
- `log_level` (string, optional): Filter by log level (ERROR, WARNING, INFO, DEBUG)
- `time_range` (object, optional): Start and end timestamps
- `pattern` (string, optional): Regex pattern to search for

**Returns**:
```json
{
  "file": "app.log",
  "total_lines": 10000,
  "summary": {
    "errors": 15,
    "warnings": 45,
    "info": 9000,
    "debug": 940
  },
  "errors": [
    {
      "line_number": 1234,
      "timestamp": "2024-02-05 14:30:22",
      "level": "ERROR",
      "message": "Database connection failed",
      "exception": "ConnectionError: Unable to connect to localhost:5432",
      "stack_trace": "..."
    }
  ],
  "patterns": [
    {
      "pattern": "Database connection failed",
      "count": 8,
      "first_occurrence": "2024-02-05 14:30:22",
      "last_occurrence": "2024-02-05 15:45:10"
    }
  ],
  "anomalies": [
    {
      "type": "spike",
      "metric": "error_rate",
      "time": "2024-02-05 14:30:00",
      "value": 25,
      "baseline": 2
    }
  ]
}
```

**Implementation Approach**:

**Use Existing Libraries**:
- **Python**: `logparser`, `python-logstash`, `parse` library
- **Log Analysis Tools**: `goaccess`, `lnav`, `angle-grinder`

```python
# Example implementation
import re
from datetime import datetime
from collections import Counter

def analyze_logs(log_path, log_level=None, pattern=None):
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
    
    # Find patterns
    error_messages = [e['message'] for e in errors]
    patterns = find_patterns(error_messages)
    
    return {
        "file": log_path,
        "summary": dict(summary),
        "errors": errors,
        "warnings": warnings,
        "patterns": patterns
    }
```

**Libraries to Install**:
- `pip install logparser parse`

---

## 5. capture_output

**Purpose**: Execute a command and capture both stdout and stderr separately.

**Parameters**:
- `command` (string, required): Command to execute
- `timeout` (integer, optional): Timeout in seconds (default: 30)
- `working_dir` (string, optional): Working directory (default: current)
- `env` (object, optional): Environment variables

**Returns**:
```json
{
  "command": "pytest tests/",
  "exit_code": 0,
  "stdout": "collected 25 items\n...",
  "stderr": "",
  "execution_time": 2.45,
  "timeout_occurred": false,
  "success": true
}
```

**Implementation Approach**:

**Use Python Standard Library**: `subprocess` module

```python
# Example implementation
import subprocess
import time

def capture_output(command, timeout=30, working_dir=None, env=None):
    start_time = time.time()
    timeout_occurred = False
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=working_dir,
            env=env
        )
        
        return {
            "command": command,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "execution_time": time.time() - start_time,
            "timeout_occurred": False,
            "success": result.returncode == 0
        }
    
    except subprocess.TimeoutExpired as e:
        return {
            "command": command,
            "exit_code": -1,
            "stdout": e.stdout.decode() if e.stdout else "",
            "stderr": e.stderr.decode() if e.stderr else "",
            "execution_time": timeout,
            "timeout_occurred": True,
            "success": False,
            "error": "Command timed out"
        }
```

**Libraries**: Built-in `subprocess` module (no installation needed)

---

## 6. communicate_with_user

**Purpose**: Send messages to the user or request input during workflow execution.

**Parameters**:
- `message` (string, required): Message to display
- `type` (string, required): Message type - "info", "question", "warning", "error"
- `require_response` (boolean, optional): Whether to wait for user input
- `options` (array, optional): For questions, provide multiple choice options
- `timeout` (integer, optional): Timeout for waiting for response

**Returns**:
```json
{
  "message_sent": "Do you want to proceed with database migration?",
  "type": "question",
  "user_response": "yes",
  "response_time": 5.2,
  "timestamp": "2024-02-05T14:30:00Z"
}
```

**Implementation Approach**:

This is highly dependent on your interface (CLI, web UI, API). Here are examples for different contexts:

**CLI Implementation**:
```python
# For command-line interface
import sys
from colorama import Fore, Style

def communicate_with_user(message, type="info", require_response=False, options=None):
    # Color-code by type
    colors = {
        "info": Fore.BLUE,
        "question": Fore.CYAN,
        "warning": Fore.YELLOW,
        "error": Fore.RED
    }
    
    color = colors.get(type, "")
    print(f"{color}{type.upper()}: {message}{Style.RESET_ALL}")
    
    if require_response:
        if options:
            for i, option in enumerate(options, 1):
                print(f"  {i}. {option}")
            response = input("Your choice: ")
        else:
            response = input("Your response: ")
        
        return {
            "message_sent": message,
            "type": type,
            "user_response": response
        }
    
    return {"message_sent": message, "type": type}
```

**Web API Implementation**:
```python
# For web-based interface (WebSocket or SSE)
async def communicate_with_user(message, type="info", require_response=False):
    # Send message through WebSocket
    await websocket.send_json({
        "type": type,
        "message": message,
        "require_response": require_response
    })
    
    if require_response:
        response = await websocket.receive_json()
        return response
```

**Libraries to Install**:
- `pip install colorama` (for CLI)
- `pip install websockets` (for WebSocket-based communication)

---

## 7. coverage_analysis

**Purpose**: Analyze test coverage to identify untested code and generate coverage reports.

**Parameters**:
- `test_path` (string, optional): Path to tests (default: "tests/")
- `source_path` (string, optional): Path to source code (default: "src/")
- `format` (string, optional): Report format - "json", "html", "xml", "console"

**Returns**:
```json
{
  "overall_coverage": 87.5,
  "files": [
    {
      "path": "src/auth.py",
      "coverage": 92.0,
      "lines_total": 100,
      "lines_covered": 92,
      "lines_missed": 8,
      "missing_lines": [45, 46, 47, 78, 79, 80, 81, 82],
      "branches_total": 20,
      "branches_covered": 18,
      "branches_missed": 2
    }
  ],
  "uncovered_functions": [
    {
      "file": "src/utils.py",
      "function": "rarely_used_helper",
      "line": 150
    }
  ],
  "report_path": "coverage_report.html"
}
```

**Implementation Approach**:

**Use Existing Libraries**:
- **Python**: `coverage.py` (de-facto standard)
- **JavaScript**: `nyc` (Istanbul), `jest` (built-in coverage)
- **Go**: `go test -cover`
- **Java**: `JaCoCo`

```python
# Example implementation using coverage.py
import coverage
import json

def coverage_analysis(test_path="tests/", source_path="src/", format="json"):
    # Create coverage instance
    cov = coverage.Coverage(source=[source_path])
    
    # Start coverage measurement
    cov.start()
    
    # Run tests (using pytest)
    import pytest
    pytest.main([test_path])
    
    # Stop coverage
    cov.stop()
    cov.save()
    
    # Generate report
    total = cov.report()
    
    # Get detailed data
    data = cov.get_data()
    
    files_coverage = []
    for filename in data.measured_files():
        analysis = cov.analysis2(filename)
        files_coverage.append({
            "path": filename,
            "lines_covered": len(analysis.executed),
            "lines_missed": len(analysis.missing),
            "missing_lines": list(analysis.missing)
        })
    
    # Generate HTML report
    if format == "html":
        cov.html_report(directory='htmlcov')
    
    return {
        "overall_coverage": total,
        "files": files_coverage,
        "report_path": "htmlcov/index.html" if format == "html" else None
    }
```

**Libraries to Install**:
- `pip install coverage pytest`
- `npm install nyc` (for JavaScript)

---

## 8. execute_command

**Purpose**: Execute shell commands with safety checks and error handling.

**Parameters**:
- `command` (string, required): Command to execute
- `timeout` (integer, optional): Timeout in seconds (default: 30)
- `working_dir` (string, optional): Working directory
- `env` (object, optional): Environment variables
- `shell` (boolean, optional): Execute through shell (default: True)
- `safe_mode` (boolean, optional): Enable safety checks (default: True)

**Returns**:
```json
{
  "command": "npm install lodash",
  "exit_code": 0,
  "stdout": "added 1 package...",
  "stderr": "",
  "execution_time": 3.2,
  "success": true,
  "safety_check_passed": true
}
```

**Implementation Approach**:

```python
# Example implementation with safety checks
import subprocess
import shlex
import time
import re

DANGEROUS_COMMANDS = [
    r'rm\s+-rf',
    r'dd\s+if=',
    r'mkfs',
    r':\(\)\{.*:\|:&\};:',  # Fork bomb
    r'chmod\s+-R\s+777',
    r'> /dev/sda'
]

def execute_command(command, timeout=30, working_dir=None, env=None, safe_mode=True):
    # Safety checks
    if safe_mode:
        for pattern in DANGEROUS_COMMANDS:
            if re.search(pattern, command):
                return {
                    "command": command,
                    "success": False,
                    "error": f"Dangerous command blocked: matches pattern {pattern}",
                    "safety_check_passed": False
                }
    
    start_time = time.time()
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=working_dir,
            env=env
        )
        
        return {
            "command": command,
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "execution_time": time.time() - start_time,
            "success": result.returncode == 0,
            "safety_check_passed": True
        }
    
    except subprocess.TimeoutExpired:
        return {
            "command": command,
            "success": False,
            "error": f"Command timed out after {timeout} seconds",
            "execution_time": timeout
        }
    except Exception as e:
        return {
            "command": command,
            "success": False,
            "error": str(e)
        }
```

**Libraries**: Built-in `subprocess` module

---

## 9. file_create

**Purpose**: Create a new file with specified content.

**Parameters**:
- `path` (string, required): Path where file should be created
- `content` (string, required): Content to write to the file
- `encoding` (string, optional): File encoding (default: "utf-8")
- `overwrite` (boolean, optional): Overwrite if exists (default: False)
- `create_dirs` (boolean, optional): Create parent directories (default: True)

**Returns**:
```json
{
  "path": "src/models/user.py",
  "success": true,
  "bytes_written": 1234,
  "created_directories": ["src/models"],
  "message": "File created successfully"
}
```

**Implementation Approach**:

```python
# Example implementation
import os
from pathlib import Path

def file_create(path, content, encoding="utf-8", overwrite=False, create_dirs=True):
    file_path = Path(path)
    
    # Check if file exists
    if file_path.exists() and not overwrite:
        return {
            "path": path,
            "success": False,
            "error": "File already exists and overwrite=False"
        }
    
    # Create parent directories
    created_dirs = []
    if create_dirs and not file_path.parent.exists():
        file_path.parent.mkdir(parents=True, exist_ok=True)
        created_dirs.append(str(file_path.parent))
    
    # Write file
    try:
        with open(file_path, 'w', encoding=encoding) as f:
            bytes_written = f.write(content)
        
        return {
            "path": path,
            "success": True,
            "bytes_written": bytes_written,
            "created_directories": created_dirs,
            "message": "File created successfully"
        }
    
    except Exception as e:
        return {
            "path": path,
            "success": False,
            "error": str(e)
        }
```

**Libraries**: Built-in `pathlib` and `os` modules

---

## 10. file_list

**Purpose**: List files in a directory with optional filtering.

**Parameters**:
- `path` (string, required): Directory path to list
- `recursive` (boolean, optional): Recurse into subdirectories (default: False)
- `pattern` (string, optional): Glob pattern to filter files (e.g., "*.py")
- `include_hidden` (boolean, optional): Include hidden files (default: False)
- `max_depth` (integer, optional): Maximum recursion depth
- `file_types` (array, optional): Filter by file types ["file", "dir", "symlink"]

**Returns**:
```json
{
  "path": "src/",
  "total_files": 25,
  "total_directories": 5,
  "files": [
    {
      "name": "main.py",
      "path": "src/main.py",
      "size": 2048,
      "type": "file",
      "extension": ".py",
      "modified": "2024-02-05T14:30:00Z",
      "permissions": "rw-r--r--"
    },
    {
      "name": "utils",
      "path": "src/utils",
      "type": "directory",
      "item_count": 5
    }
  ]
}
```

**Implementation Approach**:

```python
# Example implementation
from pathlib import Path
import os
from datetime import datetime

def file_list(path, recursive=False, pattern=None, include_hidden=False, 
              max_depth=None, file_types=None):
    base_path = Path(path)
    
    if not base_path.exists():
        return {
            "path": path,
            "success": False,
            "error": "Path does not exist"
        }
    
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
        
        # Filter by type
        if file_types and item_type not in file_types:
            continue
        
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
    
    return {
        "path": path,
        "total_files": total_files,
        "total_directories": total_dirs,
        "files": files
    }
```

**Libraries**: Built-in `pathlib` module

---

## 11. file_read

**Purpose**: Read the contents of a file.

**Parameters**:
- `path` (string, required): Path to file to read
- `encoding` (string, optional): File encoding (default: "utf-8")
- `binary` (boolean, optional): Read as binary (default: False)
- `line_range` (array, optional): Read specific line range [start, end]
- `max_size_mb` (integer, optional): Maximum file size to read (safety)

**Returns**:
```json
{
  "path": "src/main.py",
  "success": true,
  "content": "import os\nfrom flask import Flask...",
  "lines": 150,
  "size_bytes": 4096,
  "encoding": "utf-8"
}
```

**Implementation Approach**:

```python
# Example implementation
from pathlib import Path

def file_read(path, encoding="utf-8", binary=False, line_range=None, max_size_mb=10):
    file_path = Path(path)
    
    if not file_path.exists():
        return {
            "path": path,
            "success": False,
            "error": "File does not exist"
        }
    
    # Check file size
    size_bytes = file_path.stat().st_size
    if size_bytes > max_size_mb * 1024 * 1024:
        return {
            "path": path,
            "success": False,
            "error": f"File too large ({size_bytes} bytes > {max_size_mb}MB limit)"
        }
    
    try:
        if binary:
            with open(file_path, 'rb') as f:
                content = f.read()
            return {
                "path": path,
                "success": True,
                "content": content,
                "size_bytes": size_bytes,
                "binary": True
            }
        else:
            with open(file_path, 'r', encoding=encoding) as f:
                if line_range:
                    lines = f.readlines()
                    start, end = line_range
                    content = ''.join(lines[start:end])
                    total_lines = len(lines)
                else:
                    content = f.read()
                    total_lines = content.count('\n') + 1
            
            return {
                "path": path,
                "success": True,
                "content": content,
                "lines": total_lines,
                "size_bytes": size_bytes,
                "encoding": encoding
            }
    
    except Exception as e:
        return {
            "path": path,
            "success": False,
            "error": str(e)
        }
```

**Libraries**: Built-in `pathlib` module

---

## 12. file_search

**Purpose**: Search for files by name pattern across directory trees.

**Parameters**:
- `pattern` (string, required): File name pattern (supports wildcards)
- `path` (string, optional): Starting directory (default: ".")
- `case_sensitive` (boolean, optional): Case-sensitive search (default: False)
- `regex` (boolean, optional): Treat pattern as regex (default: False)
- `max_results` (integer, optional): Maximum results to return
- `exclude_dirs` (array, optional): Directories to exclude (e.g., ["node_modules", ".git"])

**Returns**:
```json
{
  "pattern": "test_*.py",
  "search_path": ".",
  "total_found": 15,
  "results": [
    {
      "name": "test_auth.py",
      "path": "./tests/test_auth.py",
      "size": 2048,
      "modified": "2024-02-05T14:30:00Z"
    }
  ],
  "execution_time": 0.5
}
```

**Implementation Approach**:

**Use Existing Tools**: `fd` (modern alternative to `find`), or built-in `pathlib`

```python
# Example implementation
from pathlib import Path
import fnmatch
import re
import time

def file_search(pattern, path=".", case_sensitive=False, regex=False, 
                max_results=None, exclude_dirs=None):
    start_time = time.time()
    base_path = Path(path)
    results = []
    exclude_dirs = exclude_dirs or ['.git', 'node_modules', '__pycache__', '.venv']
    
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
    
    return {
        "pattern": pattern,
        "search_path": path,
        "total_found": len(results),
        "results": results,
        "execution_time": time.time() - start_time
    }
```

**Alternative using `fd` command**:
```python
def file_search_fd(pattern, path=".", max_results=None):
    import subprocess
    
    cmd = ['fd', pattern, path, '--type', 'f']
    if max_results:
        cmd.extend(['--max-results', str(max_results)])
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    files = result.stdout.strip().split('\n')
    
    return {
        "pattern": pattern,
        "total_found": len(files),
        "results": [{"path": f} for f in files if f]
    }
```

**Libraries**:
- Built-in: `pathlib`, `fnmatch`, `re`
- Optional: Install `fd-find` command-line tool for faster searching

---

## 13. file_write

**Purpose**: Write content to an existing file or create it if it doesn't exist.

**Parameters**:
- `path` (string, required): Path to file
- `content` (string, required): Content to write
- `mode` (string, optional): Write mode - "overwrite", "append", "insert" (default: "overwrite")
- `encoding` (string, optional): File encoding (default: "utf-8")
- `create_backup` (boolean, optional): Create backup before writing (default: False)
- `line_number` (integer, optional): For insert mode, line to insert at

**Returns**:
```json
{
  "path": "src/config.py",
  "success": true,
  "bytes_written": 512,
  "mode": "overwrite",
  "backup_created": "src/config.py.bak",
  "previous_size": 480,
  "new_size": 512
}
```

**Implementation Approach**:

```python
# Example implementation
from pathlib import Path
import shutil

def file_write(path, content, mode="overwrite", encoding="utf-8", 
               create_backup=False, line_number=None):
    file_path = Path(path)
    
    # Get previous size if file exists
    previous_size = file_path.stat().st_size if file_path.exists() else 0
    
    # Create backup if requested
    backup_path = None
    if create_backup and file_path.exists():
        backup_path = f"{path}.bak"
        shutil.copy2(file_path, backup_path)
    
    try:
        if mode == "overwrite":
            with open(file_path, 'w', encoding=encoding) as f:
                bytes_written = f.write(content)
        
        elif mode == "append":
            with open(file_path, 'a', encoding=encoding) as f:
                bytes_written = f.write(content)
        
        elif mode == "insert" and line_number is not None:
            if file_path.exists():
                with open(file_path, 'r', encoding=encoding) as f:
                    lines = f.readlines()
                
                lines.insert(line_number, content + '\n')
                
                with open(file_path, 'w', encoding=encoding) as f:
                    bytes_written = f.write(''.join(lines))
            else:
                with open(file_path, 'w', encoding=encoding) as f:
                    bytes_written = f.write(content)
        
        new_size = file_path.stat().st_size
        
        return {
            "path": path,
            "success": True,
            "bytes_written": bytes_written,
            "mode": mode,
            "backup_created": backup_path,
            "previous_size": previous_size,
            "new_size": new_size
        }
    
    except Exception as e:
        # Restore backup if write failed
        if backup_path and Path(backup_path).exists():
            shutil.copy2(backup_path, file_path)
        
        return {
            "path": path,
            "success": False,
            "error": str(e),
            "backup_restored": backup_path is not None
        }
```

**Libraries**: Built-in `pathlib` and `shutil` modules

---

## 14. generate_docs

**Purpose**: Generate documentation from source code using docstrings, comments, and code structure.

**Parameters**:
- `path` (string, required): Path to code file or directory
- `format` (string, optional): Output format - "markdown", "html", "rst", "json" (default: "markdown")
- `output_path` (string, optional): Where to save generated docs
- `include_private` (boolean, optional): Include private methods (default: False)
- `style` (string, optional): Documentation style - "google", "numpy", "sphinx" (default: "auto-detect")

**Returns**:
```json
{
  "source_path": "src/",
  "output_path": "docs/api.md",
  "format": "markdown",
  "files_processed": 15,
  "functions_documented": 45,
  "classes_documented": 12,
  "modules_documented": 5,
  "success": true
}
```

**Implementation Approach**:

**Use Existing Libraries**:
- **Python**: `pdoc`, `Sphinx`, `pydoc`, `mkdocs`
- **JavaScript**: `JSDoc`, `TypeDoc`, `documentation.js`
- **General**: `Doxygen` (multi-language)

```python
# Example implementation using pdoc
import subprocess
import ast
from pathlib import Path

def generate_docs(path, format="markdown", output_path=None, 
                  include_private=False, style="auto-detect"):
    
    # Using pdoc for Python
    if format == "markdown":
        cmd = ['pdoc', '--markdown', path]
        if output_path:
            cmd.extend(['--output-dir', output_path])
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            return {
                "source_path": path,
                "output_path": output_path,
                "format": format,
                "success": True
            }
    
    # Alternative: Manual extraction
    elif format == "json":
        docs = extract_documentation(path, include_private)
        
        if output_path:
            import json
            with open(output_path, 'w') as f:
                json.dump(docs, f, indent=2)
        
        return {
            "source_path": path,
            "output_path": output_path,
            "format": format,
            "documentation": docs,
            "success": True
        }

def extract_documentation(file_path, include_private=False):
    """Extract documentation using AST parsing"""
    with open(file_path, 'r') as f:
        tree = ast.parse(f.read())
    
    docs = {
        "module": ast.get_docstring(tree),
        "functions": [],
        "classes": []
    }
    
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            if not include_private and node.name.startswith('_'):
                continue
            
            docs["functions"].append({
                "name": node.name,
                "docstring": ast.get_docstring(node),
                "args": [arg.arg for arg in node.args.args],
                "line": node.lineno
            })
        
        elif isinstance(node, ast.ClassDef):
            if not include_private and node.name.startswith('_'):
                continue
            
            docs["classes"].append({
                "name": node.name,
                "docstring": ast.get_docstring(node),
                "methods": extract_methods(node, include_private),
                "line": node.lineno
            })
    
    return docs
```

**Libraries to Install**:
- `pip install pdoc sphinx mkdocs`
- `npm install jsdoc typedoc`

---

## 15. grep

**Purpose**: Search for text patterns within files (similar to Unix grep command).

**Parameters**:
- `pattern` (string, required): Text pattern or regex to search for
- `path` (string, optional): File or directory to search (default: ".")
- `regex` (boolean, optional): Treat pattern as regex (default: False)
- `case_sensitive` (boolean, optional): Case-sensitive search (default: False)
- `whole_word` (boolean, optional): Match whole words only (default: False)
- `context_lines` (integer, optional): Show N lines before/after match
- `file_pattern` (string, optional): Only search files matching pattern (e.g., "*.py")
- `exclude_dirs` (array, optional): Directories to exclude

**Returns**:
```json
{
  "pattern": "def authenticate",
  "search_path": "src/",
  "total_matches": 5,
  "files_searched": 25,
  "files_with_matches": 3,
  "matches": [
    {
      "file": "src/auth/login.py",
      "line_number": 45,
      "line": "def authenticate(username, password):",
      "context_before": ["    # User authentication", "    "],
      "context_after": ["        user = User.find(username)", "        if user:"]
    }
  ],
  "execution_time": 0.15
}
```

**Implementation Approach**:

**Use Existing Tools**: `ripgrep` (`rg`), `ag` (The Silver Searcher), or Python implementation

```python
# Example implementation using ripgrep
import subprocess
import json

def grep_with_ripgrep(pattern, path=".", case_sensitive=False, 
                      context_lines=0, file_pattern=None):
    cmd = ['rg', '--json']
    
    if not case_sensitive:
        cmd.append('-i')
    
    if context_lines:
        cmd.extend(['-C', str(context_lines)])
    
    if file_pattern:
        cmd.extend(['-g', file_pattern])
    
    cmd.extend([pattern, path])
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    matches = []
    for line in result.stdout.strip().split('\n'):
        if line:
            match_data = json.loads(line)
            if match_data['type'] == 'match':
                matches.append({
                    "file": match_data['data']['path']['text'],
                    "line_number": match_data['data']['line_number'],
                    "line": match_data['data']['lines']['text']
                })
    
    return {
        "pattern": pattern,
        "total_matches": len(matches),
        "matches": matches
    }
```

**Python-only implementation**:
```python
import re
from pathlib import Path

def grep(pattern, path=".", regex=False, case_sensitive=False, 
         context_lines=0, file_pattern="*", exclude_dirs=None):
    
    exclude_dirs = exclude_dirs or ['.git', 'node_modules', '__pycache__']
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
            # Skip files that can't be read
            continue
    
    return {
        "pattern": pattern,
        "search_path": path,
        "total_matches": len(matches),
        "files_searched": files_searched,
        "files_with_matches": len(files_with_matches),
        "matches": matches
    }
```

**Recommended Tool**: Install `ripgrep` for much faster searching
```bash
# Ubuntu/Debian
apt-get install ripgrep

# macOS
brew install ripgrep

# Or use in Python
pip install ripgrepy  # Python wrapper for ripgrep
```

---

## 16. run_debugger

**Purpose**: Run a debugger on failing code to help diagnose issues.

**Parameters**:
- `file_path` (string, required): Path to file to debug
- `breakpoint_line` (integer, optional): Line number to set breakpoint
- `function_name` (string, optional): Function to debug
- `args` (array, optional): Arguments to pass to the script
- `debugger_type` (string, optional): "pdb", "ipdb", "pudb" (default: "pdb")

**Returns**:
```json
{
  "file": "src/auth.py",
  "breakpoint_line": 45,
  "debugger_output": "...",
  "stack_trace": [
    {
      "file": "src/auth.py",
      "line": 45,
      "function": "authenticate",
      "code": "user = User.find(username)"
    }
  ],
  "variables": {
    "username": "john@example.com",
    "password": "***",
    "user": null
  },
  "error": "AttributeError: 'NoneType' object has no attribute 'verify_password'"
}
```

**Implementation Approach**:

**Use Existing Debuggers**:
- **Python**: `pdb` (built-in), `ipdb` (improved), `pudb` (visual), `pdbpp`
- **JavaScript**: `node --inspect`, Chrome DevTools
- **VS Code**: Debug Adapter Protocol (DAP)

```python
# Example implementation using pdb
import pdb
import sys
import io
from contextlib import redirect_stdout, redirect_stderr

def run_debugger(file_path, breakpoint_line=None, args=None, debugger_type="pdb"):
    # Read the file
    with open(file_path, 'r') as f:
        code = f.read()
    
    # Compile the code
    compiled_code = compile(code, file_path, 'exec')
    
    # Set up environment
    global_vars = {'__name__': '__main__', '__file__': file_path}
    if args:
        sys.argv = [file_path] + args
    
    # Capture output
    stdout_capture = io.StringIO()
    stderr_capture = io.StringIO()
    
    try:
        # Run with debugger
        if debugger_type == "pdb":
            debugger = pdb.Pdb()
            
            if breakpoint_line:
                debugger.set_break(file_path, breakpoint_line)
            
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                debugger.run(compiled_code, global_vars, global_vars)
        
        return {
            "file": file_path,
            "success": True,
            "debugger_output": stdout_capture.getvalue(),
            "stderr": stderr_capture.getvalue()
        }
    
    except Exception as e:
        import traceback
        
        # Extract stack trace
        tb = traceback.extract_tb(e.__traceback__)
        stack_trace = [
            {
                "file": frame.filename,
                "line": frame.lineno,
                "function": frame.name,
                "code": frame.line
            }
            for frame in tb
        ]
        
        return {
            "file": file_path,
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__,
            "stack_trace": stack_trace,
            "debugger_output": stdout_capture.getvalue()
        }
```

**Alternative: Using Python's trace module**:
```python
import trace
import sys

def run_with_trace(file_path):
    tracer = trace.Trace(
        count=False,
        trace=True,
        tracedirs=[sys.prefix, sys.exec_prefix]
    )
    
    with open(file_path) as f:
        code = f.read()
    
    tracer.run(code)
```

**Libraries to Install**:
- `pip install ipdb pudb pdbpp` (enhanced Python debuggers)

---

## 17. run_in_virtualenv

**Purpose**: Execute commands within a Python virtual environment.

**Parameters**:
- `command` (string, required): Command to execute
- `venv_path` (string, optional): Path to virtual environment (default: ".venv")
- `create_if_missing` (boolean, optional): Create venv if it doesn't exist (default: False)
- `python_version` (string, optional): Python version for new venv (e.g., "3.11")
- `requirements` (array, optional): Packages to install before running command

**Returns**:
```json
{
  "command": "python -m pytest",
  "venv_path": ".venv",
  "venv_existed": true,
  "exit_code": 0,
  "stdout": "collected 25 items...",
  "stderr": "",
  "python_version": "3.11.5",
  "packages_installed": ["pytest==7.4.0"],
  "success": true
}
```

**Implementation Approach**:

```python
# Example implementation
import subprocess
import sys
from pathlib import Path
import platform

def run_in_virtualenv(command, venv_path=".venv", create_if_missing=False,
                      python_version=None, requirements=None):
    venv_path = Path(venv_path)
    venv_existed = venv_path.exists()
    
    # Create venv if needed
    if not venv_existed and create_if_missing:
        python_cmd = python_version if python_version else sys.executable
        subprocess.run([python_cmd, '-m', 'venv', str(venv_path)], check=True)
    
    if not venv_path.exists():
        return {
            "command": command,
            "success": False,
            "error": f"Virtual environment not found at {venv_path}"
        }
    
    # Determine activation script and python executable
    if platform.system() == "Windows":
        activate_script = venv_path / "Scripts" / "activate.bat"
        python_exe = venv_path / "Scripts" / "python.exe"
        pip_exe = venv_path / "Scripts" / "pip.exe"
    else:
        activate_script = venv_path / "bin" / "activate"
        python_exe = venv_path / "bin" / "python"
        pip_exe = venv_path / "bin" / "pip"
    
    # Install requirements if provided
    packages_installed = []
    if requirements:
        for package in requirements:
            result = subprocess.run(
                [str(pip_exe), 'install', package],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                packages_installed.append(package)
    
    # Get Python version
    version_result = subprocess.run(
        [str(python_exe), '--version'],
        capture_output=True,
        text=True
    )
    python_version = version_result.stdout.strip()
    
    # Execute command in virtualenv
    if platform.system() == "Windows":
        full_command = f'"{activate_script}" && {command}'
        shell = True
    else:
        full_command = f'source "{activate_script}" && {command}'
        shell = True
    
    result = subprocess.run(
        full_command,
        shell=shell,
        capture_output=True,
        text=True,
        executable='/bin/bash' if platform.system() != "Windows" else None
    )
    
    return {
        "command": command,
        "venv_path": str(venv_path),
        "venv_existed": venv_existed,
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "python_version": python_version,
        "packages_installed": packages_installed,
        "success": result.returncode == 0
    }
```

**Libraries**: Built-in `venv` module (Python 3.3+)

---

## 18. run_linter

**Purpose**: Run code linters to check style, find bugs, and enforce best practices.

**Parameters**:
- `path` (string, required): File or directory to lint
- `linter` (string, optional): Specific linter - "auto-detect", "pylint", "flake8", "eslint", "rubocop" (default: "auto-detect")
- `config_file` (string, optional): Path to linter configuration file
- `fix` (boolean, optional): Auto-fix issues when possible (default: False)
- `strict` (boolean, optional): Use strict mode (default: False)

**Returns**:
```json
{
  "path": "src/",
  "linter": "pylint",
  "score": 8.5,
  "total_issues": 12,
  "issues": [
    {
      "file": "src/auth.py",
      "line": 45,
      "column": 10,
      "severity": "warning",
      "code": "W0612",
      "message": "Unused variable 'temp'",
      "rule": "unused-variable",
      "fixable": true
    },
    {
      "file": "src/utils.py",
      "line": 23,
      "severity": "error",
      "code": "E1101",
      "message": "Module 'os' has no 'path2' member",
      "rule": "no-member",
      "fixable": false
    }
  ],
  "files_checked": 15,
  "fixed_issues": 5,
  "success": true
}
```

**Implementation Approach**:

**Use Existing Linters**:
- **Python**: `pylint`, `flake8`, `black` (formatter), `ruff` (modern, fast)
- **JavaScript**: `eslint`, `prettier` (formatter)
- **TypeScript**: `tslint`, `eslint`
- **Go**: `golint`, `staticcheck`
- **Ruby**: `rubocop`
- **Multi-language**: `pre-commit` hooks

```python
# Example implementation supporting multiple linters
import subprocess
import json
from pathlib import Path

def run_linter(path, linter="auto-detect", config_file=None, fix=False, strict=False):
    # Auto-detect linter based on file type
    if linter == "auto-detect":
        linter = detect_linter(path)
    
    if linter == "pylint":
        return run_pylint(path, config_file, strict)
    elif linter == "flake8":
        return run_flake8(path, config_file)
    elif linter == "ruff":
        return run_ruff(path, fix)
    elif linter == "eslint":
        return run_eslint(path, config_file, fix)
    else:
        return {"success": False, "error": f"Unsupported linter: {linter}"}

def run_pylint(path, config_file=None, strict=False):
    cmd = ['pylint', path, '--output-format=json']
    
    if config_file:
        cmd.extend(['--rcfile', config_file])
    
    if strict:
        cmd.append('--fail-under=10.0')
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    try:
        issues = json.loads(result.stdout)
    except json.JSONDecodeError:
        issues = []
    
    # Parse issues
    formatted_issues = [
        {
            "file": issue['path'],
            "line": issue['line'],
            "column": issue['column'],
            "severity": issue['type'],
            "code": issue['symbol'],
            "message": issue['message'],
            "fixable": False  # pylint doesn't auto-fix
        }
        for issue in issues
    ]
    
    return {
        "path": path,
        "linter": "pylint",
        "total_issues": len(formatted_issues),
        "issues": formatted_issues,
        "success": result.returncode == 0
    }

def run_ruff(path, fix=False):
    """Ruff is a modern, fast Python linter written in Rust"""
    cmd = ['ruff', 'check', path, '--output-format=json']
    
    if fix:
        cmd.append('--fix')
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    try:
        issues = json.loads(result.stdout)
    except json.JSONDecodeError:
        issues = []
    
    formatted_issues = [
        {
            "file": issue['filename'],
            "line": issue['location']['row'],
            "column": issue['location']['column'],
            "severity": "error",
            "code": issue['code'],
            "message": issue['message'],
            "fixable": issue.get('fix') is not None
        }
        for issue in issues
    ]
    
    return {
        "path": path,
        "linter": "ruff",
        "total_issues": len(formatted_issues),
        "issues": formatted_issues,
        "success": result.returncode == 0
    }

def run_eslint(path, config_file=None, fix=False):
    cmd = ['eslint', path, '--format=json']
    
    if config_file:
        cmd.extend(['--config', config_file])
    
    if fix:
        cmd.append('--fix')
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"success": False, "error": "Failed to parse eslint output"}
    
    all_issues = []
    for file_result in data:
        for message in file_result.get('messages', []):
            all_issues.append({
                "file": file_result['filePath'],
                "line": message['line'],
                "column": message['column'],
                "severity": message['severity'],  # 1=warning, 2=error
                "code": message['ruleId'],
                "message": message['message'],
                "fixable": message.get('fix') is not None
            })
    
    return {
        "path": path,
        "linter": "eslint",
        "total_issues": len(all_issues),
        "issues": all_issues,
        "success": result.returncode == 0
    }

def detect_linter(path):
    """Auto-detect appropriate linter based on file types"""
    path_obj = Path(path)
    
    # Check for Python files
    if path_obj.suffix == '.py' or any(Path(path).rglob('*.py')):
        # Prefer ruff (faster) over pylint
        if subprocess.run(['which', 'ruff'], capture_output=True).returncode == 0:
            return 'ruff'
        return 'pylint'
    
    # Check for JavaScript/TypeScript
    if path_obj.suffix in ['.js', '.jsx', '.ts', '.tsx'] or any(Path(path).rglob('*.js')):
        return 'eslint'
    
    # Check for Ruby
    if path_obj.suffix == '.rb':
        return 'rubocop'
    
    return 'pylint'  # default fallback
```

**Libraries to Install**:
- `pip install pylint flake8 ruff black`
- `npm install -g eslint prettier`
- `gem install rubocop`

---

## 19. run_security_scan

**Purpose**: Scan code for security vulnerabilities, insecure patterns, and potential exploits.

**Parameters**:
- `path` (string, optional): Path to scan (default: ".")
- `scanner` (string, optional): "auto-detect", "bandit", "safety", "snyk", "semgrep" (default: "auto-detect")
- `severity_threshold` (string, optional): Minimum severity to report - "low", "medium", "high" (default: "medium")
- `include_dependencies` (boolean, optional): Scan dependencies for known vulnerabilities (default: True)
- `output_format` (string, optional): "json", "html", "sarif" (default: "json")

**Returns**:
```json
{
  "path": ".",
  "scanner": "bandit",
  "scan_time": "2024-02-05T14:30:00Z",
  "total_issues": 8,
  "severity_breakdown": {
    "high": 2,
    "medium": 3,
    "low": 3
  },
  "vulnerabilities": [
    {
      "file": "src/auth.py",
      "line": 67,
      "severity": "high",
      "confidence": "high",
      "type": "sql_injection",
      "code": "B608",
      "message": "Possible SQL injection vector through string-based query construction",
      "recommendation": "Use parameterized queries or an ORM",
      "cwe": "CWE-89",
      "affected_code": "query = f\"SELECT * FROM users WHERE id={user_id}\""
    },
    {
      "file": "src/crypto.py",
      "line": 23,
      "severity": "high",
      "confidence": "high",
      "type": "weak_crypto",
      "code": "B303",
      "message": "Use of insecure MD5 hash function",
      "recommendation": "Use SHA-256 or bcrypt for password hashing"
    }
  ],
  "dependency_vulnerabilities": [
    {
      "package": "requests",
      "version": "2.25.0",
      "vulnerability": "CVE-2021-33503",
      "severity": "medium",
      "fixed_in": "2.27.0",
      "description": "Catastrophic backtracking in URL parsing"
    }
  ],
  "report_path": "security_report.html"
}
```

**Implementation Approach**:

**Use Existing Security Tools**:
- **Python**: `bandit` (code), `safety` (dependencies), `pip-audit`
- **JavaScript**: `npm audit`, `snyk`, `retire.js`
- **Multi-language**: `semgrep`, `CodeQL`, `Trivy`
- **Containers**: `trivy`, `grype`

```python
# Example implementation using multiple security scanners
import subprocess
import json
from datetime import datetime

def run_security_scan(path=".", scanner="auto-detect", severity_threshold="medium",
                      include_dependencies=True, output_format="json"):
    
    if scanner == "auto-detect":
        scanner = detect_security_scanner(path)
    
    results = {
        "path": path,
        "scanner": scanner,
        "scan_time": datetime.now().isoformat(),
        "vulnerabilities": [],
        "dependency_vulnerabilities": []
    }
    
    # Run code scanner (Bandit for Python)
    if scanner == "bandit":
        code_vulns = run_bandit(path, severity_threshold, output_format)
        results["vulnerabilities"] = code_vulns
    
    elif scanner == "semgrep":
        code_vulns = run_semgrep(path, severity_threshold)
        results["vulnerabilities"] = code_vulns
    
    # Run dependency scanner
    if include_dependencies:
        dep_vulns = scan_dependencies(path)
        results["dependency_vulnerabilities"] = dep_vulns
    
    # Calculate severity breakdown
    results["severity_breakdown"] = calculate_severity_breakdown(
        results["vulnerabilities"]
    )
    results["total_issues"] = len(results["vulnerabilities"])
    
    return results

def run_bandit(path, severity_threshold="medium", output_format="json"):
    """Run Bandit security scanner for Python code"""
    severity_map = {"low": "LOW", "medium": "MEDIUM", "high": "HIGH"}
    
    cmd = [
        'bandit',
        '-r', path,
        '-f', 'json',
        '-ll'  # Only show issues of level LOW or higher
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []
    
    vulnerabilities = []
    for issue in data.get('results', []):
        severity = issue['issue_severity'].lower()
        
        # Filter by severity threshold
        severity_levels = ['low', 'medium', 'high']
        if severity_levels.index(severity) < severity_levels.index(severity_threshold):
            continue
        
        vulnerabilities.append({
            "file": issue['filename'],
            "line": issue['line_number'],
            "severity": severity,
            "confidence": issue['issue_confidence'].lower(),
            "type": issue['test_name'],
            "code": issue['test_id'],
            "message": issue['issue_text'],
            "affected_code": issue['code']
        })
    
    return vulnerabilities

def run_semgrep(path, severity_threshold="medium"):
    """Run Semgrep security scanner (multi-language)"""
    cmd = [
        'semgrep',
        '--config=auto',  # Auto-detect rules
        '--json',
        path
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []
    
    vulnerabilities = []
    for finding in data.get('results', []):
        vulnerabilities.append({
            "file": finding['path'],
            "line": finding['start']['line'],
            "severity": finding['extra']['severity'],
            "type": finding['check_id'],
            "message": finding['extra']['message'],
            "affected_code": finding['extra'].get('lines', '')
        })
    
    return vulnerabilities

def scan_dependencies(path):
    """Scan dependencies for known vulnerabilities"""
    dep_vulns = []
    
    # Check for Python requirements
    if Path(path).joinpath('requirements.txt').exists():
        dep_vulns.extend(scan_python_dependencies(path))
    
    # Check for Node.js packages
    if Path(path).joinpath('package.json').exists():
        dep_vulns.extend(scan_npm_dependencies(path))
    
    return dep_vulns

def scan_python_dependencies(path):
    """Use pip-audit or safety to check Python dependencies"""
    cmd = ['pip-audit', '--format=json']
    
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=path)
    
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []
    
    vulnerabilities = []
    for vuln in data.get('vulnerabilities', []):
        vulnerabilities.append({
            "package": vuln['name'],
            "version": vuln['version'],
            "vulnerability": vuln['id'],
            "severity": vuln.get('severity', 'unknown'),
            "fixed_in": vuln.get('fix_versions', []),
            "description": vuln.get('description', '')
        })
    
    return vulnerabilities

def scan_npm_dependencies(path):
    """Use npm audit to check JavaScript dependencies"""
    cmd = ['npm', 'audit', '--json']
    
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=path)
    
    try:
        data = json.loads(result.stdout)
    except json.JSONDecodeError:
        return []
    
    vulnerabilities = []
    for vuln_id, vuln in data.get('vulnerabilities', {}).items():
        vulnerabilities.append({
            "package": vuln['name'],
            "version": vuln.get('range', 'unknown'),
            "vulnerability": vuln_id,
            "severity": vuln['severity'],
            "description": vuln.get('via', [{}])[0].get('title', '')
        })
    
    return vulnerabilities

def calculate_severity_breakdown(vulnerabilities):
    """Calculate count by severity"""
    breakdown = {"high": 0, "medium": 0, "low": 0}
    for vuln in vulnerabilities:
        severity = vuln.get('severity', 'low')
        if severity in breakdown:
            breakdown[severity] += 1
    return breakdown

def detect_security_scanner(path):
    """Auto-detect appropriate security scanner"""
    # Check for Python
    if any(Path(path).rglob('*.py')):
        return 'bandit'
    
    # Default to semgrep (multi-language)
    return 'semgrep'
```

**Libraries to Install**:
- `pip install bandit safety pip-audit`
- `npm install -g snyk`
- `brew install semgrep` or `pip install semgrep`

---

## 20. run_tests

**Purpose**: Execute test suites and return results.

**Parameters**:
- `test_path` (string, optional): Path to tests (default: "tests/")
- `framework` (string, optional): Test framework - "auto-detect", "pytest", "unittest", "jest", "mocha" (default: "auto-detect")
- `pattern` (string, optional): Test file pattern (e.g., "test_*.py")
- `verbose` (boolean, optional): Verbose output (default: False)
- `coverage` (boolean, optional): Collect coverage (default: False)
- `parallel` (boolean, optional): Run tests in parallel (default: False)
- `stop_on_failure` (boolean, optional): Stop on first failure (default: False)

**Returns**:
```json
{
  "framework": "pytest",
  "test_path": "tests/",
  "total_tests": 45,
  "passed": 42,
  "failed": 2,
  "skipped": 1,
  "errors": 0,
  "duration": 5.2,
  "success": false,
  "failures": [
    {
      "test": "tests/test_auth.py::test_login_invalid_password",
      "message": "AssertionError: assert False",
      "traceback": "...",
      "duration": 0.05
    }
  ],
  "coverage": {
    "overall": 87.5,
    "files": [...]
  }
}
```

**Implementation Approach**:

**Use Existing Test Frameworks**:
- **Python**: `pytest`, `unittest`, `nose2`
- **JavaScript**: `jest`, `mocha`, `jasmine`, `vitest`
- **Go**: `go test`
- **Ruby**: `rspec`, `minitest`

```python
# Example implementation supporting multiple test frameworks
import subprocess
import json
import xml.etree.ElementTree as ET
from pathlib import Path

def run_tests(test_path="tests/", framework="auto-detect", pattern=None,
              verbose=False, coverage=False, parallel=False, stop_on_failure=False):
    
    if framework == "auto-detect":
        framework = detect_test_framework(test_path)
    
    if framework == "pytest":
        return run_pytest(test_path, pattern, verbose, coverage, parallel, stop_on_failure)
    elif framework == "jest":
        return run_jest(test_path, coverage, verbose)
    elif framework == "unittest":
        return run_unittest(test_path, pattern, verbose)
    else:
        return {"success": False, "error": f"Unsupported framework: {framework}"}

def run_pytest(test_path, pattern=None, verbose=False, coverage=False, 
               parallel=False, stop_on_failure=False):
    """Run pytest tests"""
    cmd = ['pytest', test_path, '--tb=short', '--json-report', '--json-report-file=test_results.json']
    
    if pattern:
        cmd.extend(['-k', pattern])
    
    if verbose:
        cmd.append('-v')
    
    if coverage:
        cmd.extend(['--cov', '--cov-report=json'])
    
    if parallel:
        cmd.extend(['-n', 'auto'])  # Requires pytest-xdist
    
    if stop_on_failure:
        cmd.append('-x')
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # Parse JSON report
    try:
        with open('test_results.json', 'r') as f:
            data = json.load(f)
        
        summary = data['summary']
        
        failures = []
        for test in data.get('tests', []):
            if test['outcome'] == 'failed':
                failures.append({
                    "test": test['nodeid'],
                    "message": test['call']['longrepr'],
                    "duration": test['call']['duration']
                })
        
        test_results = {
            "framework": "pytest",
            "test_path": test_path,
            "total_tests": summary['total'],
            "passed": summary.get('passed', 0),
            "failed": summary.get('failed', 0),
            "skipped": summary.get('skipped', 0),
            "errors": summary.get('error', 0),
            "duration": data['duration'],
            "success": summary.get('failed', 0) == 0,
            "failures": failures
        }
        
        # Add coverage if collected
        if coverage and Path('coverage.json').exists():
            with open('coverage.json', 'r') as f:
                cov_data = json.load(f)
                test_results['coverage'] = {
                    "overall": cov_data['totals']['percent_covered']
                }
        
        return test_results
    
    except Exception as e:
        # Fallback to parsing stdout
        return parse_pytest_output(result.stdout, test_path)

def run_jest(test_path, coverage=False, verbose=False):
    """Run Jest tests (JavaScript)"""
    cmd = ['jest', '--json']
    
    if coverage:
        cmd.append('--coverage')
    
    if verbose:
        cmd.append('--verbose')
    
    if test_path != "tests/":
        cmd.append(test_path)
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    try:
        data = json.loads(result.stdout)
        
        return {
            "framework": "jest",
            "test_path": test_path,
            "total_tests": data['numTotalTests'],
            "passed": data['numPassedTests'],
            "failed": data['numFailedTests'],
            "skipped": data['numPendingTests'],
            "duration": data['testResults'][0]['perfStats']['end'] - data['testResults'][0]['perfStats']['start'],
            "success": data['success'],
            "failures": extract_jest_failures(data)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def run_unittest(test_path, pattern=None, verbose=False):
    """Run Python unittest tests"""
    cmd = ['python', '-m', 'unittest', 'discover']
    
    if test_path:
        cmd.extend(['-s', test_path])
    
    if pattern:
        cmd.extend(['-p', pattern])
    
    if verbose:
        cmd.append('-v')
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    # Parse output
    return parse_unittest_output(result.stderr, test_path)

def detect_test_framework(test_path):
    """Auto-detect test framework based on files"""
    test_dir = Path(test_path)
    
    # Check for pytest.ini or setup.cfg with pytest config
    if (test_dir.parent / 'pytest.ini').exists():
        return 'pytest'
    
    # Check for package.json with jest
    package_json = test_dir.parent / 'package.json'
    if package_json.exists():
        with open(package_json) as f:
            data = json.load(f)
            if 'jest' in data.get('devDependencies', {}):
                return 'jest'
    
    # Check for Python test files
    if any(test_dir.rglob('test_*.py')):
        # Default to pytest if installed, otherwise unittest
        if subprocess.run(['which', 'pytest'], capture_output=True).returncode == 0:
            return 'pytest'
        return 'unittest'
    
    # Check for JavaScript test files
    if any(test_dir.rglob('*.test.js')):
        return 'jest'
    
    return 'pytest'  # default

def parse_pytest_output(output, test_path):
    """Parse pytest text output as fallback"""
    # Basic parsing of pytest output
    lines = output.split('\n')
    
    # Look for summary line
    for line in lines:
        if 'passed' in line or 'failed' in line:
            # Parse: "42 passed, 2 failed, 1 skipped in 5.20s"
            import re
            match = re.search(r'(\d+) passed', line)
            passed = int(match.group(1)) if match else 0
            
            match = re.search(r'(\d+) failed', line)
            failed = int(match.group(1)) if match else 0
            
            match = re.search(r'(\d+) skipped', line)
            skipped = int(match.group(1)) if match else 0
            
            match = re.search(r'in ([\d.]+)s', line)
            duration = float(match.group(1)) if match else 0
            
            return {
                "framework": "pytest",
                "test_path": test_path,
                "total_tests": passed + failed + skipped,
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "duration": duration,
                "success": failed == 0
            }
    
    return {"success": False, "error": "Failed to parse test output"}
```

**Libraries to Install**:
- `pip install pytest pytest-json-report pytest-cov pytest-xdist`
- `npm install -g jest`

---

## 21. tree_structure

**Purpose**: Get a tree-like visualization of directory structure.

**Parameters**:
- `path` (string, optional): Directory to visualize (default: ".")
- `max_depth` (integer, optional): Maximum depth to traverse (default: 3)
- `include_files` (boolean, optional): Include files (default: True)
- `include_hidden` (boolean, optional): Include hidden items (default: False)
- `pattern` (string, optional): Filter by pattern (e.g., "*.py")
- `exclude_dirs` (array, optional): Directories to exclude (e.g., ["node_modules", ".git"])
- `format` (string, optional): Output format - "tree", "json", "list" (default: "tree")

**Returns**:
```json
{
  "path": "src/",
  "format": "tree",
  "tree": "src/\n├── models/\n│   ├── user.py\n│   └── post.py\n├── controllers/\n│   └── auth.py\n└── utils/\n    └── helpers.py",
  "structure": {
    "name": "src",
    "type": "directory",
    "children": [
      {
        "name": "models",
        "type": "directory",
        "children": [
          {"name": "user.py", "type": "file", "size": 2048},
          {"name": "post.py", "type": "file", "size": 1024}
        ]
      }
    ]
  },
  "total_directories": 3,
  "total_files": 4
}
```

**Implementation Approach**:

**Use Existing Tools**: `tree` command (Unix), or Python implementation

```python
# Example implementation
from pathlib import Path
from typing import Dict, List, Any

def tree_structure(path=".", max_depth=3, include_files=True, include_hidden=False,
                   pattern=None, exclude_dirs=None, format="tree"):
    exclude_dirs = exclude_dirs or ['.git', 'node_modules', '__pycache__', '.venv']
    
    base_path = Path(path)
    
    # Build structure
    structure = build_tree(
        base_path, 
        max_depth=max_depth,
        include_files=include_files,
        include_hidden=include_hidden,
        pattern=pattern,
        exclude_dirs=exclude_dirs,
        current_depth=0
    )
    
    # Count items
    total_dirs, total_files = count_items(structure)
    
    # Format output
    if format == "tree":
        tree_str = format_as_tree(structure)
        return {
            "path": path,
            "format": "tree",
            "tree": tree_str,
            "structure": structure,
            "total_directories": total_dirs,
            "total_files": total_files
        }
    elif format == "json":
        return {
            "path": path,
            "format": "json",
            "structure": structure,
            "total_directories": total_dirs,
            "total_files": total_files
        }
    else:  # list format
        file_list = flatten_structure(structure)
        return {
            "path": path,
            "format": "list",
            "files": file_list,
            "total_directories": total_dirs,
            "total_files": total_files
        }

def build_tree(path: Path, max_depth: int, include_files: bool, include_hidden: bool,
               pattern: str, exclude_dirs: List[str], current_depth: int) -> Dict[str, Any]:
    """Recursively build tree structure"""
    
    if current_depth >= max_depth:
        return None
    
    node = {
        "name": path.name or str(path),
        "type": "directory" if path.is_dir() else "file",
        "path": str(path)
    }
    
    if path.is_file():
        node["size"] = path.stat().st_size
        return node
    
    # It's a directory
    children = []
    
    try:
        for item in sorted(path.iterdir()):
            # Skip hidden
            if not include_hidden and item.name.startswith('.'):
                continue
            
            # Skip excluded directories
            if item.name in exclude_dirs:
                continue
            
            # Filter by pattern
            if pattern and not item.match(pattern):
                if item.is_file():
                    continue
            
            # Skip files if not including them
            if item.is_file() and not include_files:
                continue
            
            # Recurse
            child = build_tree(
                item,
                max_depth=max_depth,
                include_files=include_files,
                include_hidden=include_hidden,
                pattern=pattern,
                exclude_dirs=exclude_dirs,
                current_depth=current_depth + 1
            )
            
            if child:
                children.append(child)
    
    except PermissionError:
        node["error"] = "Permission denied"
    
    if children:
        node["children"] = children
    
    return node

def format_as_tree(structure: Dict[str, Any], prefix: str = "", is_last: bool = True) -> str:
    """Format structure as tree string"""
    
    if not structure:
        return ""
    
    lines = []
    
    # Current item
    connector = "└── " if is_last else "├── "
    name = structure["name"]
    if structure["type"] == "directory":
        name += "/"
    
    lines.append(prefix + connector + name)
    
    # Children
    children = structure.get("children", [])
    for i, child in enumerate(children):
        is_last_child = (i == len(children) - 1)
        extension = "    " if is_last else "│   "
        child_tree = format_as_tree(child, prefix + extension, is_last_child)
        lines.append(child_tree)
    
    return "\n".join(filter(None, lines))

def count_items(structure: Dict[str, Any]) -> tuple:
    """Count total directories and files"""
    if not structure:
        return 0, 0
    
    dirs = 1 if structure["type"] == "directory" else 0
    files = 1 if structure["type"] == "file" else 0
    
    for child in structure.get("children", []):
        child_dirs, child_files = count_items(child)
        dirs += child_dirs
        files += child_files
    
    return dirs, files

def flatten_structure(structure: Dict[str, Any]) -> List[str]:
    """Convert tree to flat list of paths"""
    paths = []
    
    if structure["type"] == "file":
        paths.append(structure["path"])
    
    for child in structure.get("children", []):
        paths.extend(flatten_structure(child))
    
    return paths
```

**Alternative using `tree` command**:
```python
def tree_structure_command(path=".", max_depth=3, include_files=True):
    """Use system tree command if available"""
    import subprocess
    
    cmd = ['tree', path, '-L', str(max_depth), '--charset', 'ascii']
    
    if not include_files:
        cmd.append('-d')  # directories only
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    return {
        "path": path,
        "format": "tree",
        "tree": result.stdout,
        "success": result.returncode == 0
    }
```

**Libraries**: Built-in `pathlib` module, or install `tree` command

---

## Summary and Recommendations

### Quick Start Installation Commands

**Python Project**:
```bash
pip install radon pylint bandit coverage pytest pytest-cov \
    autoflake isort ruff safety pip-audit pdoc
```

**JavaScript Project**:
```bash
npm install -g eslint prettier jest
```

**System Tools**:
```bash
# Ubuntu/Debian
apt-get install ripgrep fd-find tree

# macOS
brew install ripgrep fd tree semgrep
```

### Implementation Priority

**Tier 1 (Essential)** - Implement first:
1. `file_read`, `file_write`, `file_create` - Basic file operations
2. `execute_command`, `capture_output` - Command execution
3. `file_list`, `file_search` - File discovery
4. `run_tests` - Testing support

**Tier 2 (Important)** - Implement second:
5. `analyze_code` - Code quality
6. `run_linter` - Style checking
7. `grep` - Code search
8. `tree_structure` - Project visualization

**Tier 3 (Advanced)** - Implement last:
9. `analyze_dependencies`, `analyze_imports` - Dependency management
10. `run_security_scan` - Security
11. `coverage_analysis` - Test coverage
12. `generate_docs` - Documentation
13. `run_debugger` - Debugging support

### Notes

- Many tools have existing command-line utilities that can be wrapped
- Consider using subprocess for existing tools rather than reimplementing
- Add proper error handling and timeouts to all subprocess calls
- Implement safety checks for destructive operations
- Cache results where appropriate (e.g., file trees, dependency graphs)
- Consider implementing async versions for I/O-heavy operations