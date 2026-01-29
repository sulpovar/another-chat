# CLI Chat Application

A feature-rich command-line chat application built with Python, LangChain, and LiteLLM that supports flexible conversation history management.

## Features

- **Three History Modes:**
  - **Full History**: Send complete conversation history with every message
  - **No History**: Send only the current message (stateless)
  - **Selective History**: Interactively pick and choose which messages to include

- **LiteLLM Integration**: Works with 100+ LLM providers (OpenAI, Anthropic, Cohere, etc.)
- **Persistent History**: Automatically saves conversation history to a local file
- **Interactive Commands**: Built-in commands for managing chat and history
- **System Prompts**: Customize assistant behavior with system prompts

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up your API key(s) in environment variables:
```bash
# For OpenAI
export OPENAI_API_KEY='your-openai-key'

# For Anthropic Claude
export ANTHROPIC_API_KEY='your-anthropic-key'

# Or create a .env file
echo "OPENAI_API_KEY=your-key-here" > .env
```

## Usage

### Basic Usage

```bash
# Run with full history mode (default)
python chat.py

# Run with no history (only current message)
python chat.py --mode none

# Run with selective history (pick messages)
python chat.py --mode selective
```

### Advanced Options

```bash
# Use a different model
python chat.py --model gpt-4
python chat.py --model claude-3-opus-20240229

# Add a system prompt
python chat.py --system "You are a helpful Python expert"

# Combine options
python chat.py --mode selective --model gpt-4 --system "You are a code reviewer"

# Clear history before starting
python chat.py --clear-history
```

## History Modes Explained

### Full History Mode (`--mode full`)
Sends the entire conversation history with each request. Best for:
- Coherent, context-aware conversations
- When the AI needs to remember all previous interactions
- General chat and assistance

**Example:**
```bash
python chat.py --mode full
```

### No History Mode (`--mode none`)
Only sends the current message, no previous context. Best for:
- Independent queries
- One-off questions
- Reducing token usage
- Privacy-sensitive conversations

**Example:**
```bash
python chat.py --mode none
```

### Selective History Mode (`--mode selective`)
Lets you pick specific messages to include in context. Best for:
- Long conversations where only some parts are relevant
- Fine-grained control over context
- Managing token limits while maintaining key context

**Example:**
```bash
python chat.py --mode selective

# You'll be prompted to select messages:
# - Enter indices: 0,2,4
# - Enter range: 0-5
# - Enter 'all' for full history
# - Press Enter for no history
```

## Interactive Commands

While chatting, you can use these commands:

- `/exit` or `/quit` - Exit the application
- `/clear` - Clear chat history
- `/history` - Display all chat history with indices

## Examples

### Example 1: Python Coding Assistant
```bash
python chat.py --mode full --model gpt-4 --system "You are an expert Python programmer"
```

### Example 2: Quick Questions (No History)
```bash
python chat.py --mode none --model gpt-3.5-turbo
```

### Example 3: Selective Context Management
```bash
python chat.py --mode selective --model claude-3-sonnet-20240229
```

## Supported Models

LiteLLM supports models from many providers. Some examples:

**OpenAI:**
- `gpt-4`
- `gpt-4-turbo`
- `gpt-3.5-turbo`

**Anthropic:**
- `claude-3-opus-20240229`
- `claude-3-sonnet-20240229`
- `claude-3-haiku-20240307`

**Other providers:**
- `command-nightly` (Cohere)
- `j2-ultra` (AI21)
- `palm/chat-bison` (Google)

See [LiteLLM documentation](https://docs.litellm.ai/docs/providers) for the full list.

## History File

Chat history is stored in `.chat_history.json` in the current directory. This file contains:
- All user and assistant messages
- Timestamps for each message
- Message roles

You can delete this file to start fresh, or use `--clear-history` flag.

## Troubleshooting

### API Key Errors
If you see "Error initializing model", make sure your API key is set:
```bash
export OPENAI_API_KEY='your-key'
# or
export ANTHROPIC_API_KEY='your-key'
```

### Module Not Found
Install dependencies:
```bash
pip install -r requirements.txt
```

### Model Not Available
Check that you're using the correct model name for your provider and that your API key has access to that model.

## Tips

1. **Token Management**: Use `--mode none` or `--mode selective` for long conversations to manage token usage

2. **Context Window**: Some models have larger context windows. Use GPT-4 or Claude for longer histories

3. **System Prompts**: Experiment with different system prompts to get better results for specific tasks

4. **Selective Mode**: In selective mode, after each exchange, you're asked if you want to include it in the context going forward

## License

MIT
