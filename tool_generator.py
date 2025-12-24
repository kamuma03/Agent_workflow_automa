"""
Tool Generator Module

This module is responsible for dynamically generating Python code for new tools
using Large Language Models (LLMs). It forms the "creative" core of the agent,
enabling it to expand its capabilities on-the-fly.

How it works:
1. Receives a natural language task description
2. Constructs a carefully crafted prompt for the LLM
3. Parses the LLM response to extract valid Python code
4. Returns the code and a suggested tool name

The generated tools follow a consistent pattern:
- Named using snake_case convention
- Self-contained Python functions
- Can be dynamically loaded and executed

If no LLM provider is configured, falls back to mock mode for testing.

Author: Agent Workflow Automation Project
License: MIT
"""

import os
import re
from llm_providers import create_provider
from utils import logger


class ToolGenerator:
    """
    Generates Python tools from natural language descriptions using LLM.
    
    This class orchestrates the code generation process:
    1. Formats the task as an LLM prompt with clear instructions
    2. Calls the configured LLM provider to generate code
    3. Parses the response to extract clean, executable Python code
    
    Attributes:
        provider: The LLM provider instance (Ollama, OpenAI, etc.)
    """
    
    def __init__(self):
        """
        Initialize the ToolGenerator.
        
        Attempts to create an LLM provider based on environment configuration.
        If no valid provider is found, logs a warning and enables mock mode.
        """
        self.provider = create_provider()
        if not self.provider:
            logger.warning("⚠️ No valid LLM provider config found. Tool generation will be in MOCK mode.")

    def generate_tool(self, task_description: str) -> tuple[str, str]:
        """
        Generates a Python tool based on a natural language description.
        
        This is the main entry point for tool generation. It constructs a
        detailed prompt that instructs the LLM to generate well-structured
        Python code with a specific naming convention.
        
        Args:
            task_description: Natural language description of what the tool should do.
                             Example: "calculate the fibonacci sequence"
        
        Returns:
            A tuple of (code, tool_name) where:
            - code: The generated Python source code as a string
            - tool_name: A snake_case identifier for the tool
        
        Raises:
            Exception: If the LLM call fails and no fallback is available.
        """
        # Fall back to mock generation if no LLM provider is available
        if not self.provider:
            return self._mock_generate(task_description)

        # Construct a detailed prompt for the LLM
        # The prompt includes specific formatting rules to ensure
        # we can programmatically extract the code and name later
        prompt = f"""
        You are an expert Python developer.
        Create a standalone Python function to accomplish the following task: "{task_description}".
        
        Rules:
        1. The code must be a valid Python script.
        2. It must contain a main function named after the tool's purpose (snake_case).
        3. The function should take arguments if necessary, or handle input internally if it's a script.
        4. Return ONLY the python code block.
        5. Also suggest a short, unique name for this tool (snake_case) on the very first line as a comment like: # tool_name: my_tool
        
        Example Output:
        # tool_name: calculate_sum
        def calculate_sum(a, b):
            return a + b
        """

        try:
            # Call the LLM provider to generate the tool code
            logger.info(f"🔨 Generating tool for: {task_description[:50]}...")
            content = self.provider.generate_content(prompt)
            
            # Parse the response to extract code and tool name
            return self._parse_response(content)
            
        except Exception as e:
            logger.error(f"❌ LLM generation failed: {e}")
            raise

    def _parse_response(self, content: str) -> tuple[str, str]:
        """
        Parses the raw LLM response to extract the tool name and Python code.
        
        This method handles various response formats:
        - Markdown code blocks (```python ... ```)
        - Plain code with tool_name comment
        - Raw code without formatting
        
        Args:
            content: The raw text response from the LLM.
        
        Returns:
            A tuple of (code, tool_name).
        """
        # Step 1: Extract tool name from the special comment format
        # Pattern: # tool_name: my_tool_name
        tool_name_match = re.search(r"#\s*tool_name:\s*([a-zA-Z0-9_]+)", content)
        tool_name = tool_name_match.group(1) if tool_name_match else "generated_tool"

        # Step 2: Extract code from markdown code blocks if present
        # This handles the common LLM response format: ```python\ncode\n```
        code_match = re.search(r"```python(.*?)```", content, re.DOTALL)
        if code_match:
            code = code_match.group(1).strip()
        else:
            # Fallback: If no markdown code blocks, treat entire response as code
            # Remove any stray markdown backticks
            code = content.strip()
            code = code.replace("```", "")

        logger.info(f"✅ Generated tool: {tool_name}")
        return code, tool_name

    def _mock_generate(self, task_description: str) -> tuple[str, str]:
        """
        Generates a mock tool for testing when no LLM provider is available.
        
        This is useful for development and testing without incurring LLM costs
        or when running offline.
        
        Args:
            task_description: The task description (used in the mock output).
        
        Returns:
            A tuple of (mock_code, "mock_tool").
        """
        logger.info("🔧 Generating mock tool (no LLM provider available)...")
        tool_name = "mock_tool"
        
        # Generate a simple mock function that echoes the task
        code = f'''
def {tool_name}(*args, **kwargs):
    """Mock tool generated for testing."""
    print("This is a mock tool executed for task: {task_description}")
    return "Mock Result"
'''
        return code, tool_name

