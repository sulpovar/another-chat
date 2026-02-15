# Workflow Chat History Integration

## Overview

Workflows now use the **same chat history system** as regular agents. This means:
- ✅ Workflows see conversation history from regular agent chats
- ✅ Regular agents see conversation history from workflow chats
- ✅ All conversations are stored in a unified `.chat_history.json` file
- ✅ Custom history files are supported via `--history-file`

## How It Works

### Unified History System

Both regular agents and workflows share the same `ChatHistory`:

```
┌─────────────────────────────────────────┐
│     .chat_history.json (Shared)         │
├─────────────────────────────────────────┤
│  [                                      │
│    {"role": "user", "content": "..."},  │
│    {"role": "assistant", "content": "…"},│
│  ]                                      │
└─────────────────────────────────────────┘
           ↓                ↓
    ┌──────────┐      ┌──────────┐
    │  Agent   │      │ Workflow │
    │   Mode   │      │   Mode   │
    └──────────┘      └──────────┘
```

### Workflow State File (Separate)

The workflow state file (`.workflow_state.json`) now **only stores**:
- `workflow_context`: Custom workflow data
- `current_agent`: Last active agent

It **no longer stores** messages (those are in `.chat_history.json`).

## Usage

### Default Behavior

Both agents and workflows use `.chat_history.json`:

```bash
# Regular agent conversation
$ python chat.py
You: My name is Igor
Assistant: Nice to meet you, Igor!

# Switch to workflow - sees previous conversation
$ python chat.py --workflow workflow_echo_simple.yaml
You: What's my name?
Assistant: Echo: What's my name? (You mentioned your name is Igor)
```

### Custom History File

Use different history files for different contexts:

```bash
# Work conversations
python chat.py --history-file work_history.json

# Personal conversations
python chat.py --history-file personal_history.json

# Project-specific workflow
python chat.py --workflow project.yaml --history-file project_history.json
```

### Workflow-Specific Context

Workflows can still maintain workflow-specific data:

```bash
# Workflow uses shared chat history + workflow-specific context
python chat.py --workflow my_workflow.yaml --workflow-state-file workflow_data.json
```

The `--workflow-state-file` stores:
- Workflow context (custom data)
- Current agent state
- NOT messages (those are in chat history)

## Examples

### Example 1: Seamless Transition Between Agent and Workflow

```bash
# Start with regular agent
$ python chat.py
You: I need help with a Python project about data analysis
Assistant: I'd be happy to help! What kind of data analysis?
You: /exit

# Continue with workflow - sees full context
$ python chat.py --workflow workflow_prompt_generator_ai_v3.yaml
You: Generate a prompt for the data analysis project
# Workflow agent sees "Python project about data analysis" from history
```

### Example 2: Multiple Workflows, Shared History

```bash
# Workflow 1: Echo
$ python chat.py --workflow workflow_echo_simple.yaml
You: Hello, I'm testing workflows
Assistant: Echo: Hello, I'm testing workflows

# Workflow 2: Different workflow, same history
$ python chat.py --workflow workflow_echo_dual.yaml
You: What did I say in my last message?
# Both workflows see the shared history
```

### Example 3: Isolated History for Different Projects

```bash
# Project A
python chat.py --workflow analysis.yaml --history-file project_a.json

# Project B
python chat.py --workflow analysis.yaml --history-file project_b.json

# Each has independent history
```

## History Modes with Workflows

Workflows respect the `--mode` parameter:

```bash
# Full history (default)
python chat.py --workflow my.yaml --mode full
# Workflow sees all previous messages

# No history
python chat.py --workflow my.yaml --mode none
# Workflow only sees current message

# Selective history
python chat.py --workflow my.yaml --mode selective
# You choose which messages to include
```

## File Structure

### Chat History File (`.chat_history.json`)

Shared by all agents and workflows:

```json
[
  {
    "role": "user",
    "content": "My name is Igor",
    "timestamp": "2024-01-15T10:30:00"
  },
  {
    "role": "assistant",
    "content": "Nice to meet you, Igor!",
    "timestamp": "2024-01-15T10:30:05"
  },
  {
    "role": "user",
    "content": "Echo my name",
    "timestamp": "2024-01-15T10:31:00"
  },
  {
    "role": "assistant",
    "content": "Echo: Echo my name",
    "timestamp": "2024-01-15T10:31:02"
  }
]
```

