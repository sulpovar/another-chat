# CLI Chat Application

A feature-rich command-line chat application built with Python, LangChain, and LiteLLM that supports flexible conversation history management.

## Features

- **Three History Modes:**
  - **Full History**: Send complete conversation history with every message
  - **No History**: Send only the current message (stateless)
  - **Selective History**: Interactively pick and choose which messages to include

- **LiteLLM Integration**: Works with 100+ LLM providers (OpenAI, Anthropic, Cohere, etc.)
- **Built-in Time & Calendar Tools**: Assistant can access real-time date/time information and perform calendar calculations
- **MCP (Model Context Protocol) Support**: Connect to external tool servers for file systems, GitHub, databases, web search, and more
- **Persistent History**: Automatically saves conversation history to a local file
- **Interactive Commands**: Built-in commands for managing chat and history
- **System Prompts**: Customize assistant behavior with system prompts

## Installation

### Requirements

- **Python 3.9 or higher**
- Recommended: Python 3.11+ for better SSL/TLS support
- Optional: Python 3.10+ if you want MCP (Model Context Protocol) support

### Steps

1. **Upgrade pip (recommended):**
```bash
python -m pip install --upgrade pip
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

Note: This installs all required packages. MCP is optional and commented out in requirements.txt.

3. **Set up your API key(s) in environment variables:**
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

# Load system prompt from a file
python chat.py --system-file prompts/code_reviewer.txt

# Disable built-in tools
python chat.py --no-tools

# Disable MCP servers
python chat.py --no-mcp

# Disable both built-in and MCP tools
python chat.py --no-tools --no-mcp

# Combine options
python chat.py --mode selective --model gpt-4 --system "You are a code reviewer"

# Clear history before starting
python chat.py --clear-history

# Enable debug mode to see LLM calls
python chat.py --debug

# Enable debug2 mode for even more detailed LLM method logging
python chat.py --debug2

# Enable debug3 mode to see messages before agent invocation
python chat.py --debug3

# You can enable multiple debug modes together
python chat.py --debug --debug2 --debug3
```

### Debug Modes

The application supports three levels of debugging:

#### Debug Mode (`--debug`)

Enables detailed logging of all LLM interactions and tool executions using LangChain's callback system. This is useful for:
- Understanding what messages are being sent to the LLM
- Debugging tool calls and responses
- Analyzing agent reasoning steps
- Troubleshooting unexpected behavior

When enabled, you'll see:
- Full message content sent to the LLM (system, user, assistant messages)
- Tool invocations with input parameters
- Tool responses
- LLM responses

**Example:**
```bash
python chat.py --debug --model gpt-4

# You'll see detailed logs like:
# 🔍 DEBUG: CHAT MODEL CALL STARTING
# --- SYSTEM ---
# You are a helpful assistant with access to time and calendar tools.
# --- HUMAN ---
# What time is it in Tokyo?
# ...
```

#### Debug2 Mode (`--debug2`)

Wraps the LLM object itself and logs **every method call** made to it. This is the deepest level of debugging and is very verbose. Use this when:
- You need to debug at the LLM object level
- You want to see every internal method call
- Standard debug mode isn't providing enough detail
- You're troubleshooting complex LangChain integration issues

When enabled, you'll see:
- Every method call to the LLM object (invoke, generate, etc.)
- All positional and keyword arguments for each call
- Return values from each method
- Call counts and execution status

**Example:**
```bash
python chat.py --debug2 --model gpt-4

# You'll see very detailed logs like:
# 🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬
# 🔬 DEBUG2: LLM Method Call #1
# 🔬 Method: invoke
# 🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬🔬
# 📥 Positional Args (1):
#   [0]: list
#        [SystemMessage(content='You are...'), HumanMessage(content='Hello')]
# ⚙️  Executing method...
# ✅ Method completed successfully
# 📤 Result (AIMessage):
#    content='Hello! How can I help you today?'
# ...
```

**Note:** Debug2 output is extremely verbose. Use it sparingly and only when standard debug mode isn't sufficient.

#### Debug3 Mode (`--debug3`)

Logs the exact messages being sent to the agent executor **right before invocation**. This is useful when:
- You want a clean view of what's being sent without callback noise
- You need to see the user input, chat history, and system prompt together
- You're debugging context management and history modes
- You want to verify what messages are included before the LLM call

