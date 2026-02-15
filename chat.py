#!/usr/bin/env python3
"""
CLI-based chat application with configurable history modes.
Supports full history, no history, or selective history options.

LangSmith Integration:
  - Automatic tracing when LANGCHAIN_TRACING_V2=true is set in environment
  - Sign up at https://smith.langchain.com to get your API key
  - No code changes needed - just set environment variables
"""

import argparse
import json
import os
import sys
import calendar
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict
from zoneinfo import ZoneInfo

from langchain_litellm import ChatLiteLLM
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

# Try to import GitHub Copilot support
try:
    from langchain_github_copilot import ChatGitHubCopilot
    GITHUB_COPILOT_AVAILABLE = True
except ImportError:
    GITHUB_COPILOT_AVAILABLE = False
    ChatGitHubCopilot = None
try:
    from langchain.agents import AgentExecutor, create_tool_calling_agent
except ImportError:
    # Newer langchain versions have different API
    try:
        from langchain.agents import create_agent as create_tool_calling_agent
        # AgentExecutor is not available in newer versions
        AgentExecutor = None
    except ImportError:
        create_tool_calling_agent = None
        AgentExecutor = None
from langchain.tools import tool
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try to import MCP client
try:
    from mcp_client import load_mcp_tools, MCP_AVAILABLE
except ImportError:
    MCP_AVAILABLE = False
    def load_mcp_tools():
        return []

# Try to import workflow loader
try:
    from workflow_loader import WorkflowLoader, LANGGRAPH_AVAILABLE
except ImportError:
    LANGGRAPH_AVAILABLE = False
    WorkflowLoader = None


# ============================================================================
# DEBUG CALLBACK HANDLER
# ============================================================================

class DebugCallbackHandler(BaseCallbackHandler):
    """Custom callback handler to log LLM calls for debugging."""

    def on_llm_start(self, _serialized, prompts, **_kwargs):
        """Called when LLM starts."""
        print("\n" + "=" * 80)
        print("🔍 DEBUG: LLM CALL STARTING")
        print("=" * 80)

        # Print the prompts being sent
        for i, prompt in enumerate(prompts):
            print(f"\n--- Prompt {i+1} ---")
            print(prompt)

        print("\n" + "=" * 80 + "\n")

    def on_chat_model_start(self, _serialized, messages, **_kwargs):
        """Called when chat model starts."""
        print("\n" + "=" * 80)
        print("🔍 DEBUG: CHAT MODEL CALL STARTING")
        print("=" * 80)

        # Print all messages being sent to the chat model
        for msg_list in messages:
            for msg in msg_list:
                role = msg.__class__.__name__.replace("Message", "").upper()
                content = msg.content if hasattr(msg, 'content') else str(msg)
                print(f"\n--- {role} ---")
                print(content)

        print("\n" + "=" * 80 + "\n")

    def on_llm_end(self, response: LLMResult, **_kwargs):
        """Called when LLM ends."""
        print("\n" + "=" * 80)
        print("🔍 DEBUG: LLM RESPONSE RECEIVED")
        print("=" * 80)

        # Print the response
        for generation in response.generations:
            for gen in generation:
                print(f"\n{gen.text if hasattr(gen, 'text') else gen.message.content}")

        print("\n" + "=" * 80 + "\n")

    def on_tool_start(self, serialized, input_str, **_kwargs):
        """Called when tool starts."""
        print(f"\n🔧 DEBUG: Tool '{serialized.get('name', 'unknown')}' called with input:")
        print(f"   {input_str}\n")

    def on_tool_end(self, output, **_kwargs):
        """Called when tool ends."""
        print(f"\n🔧 DEBUG: Tool returned:")
        print(f"   {output[:200]}{'...' if len(str(output)) > 200 else ''}\n")


