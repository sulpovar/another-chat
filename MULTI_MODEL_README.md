# Per-Agent Model Selection

## Overview

The workflow system now supports specifying different models for individual agents. Each agent can use a custom model, while agents without a specified model use the default from the command line.

## Feature Implementation

### YAML Configuration

Add a `model` field to any agent in your workflow:

```yaml
agents:
  - name: "balanced_agent"
    role: "Balanced Agent"
    model: "claude-sonnet-4-5-20250929"  # Specific model
    system_prompt: "You are a balanced agent..."
    tools: []

  - name: "default_agent"
    role: "Standard Agent"
    # No model specified - uses command line default
    system_prompt: "You are using the default model..."
    tools: []

  - name: "powerful_agent"
    role: "Complex Reasoning Agent"
    model: "claude-opus-4-5-20251101"  # More powerful model
    system_prompt: "You are a powerful agent..."
    tools: []
```

**Note:** Model names should match the Claude API model identifiers. Do not include provider prefixes like `anthropic/` - just use the model name directly (e.g., `claude-sonnet-4-5-20250929`).

### Model Selection Logic

1. **Agent-Specific Model**: If `model` field is present in agent config, that model is used
2. **Default Model**: If no `model` field, uses the model from command line `--model` flag
3. **Model Display**: Debug output shows which model each agent uses

### Debug Output

When running with debug mode, you'll see:

```
[AGENT] Executing agent: fast_agent (model: anthropic/claude-haiku-4-20250514)
[AGENT] Executing agent: default_agent (model: default)
[AGENT] Executing agent: powerful_agent (model: anthropic/claude-opus-4-5-20251101)
```

## Use Cases

### Cost Optimization

Use cheaper models for simple tasks, expensive models for complex reasoning:

```yaml
agents:
  - name: "validator"
    model: "anthropic/claude-haiku-4-20250514"  # Fast & cheap
    system_prompt: "Validate input format..."

  - name: "analyzer"
    model: "anthropic/claude-opus-4-5-20251101"  # Powerful & accurate
    system_prompt: "Perform deep analysis..."
```

### Speed vs Quality Trade-off

```yaml
agents:
  - name: "quick_response"
    model: "anthropic/claude-haiku-4-20250514"  # Fast response

  - name: "detailed_analysis"
    model: "anthropic/claude-sonnet-4-5-20250929"  # Balanced

  - name: "critical_decision"
    model: "anthropic/claude-opus-4-5-20251101"  # Most capable
```

### Specialized Models

Use models optimized for specific tasks:

```yaml
agents:
  - name: "code_generator"
    model: "anthropic/claude-sonnet-4-5-20250929"  # Good at coding

  - name: "text_summarizer"
    model: "anthropic/claude-haiku-4-20250514"  # Good for simple tasks
```

## Example Workflow

**File:** `workflow_multi_model_test.yaml`

This workflow demonstrates 3 different models:

- **Orchestrator**: Uses default (command line)
- **Agent A**: Uses Haiku (fast/cheap)
- **Agent B**: Uses default (command line)
- **Agent C**: Uses Sonnet (balanced)
- **Combinator**: Uses default (command line)

### Running the Example

```bash
# Run with Opus as default, specific agents use their own models
python chat.py \
  --workflow workflow_multi_model_test.yaml \
  --model claude-opus-4-5-20251101 \
  --message "test" \
  --one-shot \
  --mode full
```

Output will show:
```
[AGENT] Executing agent: orchestrator (model: default)
[AGENT] Executing agent: agent_a (model: anthropic/claude-haiku-4-20250514)
[AGENT] Executing agent: agent_b (model: default)
[AGENT] Executing agent: agent_c (model: anthropic/claude-sonnet-4-5-20250929)
[AGENT] Executing agent: combinator (model: default)
```

## Testing

### Quick Manual Test

