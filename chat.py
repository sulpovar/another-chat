#!/usr/bin/env python3
"""
CLI-based chat application with configurable history modes.
Supports full history, no history, or selective history options.
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict

from langchain_community.chat_models import ChatLiteLLM
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class ChatHistory:
    """Manages chat history storage and retrieval."""

    def __init__(self, history_file: str = ".chat_history.json"):
        self.history_file = Path(history_file)
        self.messages: List[Dict] = []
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


def chat_loop(history_mode: str, model: str = "gpt-3.5-turbo", system_prompt: str = None):
    """Main chat loop with specified history mode."""

    # Initialize chat model with LiteLLM
    try:
        llm = ChatLiteLLM(model=model, temperature=0.7)
    except Exception as e:
        print(f"Error initializing model: {e}")
        print("\nMake sure you have set the appropriate API key in your environment.")
        print("For OpenAI: export OPENAI_API_KEY='your-key'")
        print("For Anthropic: export ANTHROPIC_API_KEY='your-key'")
        sys.exit(1)

    # Initialize history
    history = ChatHistory()

    # System prompt
    system_messages = []
    if system_prompt:
        system_messages.append(SystemMessage(content=system_prompt))

    print("\n" + "=" * 80)
    print("CLI CHAT APPLICATION")
    print("=" * 80)
    print(f"History Mode: {history_mode.upper()}")
    print(f"Model: {model}")
    print("\nCommands:")
    print("  /exit or /quit - Exit the chat")
    print("  /clear - Clear chat history")
    print("  /history - Display chat history")
    print("=" * 80 + "\n")

    # Handle selective history mode
    selected_history = []
    if history_mode == "selective":
        selected_history = select_history_messages(history)
        if selected_history:
            print(f"\nIncluding {len(selected_history)} message(s) in context.\n")
    elif history_mode == "full":
        selected_history = history.get_messages()
        if selected_history:
            print(f"\nIncluding full history ({len(selected_history)} messages).\n")

    while True:
        try:
            # Get user input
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

            # Build message context based on history mode
            messages = system_messages.copy()

            if history_mode == "full":
                # Include all previous messages
                messages.extend(convert_to_langchain_messages(history.get_messages()))
            elif history_mode == "selective":
                # Include only selected messages
                messages.extend(convert_to_langchain_messages(selected_history))
            # For "none" mode, no history is added

            # Add current user message
            messages.append(HumanMessage(content=user_input))

            # Get AI response
            print("\nAssistant: ", end="", flush=True)

            try:
                response = llm.invoke(messages)
                assistant_message = response.content
                print(assistant_message + "\n")

                # Save to history
                history.add_message("user", user_input)
                history.add_message("assistant", assistant_message)

                # Update selected history for full mode
                if history_mode == "full":
                    selected_history = history.get_messages()
                # For selective mode, optionally add new exchange to selected history
                elif history_mode == "selective":
                    # Ask if user wants to include this exchange in context
                    include = input("\nInclude this exchange in context? (y/n, default=y): ").strip().lower()
                    if include != "n":
                        selected_history.append({"role": "user", "content": user_input, "timestamp": datetime.now().isoformat()})
                        selected_history.append({"role": "assistant", "content": assistant_message, "timestamp": datetime.now().isoformat()})

            except Exception as e:
                print(f"Error getting response: {e}\n")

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

Examples:
  python chat.py --mode full
  python chat.py --mode none --model gpt-4
  python chat.py --mode selective --system "You are a helpful coding assistant"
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
        "--clear-history",
        action="store_true",
        help="Clear chat history before starting"
    )

    args = parser.parse_args()

    # Clear history if requested
    if args.clear_history:
        history = ChatHistory()
        history.clear_history()
        print("Chat history cleared.\n")

    # Start chat loop
    chat_loop(
        history_mode=args.mode,
        model=args.model,
        system_prompt=args.system
    )


if __name__ == "__main__":
    main()
