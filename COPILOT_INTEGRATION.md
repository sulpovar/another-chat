# Copilot Integration Guide

This document explains how to integrate GitHub Copilot and other copilot services with the workflow system.

## GitHub Copilot Integration

### Overview

The system supports integration with [GitHub Copilot](https://github.com/features/copilot) through the `langchain-github-copilot` package. This allows you to use GitHub Copilot's AI capabilities within your workflows and chat sessions.

**Package:** [langchain-github-copilot on PyPI](https://pypi.org/project/langchain-github-copilot/)

### Installation

```bash
pip install langchain-github-copilot
```

Or install all dependencies including GitHub Copilot:

```bash
pip install -r requirements.txt
```

### Setup

1. **Generate a GitHub Token**: The GitHub Copilot integration requires a GitHub Token for authentication.

   ```bash
   # Run the setup script from the langchain-github-copilot package
   python -m langchain_github_copilot.setup
   ```

   This will create a `.env` file with your GitHub Token.

2. **Token Expiration**: Note that GitHub tokens expire after 25 minutes. You'll need to regenerate them periodically. The package maintainers are working on automatic token refresh.

### Usage

#### Command Line

Use GitHub Copilot as your model:

```bash
# Using 'github-copilot' as model name
python chat.py --model github-copilot

# Alternative names (all work the same)
python chat.py --model copilot
python chat.py --model gh-copilot
```

#### In Workflows

Specify GitHub Copilot for specific agents in your YAML configuration:

```yaml
workflow:
  name: "Example with GitHub Copilot"
  entry_point: "agent1"

agents:
  - name: "copilot_agent"
    role: "Code Assistant"
    model: "github-copilot"  # Use GitHub Copilot for this agent
    system_prompt: "You are a helpful coding assistant..."
    tools: []

  - name: "standard_agent"
    role: "General Assistant"
    model: "claude-sonnet-4-5-20250929"  # Use Claude for this agent
    system_prompt: "You are a general assistant..."
    tools: []

edges:
  - from: "START"
    to: "copilot_agent"
  - from: "copilot_agent"
    to: "standard_agent"
  - from: "standard_agent"
    to: "END"

tools: []
```

#### Example Workflow File

```bash
python chat.py \
  --workflow workflow_copilot_example.yaml \
  --model claude-sonnet-4-5-20250929 \
  --message "Help me write a function"
```

In this example:
- The `copilot_agent` uses GitHub Copilot (specified in YAML)
- The `standard_agent` uses the default model from command line (Claude Sonnet)

### Features

- **Per-Agent Selection**: Use GitHub Copilot for specific agents while using other models for different agents
- **Seamless Integration**: Works with the existing workflow system
- **Tool Support**: Can be combined with built-in tools and MCP servers

### Limitations

1. **Token Expiration**: GitHub tokens expire after 25 minutes and must be regenerated
2. **API Restrictions**: Subject to GitHub Copilot's API limitations and usage policies
3. **Package Dependency**: Requires separate installation of `langchain-github-copilot`

### Troubleshooting

#### "langchain-github-copilot is not installed"

```bash
pip install langchain-github-copilot
```

#### "Authentication failed" or "Token expired"

Regenerate your GitHub token:

```bash
python -m langchain_github_copilot.setup
```

#### "Import error: ChatGitHubCopilot"

Ensure you're using the latest version:

```bash
pip install --upgrade langchain-github-copilot
```

## Microsoft Copilot Integration

### Status: Not Available as Standalone Package

**Important:** There is no package named `langchain-microsoft-copilot`. Microsoft Copilot integration is available through different approaches:

### Available Alternatives

#### 1. CopilotKit

[CopilotKit](https://pypi.org/project/copilotkit/) is a Python SDK for building AI copilots that works with LangChain:

```bash
pip install copilotkit
```

- Official Python SDK for CopilotKit
- Released: February 6, 2026
- Supports integration with LangGraph and LangChain
- Allows building custom AI copilots

**Documentation:** [CopilotKit Blog](https://www.copilotkit.ai/blog/how-to-build-a-frontend-for-langchain-deep-agents-with-copilotkit)

#### 2. Azure OpenAI with LangChain

Use Azure OpenAI models through LangChain:

```bash
pip install langchain-openai
```

```python
from langchain_openai import AzureChatOpenAI

llm = AzureChatOpenAI(
    azure_endpoint="https://your-endpoint.openai.azure.com/",
    api_key="your-api-key",
    api_version="2023-05-15",
    deployment_name="your-deployment"
)
```

**Reference:** [Build a Copilot on Azure Code-First with Langchain](https://azure.github.io/Cloud-Native/60DaysOfIA/build-a-copilot-on-azure-code-first-with-langchain/)

#### 3. Microsoft Copilot Studio with A2A/JSON-RPC

For integration with Microsoft Copilot Studio, use the Agent-to-Agent (A2A) approach:

- Works with agents built in LangChain, Semantic Kernel, AutoGen, or custom frameworks
- Uses JSON-RPC protocol
- Requires Microsoft 365 SDK

**Reference:** [Building Python Agents with Microsoft 365 SDK](https://microsoft.github.io/mcscatblog/posts/A2A-Dad-jokes-Building-Python-Agents-with-Microsoft-365-SDK-for-MCS/)

#### 4. Direct OpenAI Models (Microsoft-Backed)

Since Microsoft backs OpenAI, you can use OpenAI models which power many Microsoft Copilot services:

```bash
python chat.py --model gpt-4
python chat.py --model gpt-4-turbo
python chat.py --model gpt-3.5-turbo
```

These models are already supported through LiteLLM in the current system.

## Comparison: GitHub Copilot vs Microsoft Alternatives

| Feature | GitHub Copilot | CopilotKit | Azure OpenAI | Copilot Studio |
|---------|----------------|------------|--------------|----------------|
| **Package** | `langchain-github-copilot` | `copilotkit` | `langchain-openai` | Microsoft 365 SDK |
| **LangChain Support** | ✅ Direct | ✅ Direct | ✅ Direct | ✅ A2A Protocol |
| **Authentication** | GitHub Token | API Key | Azure Key | Microsoft 365 |
| **Cost** | GitHub Copilot subscription | Variable | Azure billing | Microsoft 365 |
| **Best For** | Code assistance | Custom copilots | Enterprise Azure | Microsoft ecosystem |
| **Setup Complexity** | Low | Low | Medium | High |

## Use Cases

### When to Use GitHub Copilot

- Code generation and assistance
- Already using GitHub Copilot subscription
- Quick integration with LangChain
- Prototyping and development

### When to Use CopilotKit

- Building custom AI copilots
- Need frontend integration
- Want flexibility in model choice
- Creating specialized assistants

### When to Use Azure OpenAI

- Enterprise deployment
- Need Azure security and compliance
- Already using Azure infrastructure
- Require dedicated capacity

### When to Use OpenAI Models Directly

- Maximum flexibility
- Cost optimization
- Standard LLM capabilities
- No specific copilot branding needed

## Configuration Examples

### Mixed Model Workflow

```yaml
workflow:
  name: "Multi-Copilot Workflow"
  entry_point: "router"

agents:
  - name: "router"
    role: "Request Router"
    model: "claude-sonnet-4-5-20250929"  # Use Claude for routing
    system_prompt: "Route requests to appropriate agents..."

  - name: "code_assistant"
    role: "Code Generator"
    model: "github-copilot"  # Use GitHub Copilot for code
    system_prompt: "Generate high-quality code..."

  - name: "general_assistant"
    role: "General Helper"
    model: "gpt-4"  # Use GPT-4 for general tasks
    system_prompt: "Provide helpful responses..."

  - name: "reviewer"
    role: "Code Reviewer"
    model: "claude-opus-4-5-20251101"  # Use Opus for review
    system_prompt: "Review code for quality..."
```

### Cost-Optimized Configuration

```yaml
# Use GitHub Copilot for code, cheaper models for other tasks
agents:
  - name: "coder"
    model: "github-copilot"  # Best for code

  - name: "validator"
    model: "gpt-3.5-turbo"  # Cheap for simple validation

  - name: "analyzer"
    model: "claude-sonnet-4-5-20250929"  # Balanced for analysis
```

## Security Considerations

1. **Token Management**: GitHub tokens should be kept secure and not committed to version control
2. **API Keys**: Use environment variables for all API keys
3. **Data Privacy**: Review each service's data handling policies
4. **Compliance**: Ensure chosen solution meets your compliance requirements

## Resources

### GitHub Copilot
- [langchain-github-copilot PyPI](https://pypi.org/project/langchain-github-copilot/)
- [GitHub Copilot Features](https://github.com/features/copilot)

### Microsoft & LangChain
- [Microsoft and LangChain: AI Security for Open Source on Azure](https://developer.microsoft.com/blog/microsoft-and-langchain-leading-the-way-in-ai-security-for-open-source-on-azure)
- [Build a Copilot on Azure with Langchain](https://azure.github.io/Cloud-Native/60DaysOfIA/build-a-copilot-on-azure-code-first-with-langchain/)

### General
- [CopilotKit](https://www.copilotkit.ai/)
- [LangChain Documentation](https://python.langchain.com/)

## Version History

- **v1.0** (2026-02-08)
  - Initial GitHub Copilot integration
  - Documentation for Microsoft Copilot alternatives
  - Support for per-agent copilot selection

## Support

For issues:
- GitHub Copilot: Check [langchain-github-copilot issues](https://github.com/codenjoyme/copilot-mcp-langchain)
- General workflow: See main README.md
- Test integration: See TESTING_README.md
