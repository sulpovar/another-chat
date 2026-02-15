"""
LangGraph workflow loader for defining and loading agentic workflows from JSON/YAML files.
"""

import json
import yaml
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Union

try:
    from typing import TypedDict, Annotated
except ImportError:
    try:
        from typing_extensions import TypedDict, Annotated
    except ImportError:
        # Fallback for very old Python versions
        TypedDict = dict
        Annotated = None

from langchain_core.messages import HumanMessage, AIMessage

# Try to import GitHub Copilot support
try:
    from langchain_github_copilot import ChatGitHubCopilot
    GITHUB_COPILOT_AVAILABLE = True
except ImportError:
    GITHUB_COPILOT_AVAILABLE = False
    ChatGitHubCopilot = None

try:
    from langgraph.graph import StateGraph, END
    from langgraph.graph.message import add_messages
    from langgraph.prebuilt import ToolNode
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False
    StateGraph = None
    ToolNode = None
    END = None
    add_messages = None


def update_current_agent(left: str, right: str) -> str:
    """Reducer for current_agent - just use the latest value."""
    return right if right else left

def update_workflow_context(left: Dict[str, Any], right: Dict[str, Any]) -> Dict[str, Any]:
    """Reducer for workflow_context - merge dictionaries."""
    if not left:
        return right
    if not right:
        return left
    return {**left, **right}

class AgentState(TypedDict):
    """State structure for multi-agent workflows."""
    messages: Annotated[List[Any], add_messages]
    current_agent: Annotated[str, update_current_agent]
    workflow_context: Annotated[Dict[str, Any], update_workflow_context]