```bash
# Test with Sonnet as default
python chat.py \
  --workflow workflow_multi_model_test.yaml \
  --model claude-sonnet-4-5-20250929 \
  --message "test" \
  --one-shot \
  2>&1 | grep "\[AGENT\] Executing"
```

Expected output:
```
[AGENT] Executing agent: orchestrator (model: default)
[AGENT] Executing agent: agent_a (model: anthropic/claude-haiku-4-20250514)
[AGENT] Executing agent: agent_b (model: default)
[AGENT] Executing agent: agent_c (model: anthropic/claude-sonnet-4-5-20250929)
```

### Automated Test

```bash
./test_multi_model_workflow.sh
```

## Model Options

Supported Claude 4.5 models (as of 2026-02-07):

- **claude-opus-4-5-20251101** - Most capable model, best for complex reasoning
- **claude-sonnet-4-5-20250929** - Balanced performance and cost

**Note:** Use the exact model IDs as shown above. Do not include provider prefixes like `anthropic/` in the YAML configuration - LiteLLM handles the routing automatically.

You can also use other LiteLLM-supported models by specifying their model IDs directly.

## Configuration Best Practices

### 1. Use Haiku for Simple Tasks

```yaml
- name: "input_validator"
  model: "anthropic/claude-haiku-4-20250514"
  system_prompt: "Check if input is valid..."
```

### 2. Use Sonnet for Standard Processing

```yaml
- name: "data_processor"
  model: "anthropic/claude-sonnet-4-5-20250929"
  system_prompt: "Process and transform data..."
```

### 3. Use Opus for Critical Decisions

```yaml
- name: "final_reviewer"
  model: "anthropic/claude-opus-4-5-20251101"
  system_prompt: "Make final decision on..."
```

### 4. Let Simple Agents Use Default

```yaml
- name: "message_router"
  # No model specified - uses command line default
  system_prompt: "Route messages to appropriate handler..."
```

## Cost Optimization Example

A workflow with smart model selection:

```yaml
workflow:
  name: "Cost-Optimized Pipeline"

agents:
  # Use Haiku for validation (cheap)
  - name: "validator"
    model: "anthropic/claude-haiku-4-20250514"

  # Use default for routing (flexible)
  - name: "router"
    # Uses command line model

  # Use Sonnet for processing (balanced)
  - name: "processor"
    model: "anthropic/claude-sonnet-4-5-20250929"

  # Use Opus for final QA (expensive but accurate)
  - name: "quality_checker"
    model: "anthropic/claude-opus-4-5-20251101"
```

Estimated cost savings: 40-60% compared to using Opus for everything!

## Troubleshooting

### Model Not Found

If you get a model error, check:
1. Model name is spelled correctly
2. Model is available in your region
3. You have API access to that model

### Unexpected Behavior

If an agent isn't using the expected model:
1. Check YAML syntax (correct indentation)
2. Verify `model` field is at agent level, not workflow level
3. Look for debug output: `[AGENT] Executing agent: X (model: Y)`

### Performance Issues

If workflow is slow:
1. Check which agents are using slow models (Opus)
2. Consider switching non-critical agents to Haiku or Sonnet
3. Use Opus only where accuracy is critical

## Implementation Details

### Code Changes

**workflow_loader.py:**
- Added `agent_model_name` extraction from agent config
- Create per-agent LLM instance if custom model specified
- Updated debug output to show model name
- All LLM invocations use `agent_llm` instead of `self.llm`

### Backward Compatibility

✓ Existing workflows without `model` field continue to work
✓ All agents use command line model if not specified
✓ No breaking changes to workflow format

## Files

- `workflow_multi_model_test.yaml` - Example workflow
- `test_multi_model_workflow.sh` - Automated test script
- `workflow_loader.py` - Implementation
- `MULTI_MODEL_README.md` - This documentation

## Future Enhancements

Potential improvements:
- Model temperature per agent
- Token limits per agent
- Fallback models if primary fails
- Cost tracking per agent
- Performance metrics per model
