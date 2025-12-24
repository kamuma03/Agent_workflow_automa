# 🤖 Self-Improving Agent

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

A **self-improving agent** that dynamically generates Python tools using LLMs to solve any task. This agent doesn't just execute tasks — it analyzes failures, refines its approach, and builds better tools over time. 🛠️

> **Key Innovation**: Unlike traditional agents that fail on errors, this agent learns from failures and automatically improves its approach on retry.

---

## ✨ Features

### 🧠 Self-Improving Capabilities
| Feature | Description |
|---------|-------------|
| **Failure Analysis** | Automatically analyzes what went wrong using LLM and suggests improvements |
| **Self-Correction** | Retries failed tasks with refined approaches (configurable, default: 3 attempts) |
| **Workflow Optimization** | Learns from past failures to improve future executions |
| **Result Validation** | Uses LLM to verify that outputs actually satisfy task requirements |
| **Persistent Learning** | Saves failure history to disk, learning persists across sessions |

### 🔧 Core Features
| Feature | Description |
|---------|-------------|
| **Dynamic Tool Generation** | Uses LLMs to write Python functions for any task |
| **Tool Persistence** | Generated tools are saved and reused across sessions |
| **Multi-Provider Support** | Ollama (default), Google Gemini, OpenAI, Anthropic |
| **Dual Modes** | Single-task execution or interactive mode |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     SelfImprovingAgent                          │
├─────────────────────────────────────────────────────────────────┤
│  solve(task)                                                    │
│      │                                                          │
│      ▼                                                          │
│  execute_with_self_correction()                                 │
│      │                                                          │
│      ├──► WorkflowOptimizer.get_execution_strategy()            │
│      │                                                          │
│      └──► for attempt in range(max_attempts):                   │
│              │                                                  │
│              ├──► _execute_task() ──► ToolGenerator             │
│              │                                                  │
│              ├──► ResultValidator.validate_result()             │
│              │                                                  │
│              └──► FailureAnalyzer.analyze_failure() (on fail)   │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Component Overview

| Component | File | Purpose |
|-----------|------|---------|
| **SelfImprovingAgent** | `agent.py` | Main orchestrator with self-correction loop |
| **FailureAnalyzer** | `failure_analyzer.py` | Logs and analyzes failures using LLM |
| **WorkflowOptimizer** | `workflow_optimizer.py` | Generates improved strategies from history |
| **ResultValidator** | `result_validator.py` | Validates outputs against task requirements |
| **ToolGenerator** | `tool_generator.py` | Creates Python tools from natural language |
| **ToolRegistry** | `tool_registry.py` | Persists and loads tools dynamically |

---

## 📦 Installation

### Prerequisites
- Python 3.8 or higher
- [Ollama](https://ollama.ai/) (recommended for local inference)

### Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd Agent_workflow_automa

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Ollama (if using local inference)
ollama run qwen2.5:32b
```

---

## ⚙️ Configuration

### Default: Ollama (Local LLM - No API Key Required!)

The agent uses Ollama by default for local, private inference:

```bash
# Start Ollama with the default model
ollama run qwen2.5:32b

# Or configure a different model via environment variables
export OLLAMA_MODEL=llama3.2
export OLLAMA_BASE_URL=http://localhost:11434
```

### Alternative Providers

<details>
<summary><b>Google Gemini</b></summary>

```bash
export LLM_PROVIDER=google
export GOOGLE_API_KEY=your_key_here
```
</details>

<details>
<summary><b>OpenAI</b></summary>

```bash
export LLM_PROVIDER=openai
export OPENAI_API_KEY=your_key_here
```
</details>

<details>
<summary><b>Anthropic Claude</b></summary>

```bash
export LLM_PROVIDER=anthropic
export ANTHROPIC_API_KEY=your_key_here
```
</details>

---

## 🚀 Usage

### Command Line

```bash
# Single task
python3 main.py "calculate the 10th fibonacci number"

# Interactive mode
python3 main.py --interactive
```

### Programmatic Usage

```python
from agent import SelfImprovingAgent

# Create agent with custom settings
agent = SelfImprovingAgent(max_attempts=5)

# Solve a task - agent will retry with improvements on failure
result = agent.solve("create a function to reverse a string")

# Get self-improvement statistics
stats = agent.get_improvement_stats()
print(f"Total failures analyzed: {stats['failure_stats']['total_failures']}")
print(f"Tools available: {stats['tools_available']}")
```

### Interactive Mode Commands

| Command | Action |
|---------|--------|
| Any text | Execute as a task |
| `exit`, `quit`, or `q` | Exit interactive mode |
| Ctrl+C | Interrupt and exit |

---

## 🔄 How Self-Improvement Works

```mermaid
graph LR
    A[Task] --> B[Execute]
    B --> C{Valid?}
    C -->|Yes| D[✅ Success]
    C -->|No| E[Analyze Failure]
    E --> F[Log & Learn]
    F --> G[Generate Improved Approach]
    G --> B
```

### The Self-Improvement Cycle

1. **Task Execution**: Agent receives a task and generates a tool using LLM
2. **Validation**: Result is validated against task requirements using LLM
3. **Failure Analysis**: If validation fails, the agent:
   - Logs the failure with full context
   - Uses LLM to analyze root cause
   - Generates improvement suggestions
4. **Retry with Learning**: On retry, the agent:
   - Retrieves relevant past failures
   - Generates an improved workflow strategy
   - Applies learnings to avoid past mistakes
5. **Persistence**: All failures and improvements are saved to `data/failure_log.json`

---

## 📁 Project Structure

```
Agent_workflow_automa/
├── main.py               # CLI entry point
├── agent.py              # SelfImprovingAgent - core orchestration
├── failure_analyzer.py   # Failure logging and LLM analysis
├── workflow_optimizer.py # Workflow improvement based on history
├── result_validator.py   # LLM-based result validation
├── tool_generator.py     # LLM prompt engineering for tool creation
├── tool_registry.py      # Tool persistence and dynamic loading
├── llm_providers.py      # Multi-provider LLM support (Ollama default)
├── utils.py              # Logging and data directory utilities
├── requirements.txt      # Python dependencies
├── tools/                # Generated tool modules (created at runtime)
└── data/                 # Failure logs and improvement history (gitignored)
```

---

## 🧪 Examples

### Example 1: Simple Calculation
```bash
$ python3 main.py "calculate factorial of 10"
🎯 Agent received task: calculate factorial of 10
🔨 Generating tool for: calculate factorial of 10...
✅ Generated tool: calculate_factorial
💾 Saved new tool to tools/calculate_factorial.py
⚡ Executing calculate_factorial...
✅ Task completed successfully
📤 Result: 3628800
```

### Example 2: Self-Correction in Action
```bash
$ python3 main.py "divide 10 by 0"
🎯 Agent received task: divide 10 by 0
🔄 Attempt 1/3
❌ Execution error: division by zero
🔍 Analyzing failure...
💡 Improvement suggestion: Add error handling for division by zero...
🔄 Attempt 2/3
💡 Applying improved approach...
✅ Task completed: Returns infinity or error message for division by zero
```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Built with [LangChain](https://langchain.com/) for LLM integration
- Powered by [Ollama](https://ollama.ai/) for local inference
- Inspired by autonomous agent research and self-improving AI systems