class LLMDebugWrapper:
    """Wrapper around LLM that logs all method calls for deep debugging."""

    def __init__(self, llm):
        self._llm = llm
        self._call_count = 0

    def __getattr__(self, name):
        """Intercept all attribute access."""
        attr = getattr(self._llm, name)

        # If it's a callable method, wrap it with logging
        if callable(attr):
            def wrapper(*args, **kwargs):
                self._call_count += 1
                print("\n" + "🔬" * 40)
                print(f"🔬 DEBUG2: LLM Method Call #{self._call_count}")
                print(f"🔬 Method: {name}")
                print("🔬" * 40)

                # Log arguments
                if args:
                    print(f"\n📥 Positional Args ({len(args)}):")
                    for i, arg in enumerate(args):
                        arg_str = str(arg)
                        if len(arg_str) > 500:
                            arg_str = arg_str[:500] + "..."
                        print(f"  [{i}]: {type(arg).__name__}")
                        print(f"       {arg_str}")

                if kwargs:
                    print(f"\n📥 Keyword Args ({len(kwargs)}):")
                    for key, val in kwargs.items():
                        val_str = str(val)
                        if len(val_str) > 500:
                            val_str = val_str[:500] + "..."
                        print(f"  {key}: {type(val).__name__}")
                        print(f"       {val_str}")

                # Call the actual method
                print("\n⚙️  Executing method...")
                try:
                    result = attr(*args, **kwargs)
                    print("✅ Method completed successfully")

                    # Log result
                    result_str = str(result)
                    if len(result_str) > 500:
                        result_str = result_str[:500] + "..."
                    print(f"\n📤 Result ({type(result).__name__}):")
                    print(f"   {result_str}")

                    print("\n" + "🔬" * 40 + "\n")
                    return result
                except Exception as e:
                    print(f"❌ Method failed with error: {e}")
                    print("\n" + "🔬" * 40 + "\n")
                    raise

            return wrapper
        else:
            return attr

    def __dir__(self):
        """Return dir of wrapped object."""
        return dir(self._llm)


# ============================================================================
# TIME AND CALENDAR TOOLS
# ============================================================================

@tool
def get_current_time(timezone: str = "UTC") -> str:
    """
    Get the current time in a specified timezone.

    Args:
        timezone: Timezone name (e.g., 'UTC', 'America/New_York', 'Europe/London', 'Asia/Tokyo')

    Returns:
        Current time as a formatted string
    """
    try:
        tz = ZoneInfo(timezone)
        current_time = datetime.now(tz)
        return f"Current time in {timezone}: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}"
    except Exception as e:
        return f"Error getting time for timezone '{timezone}': {str(e)}"


@tool
def get_date_info(date_str: str = None) -> str:
    """
    Get detailed information about a specific date or today.

    Args:
        date_str: Date in format 'YYYY-MM-DD' (e.g., '2024-12-25'). If not provided, uses today.

    Returns:
        Information about the date including day of week, week number, etc.
    """
    try:
        if date_str:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        else:
            date_obj = datetime.now()

        day_name = date_obj.strftime("%A")
        month_name = date_obj.strftime("%B")
        week_number = date_obj.isocalendar()[1]
        day_of_year = date_obj.timetuple().tm_yday

        info = f"""Date Information for {date_obj.strftime('%Y-%m-%d')}:
- Day: {day_name}
- Month: {month_name}
- Week of year: {week_number}
- Day of year: {day_of_year}
- Is weekend: {'Yes' if date_obj.weekday() >= 5 else 'No'}"""

        return info
    except Exception as e:
        return f"Error parsing date: {str(e)}"


@tool
def calculate_date_difference(start_date: str, end_date: str) -> str:
    """
    Calculate the difference between two dates.

    Args:
        start_date: Start date in format 'YYYY-MM-DD'
        end_date: End date in format 'YYYY-MM-DD'

    Returns:
        Number of days between the two dates
    """
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        difference = end - start
        days = difference.days

        weeks = days // 7
        remaining_days = days % 7

        result = f"Difference between {start_date} and {end_date}:\n"
        result += f"- Total days: {days}\n"
        result += f"- Weeks and days: {weeks} weeks and {remaining_days} days"

        return result
    except Exception as e:
        return f"Error calculating date difference: {str(e)}"


@tool
def get_calendar_month(year: int = None, month: int = None) -> str:
    """
    Display a calendar for a specific month.

    Args:
        year: Year (e.g., 2024). If not provided, uses current year.
        month: Month (1-12). If not provided, uses current month.

    Returns:
        Calendar view of the specified month
    """
    try:
        if year is None or month is None:
            now = datetime.now()
            year = year or now.year
            month = month or now.month

        cal = calendar.month(year, month)
        return f"Calendar for {calendar.month_name[month]} {year}:\n\n{cal}"
    except Exception as e:
        return f"Error generating calendar: {str(e)}"


