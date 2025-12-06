# Agent Workflow Automation

A self-building agent capable of dynamically generating Python tools using LLMs to solve tasks. This project explores the concept of an agent that expands its own capabilities on the fly by writing and registering new code tools.

## Features

- **Dynamic Tool Generation**: The agent uses an LLM (via Google Generative AI) to write Python functions for tasks it doesn't already know how to do.
- **Tool Persistence**: Generated tools are saved to a local registry and can be reused in future sessions.
- **Dual Modes**: 
    - **Single-task Mode**: execute a one-off command.
    - **Interactive Mode**: stay in a loop to perform multiple tasks.

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Agent_workflow_automa
   ```

2. Create and activate a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up your API key:
   
   The agent supports **Google Gemini**, **OpenAI**, and **Anthropic Claude**.
   
   **Default: Google Gemini**
   ```bash
   export LLM_PROVIDER=google
   export GOOGLE_API_KEY=your_key_here
   ```

   **OpenAI**
   ```bash
   export LLM_PROVIDER=openai
   export OPENAI_API_KEY=your_key_here
   ```

   **Anthropic**
   ```bash
   export LLM_PROVIDER=anthropic
   export ANTHROPIC_API_KEY=your_key_here
   ```

## Usage

### Single Task
Run the agent with a specific task in quotes:

```bash
python main.py "calculate the 10th fibonacci number"
```

### Interactive Mode
Start an interactive session:

```bash
python main.py --interactive
```

Type `exit` or `quit` to leave interactive mode.

## Project Structure

- `main.py`: Entry point for the CLI.
- `agent.py`: Core agent logic that orchestrates tool check, generation, and execution.
- `tool_generator.py`: Handles the prompt engineering and interaction with the LLM to generate code.
- `tool_registry.py`: Manages saving, loading, and importing tool functions.
- `tools/`: Directory where generated tool modules are stored.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
