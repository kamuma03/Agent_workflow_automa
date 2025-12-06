import os
import re
from llm_providers import create_provider
from utils import logger

class ToolGenerator:
    """
    Responsible for generating Python code for new tools using an LLM.
    """
    def __init__(self):
        """
        Initialize the generator. 
        Tries to load the configured LLM provider.
        If not found, falls back to a mock mode.
        """
        self.provider = create_provider()
        if not self.provider:
            logger.warning("No valid LLM provider config found. Tool generation will be in MOCK mode.")

    def generate_tool(self, task_description: str) -> tuple[str, str]:
        """
        Generates a Python tool based on the description.
        Returns (code, tool_name).
        """
        if not self.provider:
            return self._mock_generate(task_description)

        # Construct a prompt for the LLM.
        # We explicitly ask for a Python function and a specific format for the tool name.
        # This ensures we can programmatically extract the code and name later.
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
            # Call the Provider to generate the content
            content = self.provider.generate_content(prompt)
            return self._parse_response(content)
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            raise

    def _parse_response(self, content: str) -> tuple[str, str]:
        """
        Parses the raw text response from the LLM to extract the tool name and Python code.
        """
        # Extract tool name using regex to find the specific comment format requested in the prompt
        tool_name_match = re.search(r"#\s*tool_name:\s*([a-zA-Z0-9_]+)", content)
        tool_name = tool_name_match.group(1) if tool_name_match else "generated_tool"

        # Extract code block: look for markdown code fences ```python ... ```
        code_match = re.search(r"```python(.*?)```", content, re.DOTALL)
        if code_match:
            code = code_match.group(1).strip()
        else:
            # Fallback: if no code blocks, assume the whole text is code (minus any markdown ticks)
            code = content.strip()
            code = code.replace("```", "")

        return code, tool_name

    def _mock_generate(self, task_description: str) -> tuple[str, str]:
        logger.info("Generating mock tool...")
        tool_name = "mock_tool"
        code = f"""
def {tool_name}(*args, **kwargs):
    print("This is a mock tool executed for task: {task_description}")
    return "Mock Result"
"""
        return code, tool_name