@tool
def add_days_to_date(date_str: str, days: int) -> str:
    """
    Add or subtract days from a given date.

    Args:
        date_str: Starting date in format 'YYYY-MM-DD'
        days: Number of days to add (positive) or subtract (negative)

    Returns:
        The resulting date
    """
    try:
        start_date = datetime.strptime(date_str, "%Y-%m-%d")
        result_date = start_date + timedelta(days=days)

        return f"Date after {'adding' if days >= 0 else 'subtracting'} {abs(days)} days from {date_str}: {result_date.strftime('%Y-%m-%d')} ({result_date.strftime('%A')})"
    except Exception as e:
        return f"Error calculating new date: {str(e)}"


@tool
def write_to_file(file_path: str, content: str) -> str:
    """
    Write content to a file. Creates the file if it doesn't exist, overwrites if it does.

    Args:
        file_path: Path to the file to write (relative or absolute)
        content: Content to write to the file

    Returns:
        Success or error message
    """
    try:
        path = Path(file_path)

        # Create parent directories if they don't exist
        path.parent.mkdir(parents=True, exist_ok=True)

        # Write content to file
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)

        file_size = path.stat().st_size
        return f"Successfully wrote {file_size} bytes to {file_path}"
    except PermissionError:
        return f"Error: Permission denied to write to {file_path}"
    except Exception as e:
        return f"Error writing to file: {str(e)}"


# List of all available tools
AVAILABLE_TOOLS = [
    get_current_time,
    get_date_info,
    calculate_date_difference,
    get_calendar_month,
    add_days_to_date,
    write_to_file,
]


