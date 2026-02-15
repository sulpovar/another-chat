# Fresh Session Flags: --fresh-history and --fresh-state

## Overview

Two new command-line flags allow you to start fresh sessions without loading existing history or workflow state:

- `--fresh-history`: Don't load existing chat history from file
- `--fresh-state`: Don't load existing workflow state from file

**Important**: These flags skip **loading** but still **save** new messages/state.

## Flags Explained

### --fresh-history

**What it does:**
- Ignores existing `.chat_history.json` file
- Starts with empty conversation history
- Still saves new messages to history file after execution

**When to use:**
- Testing queries without context
- One-off questions that shouldn't pollute history
- Debugging without previous conversation interference
- Fresh start while keeping history file for later

**Example:**
```bash
# Existing history has 100 messages
python chat.py --fresh-history

# Session starts with empty history
# But new messages are still saved to .chat_history.json
```

### --fresh-state

**What it does:**
- Ignores existing `.workflow_state.json` file
- Starts with empty workflow context
- Still saves new workflow state after execution

**When to use:**
- Testing workflow from scratch
- Debugging workflow without previous context
- Reset workflow state without deleting file
- Fresh workflow run while keeping state file for later

**Example:**
```bash
# Existing workflow state has counters, flags, etc.
python chat.py --workflow my.yaml --fresh-state

# Workflow starts with empty context
# But new state is still saved to .workflow_state.json
```

## Usage Examples

### Example 1: Fresh Chat Without History

```bash
# Normal chat (loads all history)
$ python chat.py
You: What did we discuss yesterday?
Assistant: [Recalls previous conversation...]

# Fresh chat (no history loaded)
$ python chat.py --fresh-history
[INFO] Starting with fresh history (--fresh-history)

You: What did we discuss yesterday?
Assistant: I don't have any previous conversation history...
```

### Example 2: Test Workflow Without State

```bash
# Workflow with accumulated state
$ python chat.py --workflow counter.yaml
# State might have: counter=50, processed_items=[...]

# Fresh workflow run
$ python chat.py --workflow counter.yaml --fresh-state
# State starts fresh: counter=0, processed_items=[]
```

### Example 3: Both Flags for Completely Fresh Session

```bash
# Completely fresh session
python chat.py --workflow my.yaml --fresh-history --fresh-state

# No chat history loaded
# No workflow state loaded
# Clean slate for testing
```

### Example 4: With Custom Files

```bash
# Custom history file, but don't load it
python chat.py --history-file project.json --fresh-history

# Custom workflow state, but don't load it
python chat.py --workflow my.yaml \
  --workflow-state-file state.json \
  --fresh-state
```

### Example 5: One-Shot Testing

```bash
# Test a query without affecting history
python chat.py --message "test query" --fresh-history --one-shot

# Test a workflow without affecting state
python chat.py --workflow test.yaml \
  --message "test input" \
  --fresh-history \
  --fresh-state \
  --one-shot
```

## Comparison with Other Options

| Option | History Loaded? | History Saved? | Use Case |
|--------|----------------|----------------|----------|
| (default) | ✅ Yes | ✅ Yes | Normal conversation |
| `--mode none` | ✅ Yes* | ✅ Yes | Don't send history to model |
| `--fresh-history` | ❌ No | ✅ Yes | Fresh start, keep saving |
| `--clear-history` | ❌ No** | ✅ Yes | Delete old history |

*Loaded but not sent to model
**Deletes history file first

| Option | State Loaded? | State Saved? | Use Case |
|--------|--------------|--------------|----------|
| (default) | ✅ Yes | ✅ Yes | Normal workflow |
| `--fresh-state` | ❌ No | ✅ Yes | Fresh workflow context |
| Delete `.workflow_state.json` | ❌ No | ✅ Yes | Permanent reset |

## Use Cases

### 1. Testing and Development

```bash
# Test without contaminating history
python chat.py --fresh-history --message "test query" --one-shot

# Test workflow from scratch
python chat.py --workflow dev.yaml --fresh-state --debug
```

### 2. One-Off Queries

```bash
# Quick question without history context
python chat.py --fresh-history --message "What time is it in Tokyo?" --one-shot

# Quick workflow run without previous context
python chat.py --workflow quick_task.yaml --fresh-state --one-shot
```

