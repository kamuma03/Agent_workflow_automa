import os
import importlib.util
import sys
from typing import Callable, Dict, Any
from utils import logger

class ToolRegistry:
    """
    Manages the storage and loading of tool scripts.
    It handles dynamic importing of Python files from the tools directory.
    """
    def __init__(self, tools_dir: str = "tools"):
        """
        Initialize the registry.
        
        Args:
            tools_dir (str): The directory where tool scripts are stored.
        """
        self.tools_dir = tools_dir
        self.tools: Dict[str, Callable] = {}
        self._ensure_tools_dir()
        self._load_existing_tools()

    def _ensure_tools_dir(self):
        if not os.path.exists(self.tools_dir):
            os.makedirs(self.tools_dir)

    def _load_existing_tools(self):
        for filename in os.listdir(self.tools_dir):
            if filename.endswith(".py") and not filename.startswith("__"):
                tool_name = filename[:-3]
                self._load_tool_from_file(tool_name)

    def _load_tool_from_file(self, tool_name: str):
        """
        Dynamically loads a Python module from a file and registers its main function.
        """
        file_path = os.path.join(self.tools_dir, f"{tool_name}.py")
        try:
            # Create a module spec from the file location
            spec = importlib.util.spec_from_file_location(tool_name, file_path)
            if spec and spec.loader:
                # Create a new module based on the spec
                module = importlib.util.module_from_spec(spec)
                sys.modules[tool_name] = module
                # Execute the module to define its functions/classes
                spec.loader.exec_module(module)
                
                # Heuristic to find the entry point function:
                # 1. Look for a function with the same name as the tool (preferred).
                if hasattr(module, tool_name):
                    self.tools[tool_name] = getattr(module, tool_name)
                    logger.info(f"Loaded tool: {tool_name}")
                else:
                    # 2. Fallback: look for generic names like 'run' or 'execute'.
                    if hasattr(module, 'run'):
                        self.tools[tool_name] = getattr(module, 'run')
                        logger.info(f"Loaded tool: {tool_name} (entry point: run)")
                    elif hasattr(module, 'execute'):
                        self.tools[tool_name] = getattr(module, 'execute')
                        logger.info(f"Loaded tool: {tool_name} (entry point: execute)")
                    else:
                        logger.warning(f"Could not find entry point for tool {tool_name}")
        except Exception as e:
            logger.error(f"Failed to load tool {tool_name}: {e}")

    def get_tool(self, name: str) -> Callable | None:
        return self.tools.get(name)

    def list_tools(self) -> list[str]:
        return list(self.tools.keys())

    def register_tool(self, name: str, code: str):
        """
        Saves a new tool to the filesystem and loads it into memory.
        """
        file_path = os.path.join(self.tools_dir, f"{name}.py")
        with open(file_path, "w") as f:
            f.write(code)
        logger.info(f"Saved new tool to {file_path}")
        # Immediately load the tool so it's available for use
        self._load_tool_from_file(name)
