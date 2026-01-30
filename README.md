# CLI Chat Application

A feature-rich command-line chat application built with Python, LangChain, and LiteLLM that supports flexible conversation history management.

## Features

- **Three History Modes:**
  - **Full History**: Send complete conversation history with every message
  - **No History**: Send only the current message (stateless)
  - **Selective History**: Interactively pick and choose which messages to include

- **LiteLLM Integration**: Works with 100+ LLM providers (OpenAI, Anthropic, Cohere, etc.)
- **Built-in Time & Calendar Tools**: Assistant can access real-time date/time information and perform calendar calculations
- **Persistent History**: Automatically saves conversation history to a local file
- **Interactive Commands**: Built-in commands for managing chat and history
- **System Prompts**: Customize assistant behavior with system prompts

## Installation

### Requirements

- Python 3.9 or higher
- Recommended: Python 3.11+ for better SSL/TLS support

### Steps

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set up your API key(s) in environment variables:**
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

# Disable tools
python chat.py --no-tools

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

## Built-in Time & Calendar Tools

The assistant has access to powerful time and calendar tools that it can use automatically when needed:

### Available Tools

1. **get_current_time(timezone)** - Get the current time in any timezone
   - Example: "What time is it in Tokyo?"
   - Example: "Show me the current time in Europe/London"

2. **get_date_info(date)** - Get detailed information about any date
   - Example: "What day of the week was January 1, 2024?"
   - Example: "Tell me about today's date"

3. **calculate_date_difference(start_date, end_date)** - Calculate days between two dates
   - Example: "How many days between 2024-01-01 and 2024-12-31?"
   - Example: "Calculate the difference between today and my birthday"

4. **get_calendar_month(year, month)** - Display a calendar for any month
   - Example: "Show me the calendar for March 2024"
   - Example: "Display this month's calendar"

5. **add_days_to_date(date, days)** - Add or subtract days from a date
   - Example: "What date is 30 days from now?"
   - Example: "What was the date 7 days before 2024-01-15?"

### Using Tools

Tools are **enabled by default**. The assistant will automatically use them when appropriate based on your questions.

```bash
# With tools enabled (default)
python chat.py

# Disable tools if not needed
python chat.py --no-tools
```

### Example Conversation with Tools

```
You: What time is it in New York right now?
Assistant: [Uses get_current_time tool]
Current time in America/New_York: 2024-01-29 14:30:45 EST

You: How many days until March 15, 2024?
Assistant: [Uses calculate_date_difference tool]
There are 46 days between today and March 15, 2024.

You: Show me the calendar for February 2024
Assistant: [Uses get_calendar_month tool]
   February 2024
Mo Tu We Th Fr Sa Su
          1  2  3  4
 5  6  7  8  9 10 11
12 13 14 15 16 17 18
19 20 21 22 23 24 25
26 27 28 29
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

### Example 4: With Time Tools
```bash
python chat.py --model gpt-4
# Then ask: "What time is it in different timezones?" or "Show me next month's calendar"
```

### Example 5: Without Tools
```bash
python chat.py --no-tools --model gpt-3.5-turbo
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

## LangSmith Observability (Optional)

LangSmith provides powerful tracing and debugging capabilities for your chat sessions. It automatically captures all LLM calls, tool executions, and agent reasoning steps.

### Enabling LangSmith

1. **Sign up** at [smith.langchain.com](https://smith.langchain.com) (free tier available)

2. **Get your API key** from the LangSmith dashboard

3. **Add to your `.env` file**:
   ```bash
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_API_KEY=your-langsmith-api-key
   LANGCHAIN_PROJECT=cli-chat-app
   ```

4. **Run your chat** - tracing happens automatically:
   ```bash
   python chat.py --model claude-sonnet-4-5-20250929
   ```

### What You Get

- **Complete traces** - See every LLM call with full input/output
- **Tool execution logs** - When tools are called, with what parameters, and results
- **Agent reasoning** - Full ReAct loop visualization (Thought → Action → Observation)
- **Performance metrics** - Token usage, latency, and cost tracking
- **Error debugging** - Detailed stack traces and failure points
- **Comparison tools** - Compare different models, prompts, or history modes

### Example Use Cases

- Debug why the agent chose a specific tool
- Analyze token usage across different history modes
- Compare performance between GPT-4 and Claude
- Identify bottlenecks in multi-tool conversations
- Review and share conversation traces with teammates

No code changes needed - just set the environment variables and LangChain handles the rest!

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

### urllib3/OpenSSL Warning (macOS)
If you see a warning about `urllib3 v2 only supports OpenSSL 1.1.1+`:
```
NotOpenSSLWarning: urllib3 v2 only supports OpenSSL 1.1.1+, currently the 'ssl' module is compiled with 'LibreSSL 2.8.3'
```

This is a compatibility warning on macOS systems using the default Python. It won't break functionality but you can fix it by:

**Option 1: Use Homebrew Python (Recommended)**
```bash
brew install python@3.11
# Create new venv with Homebrew Python
/opt/homebrew/bin/python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Option 2: Suppress the Warning**
The warning is usually harmless and you can continue using the app as-is.

### LangChain Deprecation Warnings
If you see deprecation warnings, make sure you've installed the latest dependencies:
```bash
pip install -U -r requirements.txt
```

## Tips

1. **Token Management**: Use `--mode none` or `--mode selective` for long conversations to manage token usage

2. **Context Window**: Some models have larger context windows. Use GPT-4 or Claude for longer histories

3. **System Prompts**: Experiment with different system prompts to get better results for specific tasks

4. **Selective Mode**: In selective mode, after each exchange, you're asked if you want to include it in the context going forward

## License

MIT