### 3. Debugging

```bash
# Isolate issue by removing history variables
python chat.py --fresh-history --debug

# Isolate workflow issue by removing state variables
python chat.py --workflow buggy.yaml --fresh-state --debug
```

### 4. Fresh Runs While Preserving Data

```bash
# Keep history file intact but start fresh
python chat.py --fresh-history
# History file not deleted, just not loaded

# Keep workflow state file intact but start fresh
python chat.py --workflow my.yaml --fresh-state
# State file not deleted, just not loaded
```

## Behavior Details

### What Gets Saved

Even with `--fresh-history`, new messages are saved:

```bash
$ python chat.py --fresh-history --message "Hello" --one-shot
# .chat_history.json gets: [{"role": "user", "content": "Hello"}, ...]
```

Even with `--fresh-state`, new state is saved:

```bash
$ python chat.py --workflow my.yaml --fresh-state
# .workflow_state.json gets updated with new context
```

### What Gets Ignored

With `--fresh-history`:
- Existing messages in `.chat_history.json` are NOT loaded
- Model doesn't see previous conversation
- But file still exists and gets new messages appended

With `--fresh-state`:
- Existing `workflow_context` in `.workflow_state.json` is NOT loaded
- Workflow starts with empty context
- But file still exists and gets new state written

## Combining with Other Flags

### Debug Mode

```bash
# See what's loaded (or not loaded)
python chat.py --fresh-history --debug
# Output: [INFO] Starting with fresh history (--fresh-history)

python chat.py --workflow my.yaml --fresh-state --debug
# Output: [DEBUG] Skipping workflow state loading (--fresh-state)
```

### History Modes

```bash
# --mode none: Load history but don't send to model
python chat.py --mode none

# --fresh-history: Don't load history at all
python chat.py --fresh-history

# Both: Start fresh AND don't send to model (redundant)
python chat.py --mode none --fresh-history
```

### Clear History

```bash
# Clear then run
python chat.py --clear-history  # Deletes .chat_history.json

# Don't load then run
python chat.py --fresh-history  # Keeps .chat_history.json
```

## Testing

Run the test script:

```bash
python test_no_load_flags.py
```

Tests:
1. ✓ Building normal history
2. ✓ --fresh-history ignores existing history
3. ✓ Workflow builds state normally
4. ✓ --fresh-state ignores existing state
5. ✓ Both flags together
6. ✓ Custom files with no-load flags

## Implementation Details

### ChatHistory Class

```python
class ChatHistory:
    def __init__(self, history_file: str = ".chat_history.json",
                 load_existing: bool = True):
        self.history_file = Path(history_file)
        self.messages: List[Dict] = []
        if load_existing:  # ← Controlled by --fresh-history
            self.load_history()
```

### Workflow State Loading

```python
if workflow_state_file and not no_load_state:  # ← Check flag
    previous_state = load_workflow_state(workflow_state_file)
    # Load context...
elif no_load_state:
    # Skip loading, start fresh
```

## FAQ

**Q: If I use `--fresh-history`, will I lose my history?**
A: No! The history file is not deleted or modified. New messages are still saved to it. You're just not loading old messages for this session.

**Q: What's the difference between `--fresh-history` and `--mode none`?**
A:
- `--fresh-history`: History is not loaded at all (empty)
- `--mode none`: History is loaded but not sent to the model

**Q: Can I use these flags with `--one-shot`?**
A: Yes! Perfect for one-off queries: `python chat.py --message "query" --fresh-history --one-shot`

**Q: Do these flags work with custom files?**
A: Yes! `--fresh-history` works with `--history-file`, and `--fresh-state` works with `--workflow-state-file`

**Q: If I want to permanently delete history, should I use these flags?**
A: No, use `--clear-history` to delete the history file. These flags just skip loading.

## Summary

✅ **--fresh-history**: Start fresh without loading chat history (but still save new messages)
✅ **--fresh-state**: Start fresh without loading workflow state (but still save new state)
✅ **Use together**: Completely fresh session
✅ **Non-destructive**: Files are not deleted, just not loaded
✅ **Perfect for**: Testing, debugging, one-off queries, fresh runs

These flags give you fine-grained control over what gets loaded while preserving your data files for future use!
