from tool_registry import ToolRegistry
from tool_generator import ToolGenerator
from utils import logger
import inspect

class Agent:
    """
    The main Agent class that orchestrates the workflow.
    It receives a task, checks if a tool exists, generates one if needed,
    and then executes it.
    """
    def __init__(self):
        """
        Initialize the agent with a ToolRegistry and a ToolGenerator.
        """
        self.registry = ToolRegistry()
        self.generator = ToolGenerator()

    def solve(self, task: str):
        """
        Solves a given task by finding or creating a tool and executing it.
        
        Args:
            task (str): The natural language description of the task to perform.
            
        Returns:
            The result of the tool execution, or None if it fails.
        """
        logger.info(f"Agent received task: {task}")
        
        # 1. Check if we have a tool (Simple keyword match for now, or LLM choice in future)
        # For this demo, we'll ask the LLM: "Do I have a tool for this? If not, what tool should I build?"
        # But to keep it simple and "on the fly":
        # We will try to generate a tool for *every* new unique task if we don't find an exact name match.
        # A better approach: The agent decides.
        
        # Let's assume the task *is* the tool description for simplicity in this v1.
        # e.g. "calculate fibonacci" -> check if 'calculate_fibonacci' exists.
        
        # We'll use the generator to decide the tool name first? No, that's chicken/egg.
        
        # Strategy:
        # 1. We attempt to generate a tool for the task using the LLM.
        #    The LLM returns code and a suggested tool name.
        # 2. We check if a tool with that name already exists in our registry.
        #    - If it exists, we assume it's the right tool and use it (caching mechanism).
        #    - If it doesn't exist, we save the generated code to a new file and load it.
        
        logger.info("Deciding on action...")
        
        try:
            # Generate the tool code and name based on the user's task description.
            code, tool_name = self.generator.generate_tool(task)
            
            # Check if the tool is already registered.
            existing_tool = self.registry.get_tool(tool_name)
            if existing_tool:
                logger.info(f"Tool '{tool_name}' already exists. Using it.")
                tool_func = existing_tool
            else:
                # Register the new tool: writes to file and dynamically imports it.
                logger.info(f"Creating new tool: {tool_name}")
                self.registry.register_tool(tool_name, code)
                tool_func = self.registry.get_tool(tool_name)
            
            if not tool_func:
                logger.error("Failed to load tool after registration.")
                return

            # Execute the tool.
            # We inspect the function signature to determine how to call it.
            # This is a simple dynamic dispatch mechanism.
            sig = inspect.signature(tool_func)
            params = sig.parameters
            
            logger.info(f"Executing {tool_name}...")
            if len(params) == 0:
                # Case 1: Tool takes no arguments (e.g., "say hello")
                result = tool_func()
            elif len(params) == 1:
                # Case 2: Tool takes one argument. We pass the entire task string.
                # This allows the tool to parse the specific numbers/details from the prompt if needed.
                result = tool_func(task)
            else:
                # Case 3: Tool takes multiple arguments. 
                # For this simple implementation, we still just pass the task string as the first argument.
                # A more advanced agent would use an LLM to extract specific arguments (args/kwargs) from the task.
                result = tool_func(task) 
                
            logger.info(f"Result: {result}")
            return result

        except Exception as e:
            logger.error(f"Error during execution: {e}")
