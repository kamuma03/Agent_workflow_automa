"""
Tool Registry Module

This module manages the persistence and dynamic loading of generated tools.
It acts as a "memory" for the agent, allowing tools to be saved, loaded,
and reused across sessions.

Key responsibilities:
- Persisting generated tool code to the filesystem
- Dynamically importing Python modules at runtime
- Maintaining an in-memory registry of available tools
- Finding the correct entry point function in each tool

The registry uses Python's importlib to dynamically load modules,
making generated tools immediately available for execution without
needing to restart the agent.

Tool Storage:
- Tools are stored as Python files in the 'tools/' directory
- Each tool is a standalone Python module with a main function
- Tools persist across agent restarts

Author: Agent Workflow Automation Project
License: MIT
"""

import os
import importlib.util
import sys
from typing import Callable, Dict, Any
from utils import logger


class ToolRegistry:
    """
    Manages the storage, loading, and retrieval of dynamically generated tools.
    
    This class provides a persistent tool store that:
    1. Saves generated Python code to disk for reuse
    2. Dynamically imports tool modules at runtime
    3. Maintains an in-memory cache of loaded tools
    4. Handles entry point detection for various function naming patterns
    
    Attributes:
        tools_dir: Directory where tool Python files are stored
        tools: Dictionary mapping tool names to their callable functions
    """
    
    def __init__(self, tools_dir: str = "tools"):
        """
        Initialize the Tool Registry.
        
        Creates the tools directory if it doesn't exist and loads any
        previously saved tools into memory.
        
        Args:
            tools_dir: The directory where tool scripts are stored.
                      Defaults to 'tools/' in the current working directory.
        """
        self.tools_dir = tools_dir
        self.tools: Dict[str, Callable] = {}
        
        # Ensure the tools directory exists
        self._ensure_tools_dir()
        
        # Load any existing tools from previous sessions
        self._load_existing_tools()

    def _ensure_tools_dir(self):
        """Creates the tools directory if it doesn't already exist."""
        if not os.path.exists(self.tools_dir):
            os.makedirs(self.tools_dir)
            logger.info(f"📁 Created tools directory: {self.tools_dir}")

    def _load_existing_tools(self):
        """
        Loads all existing tool files from the tools directory.
        
        Scans the tools directory for Python files and attempts to load
        each one. This enables tool persistence across agent restarts.
        """
        tool_count = 0
        for filename in os.listdir(self.tools_dir):
            # Only load .py files, skip __pycache__ and similar
            if filename.endswith(".py") and not filename.startswith("__"):
                tool_name = filename[:-3]  # Remove .py extension
                self._load_tool_from_file(tool_name)
                tool_count += 1
        
        if tool_count > 0:
            logger.info(f"📦 Loaded {tool_count} existing tool(s) from {self.tools_dir}/")

    def _load_tool_from_file(self, tool_name: str):
        """
        Dynamically loads a Python module from a file and registers its main function.
        
        Uses Python's importlib to load the module at runtime. Attempts to find
        the entry point function using the following priority:
        1. Function with the same name as the tool (e.g., tool 'calculator' -> function 'calculator()')
        2. Function named 'run()'
        3. Function named 'execute()'
        
        Args:
            tool_name: The name of the tool (without .py extension).
        """
        file_path = os.path.join(self.tools_dir, f"{tool_name}.py")
        
        try:
            # Create a module spec from the file location
            # This tells Python how to load the module
            spec = importlib.util.spec_from_file_location(tool_name, file_path)
            
            if spec and spec.loader:
                # Create a new module object based on the spec
                module = importlib.util.module_from_spec(spec)
                
                # Register the module in sys.modules so imports work correctly
                sys.modules[tool_name] = module
                
                # Execute the module code to define its functions and classes
                spec.loader.exec_module(module)
                
                # Find the entry point function using a priority-based heuristic:
                
                # Priority 1: Function with the same name as the tool (most common)
                if hasattr(module, tool_name):
                    self.tools[tool_name] = getattr(module, tool_name)
                    logger.info(f"🔧 Loaded tool: {tool_name}")
                    
                # Priority 2: Generic 'run' function
                elif hasattr(module, 'run'):
                    self.tools[tool_name] = getattr(module, 'run')
                    logger.info(f"🔧 Loaded tool: {tool_name} (entry point: run)")
                    
                # Priority 3: Generic 'execute' function
                elif hasattr(module, 'execute'):
                    self.tools[tool_name] = getattr(module, 'execute')
                    logger.info(f"🔧 Loaded tool: {tool_name} (entry point: execute)")
                    
                else:
                    # No suitable entry point found
                    logger.warning(f"⚠️ Could not find entry point for tool {tool_name}")
                    
        except Exception as e:
            logger.error(f"❌ Failed to load tool {tool_name}: {e}")

    def get_tool(self, name: str) -> Callable | None:
        """
        Retrieves a tool function by name.
        
        Args:
            name: The name of the tool to retrieve.
            
        Returns:
            The tool's callable function, or None if not found.
        """
        return self.tools.get(name)

    def list_tools(self) -> list[str]:
        """
        Returns a list of all available tool names.
        
        Returns:
            List of tool name strings currently loaded in the registry.
        """
        return list(self.tools.keys())

    def register_tool(self, name: str, code: str):
        """
        Saves a new tool to the filesystem and loads it into memory.
        
        This method:
        1. Writes the Python code to a file in the tools directory
        2. Dynamically imports the new module
        3. Registers the tool's entry point function
        
        Args:
            name: The name for the new tool (will be used as filename).
            code: The Python source code for the tool.
        """
        file_path = os.path.join(self.tools_dir, f"{name}.py")
        
        # Write the code to disk for persistence
        with open(file_path, "w") as f:
            f.write(code)
        logger.info(f"💾 Saved new tool to {file_path}")
        
        # Immediately load the tool so it's available for use
        self._load_tool_from_file(name)

    def remove_tool(self, name: str) -> bool:
        """
        Removes a tool from the registry and deletes its file.
        
        Args:
            name: The name of the tool to remove.
            
        Returns:
            True if the tool was removed, False if it wasn't found.
        """
        if name in self.tools:
            del self.tools[name]
            
            file_path = os.path.join(self.tools_dir, f"{name}.py")
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"🗑️ Removed tool: {name}")
                return True
        
        return False

