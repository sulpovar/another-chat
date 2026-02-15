# Workflow State Persistence

## Overview

Workflows now support state persistence between runs. This allows workflows to maintain conversation history and context across multiple executions, enabling multi-turn conversations with workflow agents.

## How It Works

### State File
- Workflow state is saved to a JSON file after each execution
- The state includes:
  - **messages**: Full conversation history (HumanMessage, AIMessage, SystemMessage)
  - **current_agent**: The last active agent
  - **workflow_context**: Custom context data from the workflow

### State Loading
- Before each workflow execution, the previous state is loaded from file
- The new user message is appended to the existing conversation history
- All workflow agents see the full message history

### State Saving
- After workflow completion, the updated state is saved back to file
- The state file is created automatically if it doesn't exist

## Usage

### Default State File

When using workflows, state is automatically persisted to `.workflow_state.json`:

```bash
# First run - creates .workflow_state.json
python chat.py --workflow workflow_echo_simple.yaml

# Subsequent runs - loads and updates .workflow_state.json
python chat.py --workflow workflow_echo_simple.yaml
```

### Custom State File

Specify a custom state file path:

```bash
# Use a custom state file
python chat.py --workflow my_workflow.yaml --workflow-state-file my_state.json

# Different workflows can have different state files
python chat.py --workflow agent1.yaml --workflow-state-file agent1_state.json
python chat.py --workflow agent2.yaml --workflow-state-file agent2_state.json
```

### One-Shot Mode with State

State persistence works in one-shot mode too:

```bash
# First message
python chat.py --workflow workflow.yaml --message "Hello" --one-shot

# Second message (remembers first)
python chat.py --workflow workflow.yaml --message "What did I say?" --one-shot
```

## State File Format

The state file is JSON with this structure:

```json
{
  "messages": [
    {
      "type": "human",
      "content": "Hello, I am Igor"
    },
    {
      "type": "ai",
      "content": "Echo: Hello, I am Igor"
    },
    {
      "type": "human",
      "content": "What is my name?"
    },
    {
      "type": "ai",
      "content": "Echo: What is my name?"
    }
  ],
  "current_agent": "echo_agent",
  "workflow_context": {}
}
```

### Message Types
- `human`: User messages (HumanMessage)
- `ai`: Assistant/agent responses (AIMessage)
- `system`: System prompts (SystemMessage)

## Examples

### Example 1: Simple Echo with Memory

```bash
# Run 1
$ python chat.py --workflow workflow_echo_simple.yaml --message "My name is Igor" --one-shot
Echo: My name is Igor

# Run 2 - Agent can reference previous messages
$ python chat.py --workflow workflow_echo_simple.yaml --message "What's my name?" --one-shot
Echo: What's my name? (Earlier you said your name is Igor)
```

### Example 2: Multi-Agent Workflow with State

```bash
# Run with dual agent workflow
$ python chat.py --workflow workflow_echo_dual.yaml

You: Hello
Alpha: Hello CONTINUE
Beta: Hello (Alpha said: Alpha: Hello CONTINUE) COMPLETE

You: /exit

# Start new session - state is preserved
$ python chat.py --workflow workflow_echo_dual.yaml

You: What did we talk about?
# Agents can see previous conversation
```

### Example 3: Separate State Files

```bash
# Customer service workflow
python chat.py --workflow customer_service.yaml --workflow-state-file customer_chat.json

# Internal workflow with different state
python chat.py --workflow internal_tools.yaml --workflow-state-file internal_state.json
```

## Clearing State

To start fresh, delete the state file:

```bash
# Remove default state file
rm .workflow_state.json

# Remove custom state file
rm my_state.json
```

Or programmatically:

```python
import os
if os.path.exists('.workflow_state.json'):
    os.remove('.workflow_state.json')
```

## Testing

Run the test script to see state persistence in action:

```bash
python test_workflow_state.py
```

This will:
1. Clean up any existing state
2. Run workflow with first message
3. Show saved state
4. Run workflow with second message
5. Show accumulated state
6. Display final state file contents

## Debugging

Enable debug mode to see state loading/saving:

```bash
python chat.py --workflow workflow.yaml --debug
```

You'll see messages like:
- `[DEBUG] Loaded workflow state with N previous messages`
- `[DEBUG] Workflow state saved to .workflow_state.json`

## Comparison: Workflows vs Regular Agents

| Feature | Regular Agent | Workflow (Before) | Workflow (Now) |
|---------|--------------|-------------------|----------------|
| State persistence | ❌ No | ❌ No | ✅ Yes |
| Chat history | ✅ In-memory only | ❌ Not passed | ✅ File-based |
| Multi-turn conversations | ✅ Yes | ❌ No | ✅ Yes |
| State file | ❌ No | ❌ No | ✅ Yes |

## Implementation Details

### Files Modified

1. **chat.py**
   - Added `--workflow-state-file` argument
   - Added `load_workflow_state()` function
   - Added `save_workflow_state()` function
   - Modified workflow invocation to load/save state

2. **workflow_loader.py**
   - Updated `invoke()` to accept `initial_state` parameter
   - Modified state initialization to merge previous state with new input

### Key Functions

**load_workflow_state(state_file: str) -> Dict**
- Loads state from JSON file
- Converts serialized messages to LangChain message objects
- Returns empty dict if file doesn't exist

**save_workflow_state(state_file: str, state: Dict)**
- Converts LangChain messages to serializable format
- Saves state to JSON file
- Handles errors gracefully

## Limitations

- State file grows with conversation length (consider periodic cleanup)
- No automatic state expiration or TTL
- State is specific to one workflow (no cross-workflow state sharing)
- File-based persistence (not database-backed)

## Future Enhancements

Possible improvements:
- State expiration/TTL mechanism
- Database-backed state storage
- State compression for long conversations
- Cross-workflow state sharing
- State branching/versioning