When enabled, you'll see:
- Current user input
- Full chat history with message count
- System prompt (if configured)
- Message preview with truncation for long content

**Example:**
```bash
python chat.py --debug3 --model gpt-4

# You'll see clean logs like:
# ⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡
# ⚡ DEBUG3: PRE-INVOCATION MESSAGE INSPECTION
# ⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡
# 📝 User Input:
#    What time is it in Tokyo?
# 📚 Chat History (2 messages):
#    [0] HUMAN:
#        Hello
#    [1] AI:
#        Hi! How can I help you today?
# 🎯 System Prompt:
#    You are a helpful assistant with access to time and calendar tools.
# ⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡⚡
```

**Note:** Debug3 is cleaner and more focused than debug/debug2. You can combine all debug modes: `--debug --debug2 --debug3` for complete visibility at every level.

### System Prompts

System prompts can be provided inline via `--system` or loaded from a file via `--system-file`:

```bash
# Inline system prompt
python chat.py --system "You are a helpful coding assistant"

# Load from file
python chat.py --system-file prompts/planner.md
```

**Important:** System prompts can contain any text, including JSON, code examples, or other content with curly braces `{}`. The application automatically escapes these curly braces to prevent them from being interpreted as template variables. Your prompts will work as-is without any manual escaping needed.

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

## MCP (Model Context Protocol) Integration

**Note: MCP support is OPTIONAL.** The chat application works perfectly without MCP - you'll still have the built-in time/calendar tools.

MCP allows you to connect external tool servers to extend the assistant's capabilities beyond built-in tools. The application can load tools from any MCP-compatible server.

### What is MCP?

MCP (Model Context Protocol) is an open protocol that standardizes how applications provide context to LLMs. It allows you to:
- Connect to external services (GitHub, databases, file systems, web search, etc.)
- Use community-built tool servers
- Build your own custom tool servers

### MCP Requirements

- **Python 3.10 or higher** (MCP SDK requirement)
- If you're on Python 3.9, the app will work fine without MCP support

### Setup MCP Servers

1. **Check your Python version:**
```bash
python --version  # Should be 3.10 or higher for MCP
```

2. **Install MCP package (OPTIONAL):**
```bash
# Try PyPI first (may not be available yet)
pip install mcp

# Or install from GitHub
pip install git+https://github.com/modelcontextprotocol/python-sdk.git
```

3. **Create MCP configuration file:**
```bash
cp mcp_servers.json.example mcp_servers.json
```

4. **Configure your servers in `mcp_servers.json`:**
```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed/directory"],
      "env": {}
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "your-token"
      }
    }
  }
}
```

5. **Run the chat:**
```bash
python chat.py  # MCP servers load automatically if mcp package is installed
```

**If MCP is not installed:**
The app will run normally without MCP support. You'll see:
```
Built-in Tools: Yes
  └─ 5 time & calendar tools
MCP Tools: No
```

### Available MCP Servers

Official MCP servers from Anthropic (via npm):

- **@modelcontextprotocol/server-filesystem** - Read/write/search files
- **@modelcontextprotocol/server-github** - Search repos, manage issues/PRs
- **@modelcontextprotocol/server-postgres** - Query PostgreSQL databases
- **@modelcontextprotocol/server-brave-search** - Web search via Brave API
- **@modelcontextprotocol/server-puppeteer** - Browser automation
- **@modelcontextprotocol/server-memory** - Persistent memory/knowledge graph
- **@modelcontextprotocol/server-slack** - Access Slack channels and messages
- **@modelcontextprotocol/server-google-drive** - Access Google Drive files

See the [MCP servers repository](https://github.com/modelcontextprotocol/servers) for the full list.

### Example: Using Filesystem MCP Server

**1. Configure in `mcp_servers.json`:**
```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/Users/username/projects"],
      "env": {}
    }
  }
}
```

**2. Run the chat:**
```bash
python chat.py
```

**3. Ask questions about your files:**
```
You: List all Python files in my projects directory
Assistant: [Uses MCP filesystem tools]
Found 23 Python files in /Users/username/projects/...

You: Show me the contents of script.py
Assistant: [Reads file via MCP]
Here's the content of script.py:
...
```

### Disabling MCP

To run without MCP servers:
```bash
python chat.py --no-mcp
```

### Building Custom MCP Servers

You can build your own MCP servers in Python, TypeScript, or other languages. See the [MCP documentation](https://modelcontextprotocol.io) for guides.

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