### Workflow State File (`.workflow_state.json`)

Workflow-specific data only:

```json
{
  "workflow_context": {
    "custom_data": "value",
    "counters": {"calls": 3}
  },
  "current_agent": "orchestrator"
}
```

## Command Reference

### History File Options

```bash
# Use default history file (.chat_history.json)
python chat.py

# Use custom history file
python chat.py --history-file my_history.json

# Clear history before starting
python chat.py --clear-history

# View history during chat
You: /history
```

### Workflow + History Combinations

```bash
# Workflow with default history
python chat.py --workflow my.yaml

# Workflow with custom history
python chat.py --workflow my.yaml --history-file custom.json

# Workflow with custom history AND workflow state
python chat.py --workflow my.yaml \
  --history-file project_chat.json \
  --workflow-state-file project_workflow.json
```

## Comparison: Before vs After

| Feature | Before | After |
|---------|--------|-------|
| Workflow message storage | `.workflow_state.json` | `.chat_history.json` |
| Agent message storage | `.chat_history.json` | `.chat_history.json` |
| Cross-visibility | ❌ No | ✅ Yes |
| Shared history | ❌ No | ✅ Yes |
| Custom history file | ❌ No | ✅ Yes |
| Workflow context | `.workflow_state.json` | `.workflow_state.json` |

## Benefits

### 1. **Unified Conversation History**
- All conversations in one place
- Easier to review and debug
- Natural conversation flow across modes

### 2. **Context Preservation**
- Switch between agent and workflow seamlessly
- Workflows can reference previous agent conversations
- Agents can reference previous workflow outputs

### 3. **Flexible Organization**
- Use custom history files per project
- Separate personal/work/project conversations
- Easy to archive or share conversation history

### 4. **Consistent Behavior**
- Workflows behave like agents
- Same history modes (full/none/selective)
- Same commands (/history, /clear)

## Testing

Run the test suite to verify chat history integration:

```bash
# Test unified history
python test_workflow_chat_history.py

# Manual test
python chat.py --message "Hello" --one-shot
python chat.py --workflow workflow_echo_simple.yaml --message "Echo previous" --one-shot
cat .chat_history.json  # See both messages
```

## Migration from Old Behavior

If you have existing `.workflow_state.json` files with messages:

### Option 1: Let them coexist
- Old workflow state files will be ignored for messages
- workflow_context will still be loaded
- New messages go to chat history

### Option 2: Migrate messages manually
```python
import json
from pathlib import Path

# Load old workflow state
with open('.workflow_state.json') as f:
    old_state = json.load(f)

# Load current chat history
history_file = Path('.chat_history.json')
if history_file.exists():
    with open(history_file) as f:
        history = json.load(f)
else:
    history = []

# Migrate messages
for msg in old_state.get('messages', []):
    history.append({
        'role': 'user' if msg['type'] == 'human' else 'assistant',
        'content': msg['content'],
        'timestamp': None  # or add timestamp
    })

# Save migrated history
with open('.chat_history.json', 'w') as f:
    json.dump(history, f, indent=2)
```

### Option 3: Start fresh
```bash
# Remove old files
rm .workflow_state.json .chat_history.json

# Start clean
python chat.py --workflow my.yaml
```

## Debugging

Enable debug mode to see history loading:

```bash
python chat.py --workflow my.yaml --debug
```

You'll see:
- `[DEBUG] Starting workflow with N previous messages`
- `[DEBUG] Loaded workflow context from .workflow_state.json`

## Summary

✅ **Workflows now use ChatHistory** - Same as regular agents
✅ **Unified conversation history** - All messages in one place
✅ **Custom history files** - Use `--history-file` for organization
✅ **Backward compatible** - workflow_context still stored separately
✅ **Seamless transitions** - Switch between agent/workflow freely

Workflows are now fully integrated with the chat history system, making them behave consistently with regular agents while preserving workflow-specific features!