class WorkflowLoader:
    """Loads and builds LangGraph workflows from configuration files."""

    def __init__(self, llm, tools: List[Any] = None):
        """
        Initialize workflow loader.

        Args:
            llm: The language model to use for agents
            tools: List of available tools for agents
        """
        if not LANGGRAPH_AVAILABLE:
            raise ImportError("LangGraph is not installed. Install with: pip install langgraph")

        self.llm = llm
        self.tools = tools or []
        self.agents = {}
        self.workflow = None

    def load_from_file(self, file_path: str) -> None:
        """
        Load workflow configuration from JSON or YAML file.

        Supports file references using {{file:path/to/file.txt}} syntax.
        File paths are relative to the workflow configuration file.

        Args:
            file_path: Path to configuration file (.json or .yaml/.yml)
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Workflow file not found: {file_path}")

        # Load file based on extension
        with open(path, 'r') as f:
            if path.suffix in ['.yaml', '.yml']:
                config = yaml.safe_load(f)
            elif path.suffix == '.json':
                config = json.load(f)
            else:
                raise ValueError(f"Unsupported file format: {path.suffix}. Use .json, .yaml, or .yml")

        # Process file references in the configuration
        config = self._process_file_references(config, path.parent)

        self._build_workflow(config)

    def _process_file_references(self, obj: Any, base_path: Path) -> Any:
        """
        Recursively process file references in configuration.

        Supports syntax: {{file:path/to/file.txt}}
        File paths are relative to base_path.

        Args:
            obj: Configuration object (dict, list, or string)
            base_path: Base directory for resolving relative file paths

        Returns:
            Processed object with file references replaced
        """
        if isinstance(obj, dict):
            # Process dictionary recursively
            return {key: self._process_file_references(value, base_path) for key, value in obj.items()}

        elif isinstance(obj, list):
            # Process list recursively
            return [self._process_file_references(item, base_path) for item in obj]

        elif isinstance(obj, str):
            # Look for file references in string
            # Pattern: {{file:path/to/file.txt}}
            pattern = r'\{\{file:([^}]+)\}\}'

            def replace_file_ref(match):
                file_path = match.group(1).strip()
                full_path = base_path / file_path

                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    return content
                except FileNotFoundError:
                    raise FileNotFoundError(
                        f"Referenced file not found: {full_path}\n"
                        f"(referenced as {{{{file:{file_path}}}}})"
                    )
                except Exception as e:
                    raise RuntimeError(
                        f"Error reading file {full_path}: {e}\n"
                        f"(referenced as {{{{file:{file_path}}}}})"
                    )

            # Replace all file references in the string
            return re.sub(pattern, replace_file_ref, obj)

        else:
            # Return other types as-is (numbers, booleans, None)
            return obj

    def _build_workflow(self, config: Dict[str, Any]) -> None:
        """
        Build LangGraph workflow from configuration.

        Config structure:
        {
            "workflow": {
                "name": "Multi-Agent System",
                "description": "A multi-agent workflow",
                "entry_point": "planner"
            },
            "agents": [
                {
                    "name": "planner",
                    "role": "Planning Agent",
                    "system_prompt": "You are a planning agent...",
                    "tools": ["get_current_time"],
                    "next": ["executor", "reviewer"]
                },
                ...
            ],
            "edges": [
                {
                    "from": "planner",
                    "to": "executor",
                    "condition": "should_execute"
                },
                ...
            ]
        }
        """
        if not config.get("workflow"):
            raise ValueError("Configuration must have a 'workflow' section")

        if not config.get("agents"):
            raise ValueError("Configuration must have an 'agents' section")

        workflow_config = config["workflow"]
        agents_config = config["agents"]
        edges_config = config.get("edges", [])

        # Create state graph
        workflow = StateGraph(AgentState)

        # Build agents and add as nodes
        for agent_config in agents_config:
            agent_name = agent_config["name"]
            agent_node = self._create_agent_node(agent_config)
            workflow.add_node(agent_name, agent_node)
            self.agents[agent_name] = agent_config

        # Set entry point
        entry_point = workflow_config.get("entry_point")
        if entry_point:
            workflow.set_entry_point(entry_point)
        elif agents_config:
            # Default to first agent
            workflow.set_entry_point(agents_config[0]["name"])

        # First pass: expand wildcard edges and skip START edges
        expanded_edges = []
        for edge_config in edges_config:
            from_node = edge_config["from"]

            # Skip edges from "START" - entry point is already set
            if from_node == "START":
                print(f"skipping START edge (entry point already set): START -> {edge_config['to']}")
                continue

            # Expand wildcard edges to all agent nodes
            if from_node == "*":
                print(f"expanding wildcard edge: * [{edge_config.get('condition')}] -> {edge_config['to']}")
                for agent_config in agents_config:
                    agent_name = agent_config["name"]
                    agent_edge = edge_config.copy()
                    agent_edge["from"] = agent_name
                    expanded_edges.append(agent_edge)
                    print(f"  - {agent_name} [{edge_config.get('condition')}] -> {edge_config['to']}")
            else:
                expanded_edges.append(edge_config)

        # Second pass: group edges by type and source node
        conditional_edges_by_node = {}
        regular_edges = []

        for edge_config in expanded_edges:
            from_node = edge_config["from"]
            condition = edge_config.get("condition")

            if condition:
                # Group conditional edges by source node
                if from_node not in conditional_edges_by_node:
                    conditional_edges_by_node[from_node] = []
                conditional_edges_by_node[from_node].append(edge_config)
            else:
                # Regular edge
                regular_edges.append(edge_config)

        # Add regular edges
        for edge_config in regular_edges:
            from_node = edge_config["from"]
            to_node = edge_config["to"]

            if to_node == "END":
                to_node = END

            print(f"adding edge: {from_node} -> {to_node}")
            workflow.add_edge(from_node, to_node)

        # Add conditional edges (grouped by source node)
        for from_node, edges in conditional_edges_by_node.items():
            print(f"adding conditional edges from: {from_node} with {len(edges)} conditions")
            for edge in edges:
                print(f"  - condition: {edge.get('condition')} -> {edge['to']}")

            # Create combined router and mapping
            router_func = self._create_combined_router(edges)

            # Build mapping of condition names to target nodes
            mapping = {}
            for edge in edges:
                condition_name = edge.get("condition")
                to_node = edge["to"]
                if to_node == "END":
                    to_node = END
                mapping[condition_name] = to_node

            workflow.add_conditional_edges(
                from_node,
                router_func,
                mapping
            )

        # Compile workflow with recursion limit to prevent infinite loops
        self.workflow = workflow.compile(
            checkpointer=None,
            interrupt_before=None,
            interrupt_after=None,
            debug=False
        )

    def _create_agent_node(self, agent_config: Dict[str, Any]) -> callable:
        """Create an agent node function."""
        agent_name = agent_config["name"]
        system_prompt = agent_config.get("system_prompt", f"You are {agent_name}")

        # Get agent-specific model or use default
        agent_model_name = agent_config.get("model")

        # Create agent-specific LLM if model is specified, otherwise use default
        if agent_model_name:
            # Check if user specified GitHub Copilot
            if agent_model_name.lower() in ['github-copilot', 'copilot', 'gh-copilot']:
                if not GITHUB_COPILOT_AVAILABLE:
                    raise ImportError(
                        "langchain-github-copilot is not installed. "
                        "Install with: pip install langchain-github-copilot"
                    )
                agent_llm = ChatGitHubCopilot(temperature=0.7)
                print(f"[WORKFLOW] Agent '{agent_name}' using GitHub Copilot")
            else:
                from langchain_litellm import ChatLiteLLM
                agent_llm = ChatLiteLLM(model=agent_model_name, temperature=0.7)
        else:
            agent_llm = self.llm
            agent_model_name = "default"

        # Escape curly braces in system prompt
        system_prompt = system_prompt.replace("{", "{{").replace("}", "}}")

        # Filter tools for this agent if specified
        agent_tools = self.tools
        if agent_config.get("tools"):
            tool_names = set(agent_config["tools"])
            agent_tools = [t for t in self.tools if t.name in tool_names]

        def agent_node(state: AgentState) -> AgentState:
            """Execute agent."""
            print(f"[AGENT] Executing agent: {agent_name} (model: {agent_model_name})")
            messages = state["messages"]

            # Get last user message
            last_message = messages[-1] if messages else HumanMessage(content="")
            user_input = last_message.content if hasattr(last_message, 'content') else str(last_message)

            # Handle empty or whitespace-only input (API limitation)
            if not user_input or not user_input.strip():
                user_input = "[empty input]"

            print(f"[AGENT] Input: {user_input[:100]}")

            # Create prompt with system message and conversation history
            from langchain_core.messages import SystemMessage

            print(f"[AGENT] Building message list...")
            # Build the full message list for the LLM using proper Message objects
            llm_messages = [SystemMessage(content=system_prompt)]

            # Add conversation history (excluding the last message which we'll add as user input)
            for msg in messages[:-1]:
                llm_messages.append(msg)

            # Add the current user input
            llm_messages.append(HumanMessage(content=user_input))
            print(f"[AGENT] Built {len(llm_messages)} messages for LLM")

            # If agent has tools, bind them to the LLM
            if agent_tools:
                print(f"[AGENT] Binding {len(agent_tools)} tools to LLM")
                llm_with_tools = agent_llm.bind_tools(agent_tools)
                print(f"[AGENT] Invoking LLM with tools...")
                response_msg = llm_with_tools.invoke(llm_messages)
                print(f"[AGENT] Got LLM response")

                # Handle tool calls if present
                if hasattr(response_msg, 'tool_calls') and response_msg.tool_calls:
                    # Execute tool calls
                    tool_results = []
                    for tool_call in response_msg.tool_calls:
                        tool_name = tool_call.get('name')
                        tool_args = tool_call.get('args', {})

                        # Find and execute the tool
                        for tool in agent_tools:
                            if tool.name == tool_name:
                                try:
                                    result = tool.invoke(tool_args)
                                    tool_results.append(f"Tool {tool_name} result: {result}")
                                except Exception as e:
                                    tool_results.append(f"Tool {tool_name} error: {str(e)}")
                                break

                    # If we executed tools, get final response with tool results
                    if tool_results:
                        llm_messages.append(AIMessage(content=response_msg.content))
                        llm_messages.append(HumanMessage(content="Tool results:\n" + "\n".join(tool_results)))
                        final_response = agent_llm.invoke(llm_messages)
                        response = AIMessage(content=final_response.content)
                    else:
                        response = AIMessage(content=response_msg.content)
                else:
                    response = AIMessage(content=response_msg.content)
            else:
                # No tools, just invoke LLM directly
                print(f"[AGENT] No tools, invoking LLM directly...")
                response_msg = agent_llm.invoke(llm_messages)
                print(f"[AGENT] Got LLM response: {response_msg.content[:100]}")
                response = AIMessage(content=response_msg.content)

            return {
                "messages": [response],
                "current_agent": agent_name,
                "workflow_context": state.get("workflow_context", {})
            }

        return agent_node

    def _create_combined_router(self, edges: List[Dict[str, Any]]) -> callable:
        """Create a combined routing function for multiple conditional edges from the same node."""

        def router(state: AgentState) -> str:
            """Route to next agent based on conditions."""
            messages = state["messages"]
            last_message = messages[-1] if messages else None

            if not last_message:
                # Check if there's a task_complete condition, if so return that
                for edge in edges:
                    if edge.get("condition") == "task_complete":
                        print(f"[ROUTER] No message, routing to: task_complete")
                        return "task_complete"
                # Otherwise return first condition
                result = edges[0].get("condition", "END")
                print(f"[ROUTER] No message, routing to: {result}")
                return result

            content = last_message.content.lower() if hasattr(last_message, 'content') else ""
            print(f"[ROUTER] Evaluating message: {content[:100]}")

            # Evaluate each condition in order
            for edge in edges:
                condition = edge.get("condition")

                if self._evaluate_condition(condition, content, state):
                    print(f"[ROUTER] Condition matched: {condition}")
                    return condition

            # If no condition matches, check if there's a completion condition or context condition
            # This provides better defaults for simple queries
            for edge in edges:
                condition = edge.get("condition")
                if condition == "task_complete":
                    # For simple queries with no special keywords, assume task is complete
                    print(f"[ROUTER] No match, defaulting to: task_complete")
                    return "task_complete"
                elif condition == "task_requires_context":
                    # Fallback to context agent for general queries
                    print(f"[ROUTER] No match, defaulting to: task_requires_context")
                    return "task_requires_context"

            # Last resort: return first condition
            result = edges[0].get("condition", "END")
            print(f"[ROUTER] No match, last resort: {result}")
            return result

        return router

    def _evaluate_condition(self, condition: str, content: str, state: AgentState) -> bool:
        """Evaluate a routing condition."""
        # Task type conditions
        if condition == "task_requires_planning":
            return "plan" in content or "design" in content or "architecture" in content

        elif condition == "task_requires_context":
            return "context" in content or "understand" in content or "analyze" in content

        elif condition == "task_is_bug_fix":
            return "bug" in content or "fix" in content or "error" in content or "debug" in content

        elif condition == "task_is_testing":
            return "test" in content or "verify" in content or "validate" in content

        elif condition == "task_is_documentation":
            return "document" in content or "doc" in content or "readme" in content

        elif condition == "task_complete":
            return ("complete" in content or "done" in content or "finish" in content or
                   "error:" in content or "failed:" in content)

        # Testing flow conditions
        elif condition == "all_tests_passed":
            return "pass" in content or "success" in content

        elif condition == "tests_failed":
            return "fail" in content or "error" in content

        # Review conditions
        elif condition == "review_approved":
            return "approve" in content or "looks good" in content or "lgtm" in content

        elif condition == "needs_changes":
            return "change" in content or "modify" in content or "update" in content

        # Execution conditions
        elif condition == "command_execution_needed":
            return "run" in content or "execute" in content or "command" in content

        # Generic conditions
        elif condition == "should_continue":
            return "continue" in content and not ("finish" in content or "done" in content)

        elif condition == "should_execute":
            return "execute" in content or "run" in content

        elif condition == "start_process":
            # For starting a process - matches when NOT a test result or completion message
            return not ("test passed" in content or "test failed" in content or
                       "success" in content or "completed successfully" in content or
                       "complete" in content or "done" in content or "finish" in content or
                       "error:" in content or "failed:" in content)

        # Default: condition not recognized
        return False

    def _create_router(self, condition: str, edge_config: Dict[str, Any]) -> callable:
        """Create a routing function for conditional edges (legacy, kept for compatibility)."""

        def router(state: AgentState) -> str:
            """Route to next agent based on condition."""
            # Simple routing based on message content or context
            messages = state["messages"]
            last_message = messages[-1] if messages else None

            if not last_message:
                return edge_config.get("default", END)

            content = last_message.content.lower() if hasattr(last_message, 'content') else ""

            # Basic condition evaluation
            if condition == "should_continue":
                # Check if "FINISH" or "DONE" in message
                if "finish" in content or "done" in content or "complete" in content:
                    return "END"
                return edge_config.get("default", END)

            elif condition == "should_execute":
                if "plan" in content or "execute" in content:
                    return edge_config.get("default", END)
                return "END"

            # Default routing
            return edge_config.get("default", END)

        return router

    def invoke(self, user_input: str, initial_state: Optional[Dict[str, Any]] = None, callbacks: List = None) -> Dict[str, Any]:
        """
        Execute the workflow with user input.

        Args:
            user_input: User's input message
            initial_state: Optional initial state
            callbacks: Optional callbacks for debugging/tracing

        Returns:
            Final state after workflow execution
        """
        if not self.workflow:
            raise RuntimeError("No workflow loaded. Call load_from_file() first.")

        # Initialize state from previous state or create fresh
        if initial_state and "messages" in initial_state:
            # Continue from previous state - append new user message to existing messages
            messages = initial_state.get("messages", [])
            messages.append(HumanMessage(content=user_input))
            state = {
                "messages": messages,
                "current_agent": initial_state.get("current_agent", ""),
                "workflow_context": initial_state.get("workflow_context", {})
            }
        else:
            # Fresh state - start new conversation
            state = {
                "messages": [HumanMessage(content=user_input)],
                "current_agent": "",
                "workflow_context": initial_state.get("workflow_context", {}) if initial_state else {}
            }

        # Build config with recursion limit and optional callbacks
        config = {"recursion_limit": 30}  # Limit to 30 agent executions
        if callbacks:
            config["callbacks"] = callbacks
            print(f"[DEBUG] Passing {len(callbacks)} callback(s) to workflow execution")

        # Execute workflow with recursion limit to prevent infinite loops
        result = self.workflow.invoke(state, config=config)

        return result


def load_workflow(file_path: str, llm, tools: List[Any] = None) -> WorkflowLoader:
    """
    Convenience function to load a workflow from a file.

    Args:
        file_path: Path to workflow configuration file
        llm: Language model to use
        tools: Available tools for agents

    Returns:
        Configured WorkflowLoader instance
    """
    loader = WorkflowLoader(llm, tools)
    loader.load_from_file(file_path)
    return loader