class ChatHistory:
    """Manages chat history storage and retrieval."""

    def __init__(self, history_file: str = ".chat_history.json", load_existing: bool = True):
        self.history_file = Path(history_file)
        self.messages: List[Dict] = []
        if load_existing:
            self.load_history()

    def load_history(self):
        """Load chat history from file."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r') as f:
                    self.messages = json.load(f)
            except Exception as e:
                print(f"Warning: Could not load history: {e}")
                self.messages = []

    def save_history(self):
        """Save chat history to file."""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.messages, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save history: {e}")

    def add_message(self, role: str, content: str):
        """Add a message to history."""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        self.save_history()

    def get_messages(self) -> List[Dict]:
        """Get all messages."""
        return self.messages

    def clear_history(self):
        """Clear all history."""
        self.messages = []
        self.save_history()


def display_history(history: ChatHistory):
    """Display chat history with indices for selection."""
    messages = history.get_messages()

    if not messages:
        print("\nNo chat history available.\n")
        return

    print("\n" + "=" * 80)
    print("CHAT HISTORY")
    print("=" * 80)

    for idx, msg in enumerate(messages):
        role_color = "\033[94m" if msg["role"] == "user" else "\033[92m"
        reset_color = "\033[0m"
        timestamp = msg.get("timestamp", "")

        print(f"\n[{idx}] {role_color}{msg['role'].upper()}{reset_color} ({timestamp})")
        print("-" * 80)
        print(msg["content"][:200] + ("..." if len(msg["content"]) > 200 else ""))

    print("\n" + "=" * 80 + "\n")


def select_history_messages(history: ChatHistory) -> List[Dict]:
    """Interactive selection of history messages."""
    messages = history.get_messages()

    if not messages:
        print("\nNo chat history available. Starting fresh conversation.\n")
        return []

    display_history(history)

    print("Select messages to include in context:")
    print("  - Enter message indices separated by commas (e.g., 0,2,4)")
    print("  - Enter 'all' to include all messages")
    print("  - Enter 'none' or press Enter to start without history")
    print("  - Enter 'range' like 0-5 to select a range")

    while True:
        selection = input("\nYour selection: ").strip().lower()

        if not selection or selection == "none":
            return []

        if selection == "all":
            return messages

        try:
            selected_messages = []

            # Handle range selection (e.g., 0-5)
            if "-" in selection:
                parts = selection.split("-")
                if len(parts) == 2:
                    start, end = int(parts[0]), int(parts[1])
                    for idx in range(start, min(end + 1, len(messages))):
                        selected_messages.append(messages[idx])
                    return selected_messages

            # Handle comma-separated indices
            indices = [int(idx.strip()) for idx in selection.split(",")]
            for idx in indices:
                if 0 <= idx < len(messages):
                    selected_messages.append(messages[idx])
                else:
                    print(f"Warning: Index {idx} out of range, skipping.")

            return selected_messages

        except ValueError:
            print("Invalid input. Please try again.")


def convert_to_langchain_messages(messages: List[Dict]):
    """Convert history messages to LangChain message format."""
    langchain_messages = []

    for msg in messages:
        role = msg["role"]
        content = msg["content"]

        if role == "user":
            langchain_messages.append(HumanMessage(content=content))
        elif role == "assistant":
            langchain_messages.append(AIMessage(content=content))
        elif role == "system":
            langchain_messages.append(SystemMessage(content=content))

    return langchain_messages


def load_workflow_state(state_file: str) -> Dict:
    """Load workflow state from file."""
    if not os.path.exists(state_file):
        return {}

    try:
        with open(state_file, 'r') as f:
            state_data = json.load(f)

        # Convert saved messages back to LangChain message objects
        if "messages" in state_data:
            messages = []
            for msg in state_data["messages"]:
                msg_type = msg.get("type", "human")
                content = msg.get("content", "")

                if msg_type == "human":
                    messages.append(HumanMessage(content=content))
                elif msg_type == "ai":
                    messages.append(AIMessage(content=content))
                elif msg_type == "system":
                    messages.append(SystemMessage(content=content))

            state_data["messages"] = messages

        return state_data
    except Exception as e:
        print(f"[WARNING] Failed to load workflow state from {state_file}: {e}")
        return {}


def save_workflow_state(state_file: str, state: Dict):
    """Save workflow state to file."""
    try:
        # Convert LangChain messages to serializable format
        state_data = {}

        if "messages" in state:
            messages = []
            for msg in state["messages"]:
                if isinstance(msg, HumanMessage):
                    messages.append({"type": "human", "content": msg.content})
                elif isinstance(msg, AIMessage):
                    messages.append({"type": "ai", "content": msg.content})
                elif isinstance(msg, SystemMessage):
                    messages.append({"type": "system", "content": msg.content})
            state_data["messages"] = messages

        if "current_agent" in state:
            state_data["current_agent"] = state["current_agent"]

        if "workflow_context" in state:
            state_data["workflow_context"] = state["workflow_context"]

        with open(state_file, 'w') as f:
            json.dump(state_data, f, indent=2)

        print(f"[DEBUG] Workflow state saved to {state_file}")
    except Exception as e:
        print(f"[WARNING] Failed to save workflow state to {state_file}: {e}")


def chat_loop(history_mode: str, model: str = "gpt-3.5-turbo", system_prompt: str = None, enable_tools: bool = True, enable_mcp: bool = True, debug: bool = False, debug2: bool = False, debug3: bool = False, workflow_file: str = None, workflow_state_file: str = None, history_file: str = None, fresh_history: bool = False, fresh_state: bool = False, initial_message: str = None, show_banner: bool = True, one_shot: bool = False):
    """Main chat loop with specified history mode."""

    # Initialize debug callback handler if needed
    callbacks = []
    if debug:
        callbacks.append(DebugCallbackHandler())

    # Initialize chat model
    try:
        # Check if user wants to use GitHub Copilot
        if model.lower() in ['github-copilot', 'copilot', 'gh-copilot']:
            if not GITHUB_COPILOT_AVAILABLE:
                print("Error: langchain-github-copilot is not installed.")
                print("Install with: pip install langchain-github-copilot")
                print("\nNote: You'll also need to set up a GitHub Token.")
                print("See: https://pypi.org/project/langchain-github-copilot/")
                sys.exit(1)

            print("Using GitHub Copilot integration...")
            llm = ChatGitHubCopilot(temperature=0.7)
        else:
            # Use LiteLLM for all other models
            llm = ChatLiteLLM(model=model, temperature=0.7)

        # Wrap LLM with debug wrapper if debug2 is enabled
        if debug2:
            llm = LLMDebugWrapper(llm)
            print("\n🔬 DEBUG2 Mode: LLM wrapper enabled - all method calls will be logged\n")

    except Exception as e:
        print(f"Error initializing model: {e}")
        print("\nMake sure you have set the appropriate API key in your environment.")
        print("For OpenAI: export OPENAI_API_KEY='your-key'")
        print("For Anthropic: export ANTHROPIC_API_KEY='your-key'")
        print("For GitHub Copilot: Set up your GitHub Token (expires after 25 minutes)")
        sys.exit(1)

    # Initialize history
    history = ChatHistory(
        history_file=history_file or ".chat_history.json",
        load_existing=not fresh_history
    )
    if fresh_history and show_banner:
        print("[INFO] Starting with fresh history (--fresh-history)\n")

    # Build tools list
    tools = []
    mcp_tools = []

    if enable_tools:
        tools.extend(AVAILABLE_TOOLS)

    if enable_mcp and MCP_AVAILABLE:
        print("\nLoading MCP servers...")
        mcp_tools = load_mcp_tools()
        if mcp_tools:
            tools.extend(mcp_tools)
            print(f"Loaded {len(mcp_tools)} MCP tool(s)\n")
        else:
            print("No MCP tools loaded\n")

    # Load workflow if specified
    workflow_loader = None
    if workflow_file:
        if not LANGGRAPH_AVAILABLE:
            print("Error: LangGraph is not installed. Install with: pip install langgraph")
            sys.exit(1)

        try:
            print(f"\nLoading workflow from: {workflow_file}")
            workflow_loader = WorkflowLoader(llm, tools)
            workflow_loader.load_from_file(workflow_file)
            print(f"✓ Workflow loaded successfully")
            print(f"  └─ {len(workflow_loader.agents)} agent(s) configured\n")
        except Exception as e:
            print(f"Error loading workflow: {e}")
            sys.exit(1)

    # Create agent executor (works with or without tools)
    try:
        # Create prompt template
        system_message = system_prompt or "You are a helpful assistant"
        if tools:
            tool_descriptions = []
            if enable_tools:
                tool_descriptions.append("time and calendar tools")
            if mcp_tools:
                tool_descriptions.append(f"{len(mcp_tools)} MCP server tool(s)")
            system_message += f" with access to {', '.join(tool_descriptions)}."

        # Escape curly braces in system message to prevent them from being treated as template variables
        # This is necessary when system prompts contain JSON, code examples, or other content with {}
        system_message_escaped = system_message.replace("{", "{{").replace("}", "}}")

        prompt = ChatPromptTemplate.from_messages([
            ("system", system_message_escaped),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])

        # Create agent with tools (or empty list)
        agent = create_tool_calling_agent(llm, tools, prompt)
        agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=False)
    except Exception as e:
        print(f"Error initializing agent: {e}")
        print("Falling back to basic chat mode.\n")
        agent_executor = None

    if show_banner:
        print("\n" + "=" * 80)
        print("CLI CHAT APPLICATION")
        print("=" * 80)
        print(f"Mode: {'Workflow' if workflow_loader else 'Standard Agent'}")
        if workflow_loader:
            print(f"  └─ {len(workflow_loader.agents)} agent(s) in workflow")
        print(f"History Mode: {history_mode.upper()}")
        print(f"Model: {model}")
        print(f"Built-in Tools: {'Yes' if enable_tools else 'No'}")
        if enable_tools:
            print(f"  └─ {len(AVAILABLE_TOOLS)} time, calendar & file tools")
        print(f"MCP Tools: {'Yes' if mcp_tools else 'No'}")
        if mcp_tools:
            print(f"  └─ {len(mcp_tools)} tool(s) from MCP servers")

        # Check if LangSmith tracing is enabled
        langsmith_enabled = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
        langsmith_project = os.getenv("LANGCHAIN_PROJECT", "default")
        if langsmith_enabled:
            print(f"LangSmith Tracing: Enabled (Project: {langsmith_project})")
        else:
            print("LangSmith Tracing: Disabled")

        print(f"Debug Mode: {'Enabled' if debug else 'Disabled'}")
        print(f"Debug2 Mode (LLM Wrapper): {'Enabled' if debug2 else 'Disabled'}")
        print(f"Debug3 Mode (Pre-Invocation): {'Enabled' if debug3 else 'Disabled'}")

        print("\nCommands:")
        print("  /exit or /quit - Exit the chat")
        print("  /clear - Clear chat history")
        print("  /history - Display chat history")
        print("=" * 80 + "\n")

    # Handle selective history mode
    selected_history = []
    if history_mode == "selective" and not initial_message:
        # Only do interactive selection if not in one-shot mode
        selected_history = select_history_messages(history)
        if selected_history:
            print(f"\nIncluding {len(selected_history)} message(s) in context.\n")
    elif history_mode == "full":
        selected_history = history.get_messages()
        if selected_history and show_banner:
            print(f"\nIncluding full history ({len(selected_history)} messages).\n")

    # Track if this is the first iteration (for initial_message handling)
    first_iteration = True

    while True:
        try:
            # Get user input
            if first_iteration and initial_message:
                # Use the provided initial message
                user_input = initial_message
                if show_banner:
                    print(f"You: {user_input}")
                first_iteration = False
            else:
                user_input = input("You: ").strip()

            if not user_input:
                continue

            # Handle commands
            if user_input.lower() in ["/exit", "/quit"]:
                print("\nGoodbye!\n")
                break

            if user_input.lower() == "/clear":
                history.clear_history()
                selected_history = []
                print("\nHistory cleared.\n")
                continue

            if user_input.lower() == "/history":
                display_history(history)
                continue

            # Get AI response
            if show_banner:
                print("\nAssistant: ", end="", flush=True)

            try:
                # Build chat history based on history mode
                chat_history = []
                if history_mode == "full":
                    chat_history = convert_to_langchain_messages(history.get_messages())
                elif history_mode == "selective":
                    chat_history = convert_to_langchain_messages(selected_history)

                # Debug3: Log messages before agent executor invocation
                if debug3:
                    print("\n" + "⚡" * 40)
                    print("⚡ DEBUG3: PRE-INVOCATION MESSAGE INSPECTION")
                    print("⚡" * 40)
                    print(f"\n📝 User Input:")
                    print(f"   {user_input}")
                    print(f"\n📚 Chat History ({len(chat_history)} messages):")
                    if chat_history:
                        for i, msg in enumerate(chat_history):
                            msg_type = msg.__class__.__name__.replace("Message", "").upper()
                            content_preview = msg.content[:200] if len(msg.content) > 200 else msg.content
                            print(f"\n   [{i}] {msg_type}:")
                            print(f"       {content_preview}{'...' if len(msg.content) > 200 else ''}")
                    else:
                        print("   (empty)")

                    if system_prompt:
                        print(f"\n🎯 System Prompt:")
                        print(f"   {system_prompt[:200]}{'...' if len(system_prompt) > 200 else ''}")

                    print("\n" + "⚡" * 40 + "\n")

                # Use workflow if available, otherwise use agent executor
                if workflow_loader:
                    # Build initial state from chat history (like regular agents)
                    initial_state = {
                        "messages": chat_history.copy(),  # Use chat history for messages
                        "workflow_context": {}
                    }

                    # Load workflow_context from workflow state file if available
                    # (workflow_context is workflow-specific data, not chat messages)
                    if workflow_state_file and not fresh_state:
                        previous_state = load_workflow_state(workflow_state_file)
                        if previous_state:
                            initial_state["workflow_context"] = previous_state.get("workflow_context", {})
                            if debug:
                                print(f"[DEBUG] Loaded workflow context from {workflow_state_file}")
                    elif fresh_state and debug:
                        print(f"[DEBUG] Starting with fresh workflow state (--fresh-state)")

                    if debug:
                        print(f"[DEBUG] Starting workflow with {len(initial_state['messages'])} previous messages")

                    # Execute workflow
                    print(f"[DEBUG] Starting workflow execution with input: {user_input[:100]}", flush=True)
                    result_state = workflow_loader.invoke(
                        user_input,
                        initial_state=initial_state,
                        callbacks=callbacks if callbacks else None
                    )
                    print(f"[DEBUG] Workflow completed, extracting messages", flush=True)

                    # Save workflow_context back to state file
                    # (messages are saved to chat history, not workflow state)
                    if workflow_state_file:
                        state_to_save = {
                            "workflow_context": result_state.get("workflow_context", {}),
                            "current_agent": result_state.get("current_agent", "")
                        }
                        save_workflow_state(workflow_state_file, state_to_save)

                    # Extract final message from workflow
                    final_messages = result_state.get("messages", [])
                    print(f"[DEBUG] Got {len(final_messages)} messages", flush=True)
                    if final_messages:
                        assistant_message = final_messages[-1].content
                    else:
                        assistant_message = "Workflow completed with no output."
                elif agent_executor:
                    # Use standard agent executor
                    result = agent_executor.invoke(
                        {
                            "input": user_input,
                            "chat_history": chat_history
                        },
                        config={"callbacks": callbacks} if callbacks else None
                    )
                    assistant_message = result["output"]
                else:
                    # Fallback to direct LLM call if agent failed to initialize
                    messages = chat_history + [HumanMessage(content=user_input)]
                    response = llm.invoke(messages, config={"callbacks": callbacks} if callbacks else None)
                    assistant_message = response.content

                print(assistant_message + "\n")

                # Save to history
                history.add_message("user", user_input)
                history.add_message("assistant", assistant_message)

                # Update selected history for full mode
                if history_mode == "full":
                    selected_history = history.get_messages()
                # For selective mode, optionally add new exchange to selected history
                elif history_mode == "selective" and not one_shot:
                    # Ask if user wants to include this exchange in context
                    include = input("\nInclude this exchange in context? (y/n, default=y): ").strip().lower()
                    if include != "n":
                        selected_history.append({"role": "user", "content": user_input, "timestamp": datetime.now().isoformat()})
                        selected_history.append({"role": "assistant", "content": assistant_message, "timestamp": datetime.now().isoformat()})

                # Exit if one-shot mode is enabled
                if one_shot:
                    sys.exit(0)

            except Exception as e:
                print(f"Error getting response: {e}\n")
                # Exit with error code in one-shot mode
                if one_shot:
                    sys.exit(1)

        except KeyboardInterrupt:
            print("\n\nGoodbye!\n")
            break
        except Exception as e:
            print(f"\nError: {e}\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="CLI-based chat with configurable history modes",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
History Modes:
  full       - Send complete conversation history with every message (default)
  none       - Send only the current message (no history)
  selective  - Interactively choose which messages to include in context

Built-in Tools:
  The assistant has access to time, calendar, and file tools including:
  - get_current_time: Get current time in any timezone
  - get_date_info: Get details about any date
  - calculate_date_difference: Calculate days between dates
  - get_calendar_month: Display calendar for any month
  - add_days_to_date: Add/subtract days from a date
  - write_to_file: Write content to a file (creates/overwrites)

MCP (Model Context Protocol):
  Connect to external tool servers via MCP protocol.
  Configure servers in mcp_servers.json file.

Examples:
  python chat.py --mode full
  python chat.py --mode none --model gpt-4
  python chat.py --mode selective --system "You are a helpful coding assistant"
  python chat.py --model claude-sonnet-4-5-20250929
  python chat.py --no-tools  # Disable built-in tools
  python chat.py --no-mcp    # Disable MCP servers
  python chat.py --debug     # Enable debug logging of LLM calls
  python chat.py --debug2    # Enable deep LLM wrapper debugging (very verbose)
  python chat.py --debug3    # Log messages before agent executor invocation
  python chat.py --workflow workflow_example.yaml  # Run multi-agent workflow
  python chat.py --workflow my_agents.json --model gpt-4  # Custom workflow

Non-interactive/Scripting Mode:
  python chat.py --message "What time is it in Tokyo?" --one-shot
  python chat.py -m "Summarize this" --no-banner --one-shot
  python chat.py --message-file query.txt --one-shot > response.txt
  python chat.py --message-file input.txt --no-banner --one-shot --mode none
        """
    )

    parser.add_argument(
        "--mode",
        choices=["full", "none", "selective"],
        default="full",
        help="History mode: full (all history), none (no history), or selective (pick messages)"
    )

    parser.add_argument(
        "--model",
        default="gpt-3.5-turbo",
        help="Model to use (default: gpt-3.5-turbo). Use any LiteLLM supported model."
    )

    parser.add_argument(
        "--system",
        help="System prompt to set the assistant's behavior"
    )

    parser.add_argument(
        "--system-file",
        help="Path to file containing system prompt"
    )

    parser.add_argument(
        "--clear-history",
        action="store_true",
        help="Clear chat history before starting"
    )

    parser.add_argument(
        "--no-tools",
        action="store_true",
        help="Disable built-in time and calendar tools"
    )

    parser.add_argument(
        "--no-mcp",
        action="store_true",
        help="Disable MCP (Model Context Protocol) server tools"
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode to see detailed LLM calls and tool executions"
    )

    parser.add_argument(
        "--debug2",
        action="store_true",
        help="Enable debug2 mode to wrap LLM and log all method calls (very verbose)"
    )

    parser.add_argument(
        "--debug3",
        action="store_true",
        help="Enable debug3 mode to log messages right before agent executor invocation"
    )

    parser.add_argument(
        "--workflow",
        help="Path to workflow configuration file (JSON or YAML) for multi-agent systems"
    )

    parser.add_argument(
        "--workflow-state-file",
        help="Path to file for persisting workflow state between runs (default: .workflow_state.json)"
    )

    parser.add_argument(
        "--history-file",
        help="Path to chat history file (default: .chat_history.json)"
    )

    parser.add_argument(
        "--fresh-history",
        action="store_true",
        help="Start with fresh chat history (don't load existing, but still save new messages)"
    )

    parser.add_argument(
        "--fresh-state",
        action="store_true",
        help="Start with fresh workflow state (don't load existing, but still save new state)"
    )

    parser.add_argument(
        "--message", "-m",
        help="Initial message to send (for non-interactive mode)"
    )

    parser.add_argument(
        "--message-file",
        help="Path to file containing initial message to send"
    )

    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Suppress startup banner/header"
    )

    parser.add_argument(
        "--one-shot",
        action="store_true",
        help="Exit immediately after processing first message (useful for scripting)"
    )

    args = parser.parse_args()

    # Load system prompt from file if specified
    system_prompt = args.system
    if args.system_file:
        try:
            with open(args.system_file, 'r') as f:
                file_prompt = f.read().strip()

            if system_prompt:
                # Both --system and --system-file provided
                print(f"Warning: Both --system and --system-file provided. Using --system-file.")

            system_prompt = file_prompt
            print(f"Loaded system prompt from: {args.system_file}\n")
        except FileNotFoundError:
            print(f"Error: System prompt file not found: {args.system_file}")
            sys.exit(1)
        except Exception as e:
            print(f"Error reading system prompt file: {e}")
            sys.exit(1)

    # Load initial message from file if specified
    initial_message = args.message
    if args.message_file:
        try:
            with open(args.message_file, 'r', encoding='utf-8') as f:
                file_message = f.read().strip()

            if initial_message:
                # Both --message and --message-file provided
                if not args.no_banner:
                    print(f"Warning: Both --message and --message-file provided. Using --message-file.")

            initial_message = file_message
            if not args.no_banner:
                print(f"Loaded message from: {args.message_file}\n")
        except FileNotFoundError:
            print(f"Error: Message file not found: {args.message_file}")
            sys.exit(1)
        except Exception as e:
            print(f"Error reading message file: {e}")
            sys.exit(1)

    # Clear history if requested
    if args.clear_history:
        history = ChatHistory(history_file=args.history_file or ".chat_history.json")
        history.clear_history()
        if not args.no_banner:
            print("Chat history cleared.\n")

    # Set default workflow state file if workflow is used but state file not specified
    workflow_state_file = args.workflow_state_file
    if args.workflow and not workflow_state_file:
        workflow_state_file = ".workflow_state.json"

    # Start chat loop
    chat_loop(
        history_mode=args.mode,
        model=args.model,
        system_prompt=system_prompt,
        enable_tools=not args.no_tools,
        enable_mcp=not args.no_mcp,
        debug=args.debug,
        debug2=args.debug2,
        debug3=args.debug3,
        workflow_file=args.workflow,
        workflow_state_file=workflow_state_file,
        history_file=args.history_file,
        fresh_history=args.fresh_history,
        fresh_state=args.fresh_state,
        initial_message=initial_message,
        show_banner=not args.no_banner,
        one_shot=args.one_shot
    )


if __name__ == "__main__":
    main()
