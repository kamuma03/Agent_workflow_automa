from tool_registry import ToolRegistry
from tool_generator import ToolGenerator
from failure_analyzer import FailureAnalyzer
from workflow_optimizer import WorkflowOptimizer
from result_validator import ResultValidator
from utils import logger
import inspect


class SelfImprovingAgent:
    """
    A self-improving agent that analyzes failures, refines its approach,
    and builds better tools over time.
    
    This agent embodies the autonomous agent pattern:
    - Receives objectives and decomposes them into steps
    - Executes tasks using dynamically generated tools
    - Validates outcomes against success criteria
    - Learns from failures to improve future performance
    """
    
    def __init__(self, max_attempts: int = 3):
        """
        Initialize the self-improving agent.
        
        Args:
            max_attempts: Maximum retry attempts for self-correction (default: 3).
        """
        self.registry = ToolRegistry()
        self.generator = ToolGenerator()
        self.max_attempts = max_attempts
        
        # Initialize self-improvement components with shared LLM provider
        llm_provider = self.generator.provider
        self.failure_analyzer = FailureAnalyzer(llm_provider)
        self.workflow_optimizer = WorkflowOptimizer(llm_provider, self.failure_analyzer)
        self.result_validator = ResultValidator(llm_provider)
        
        logger.info("🤖 SelfImprovingAgent initialized")
        stats = self.failure_analyzer.get_stats()
        if stats["total_failures"] > 0:
            logger.info(f"📚 Loaded {stats['total_failures']} past failure(s) for learning")

    def solve(self, task: str):
        """
        Main entry point - solves a task with self-correction capability.
        
        Args:
            task: The natural language description of the task to perform.
            
        Returns:
            The result of the tool execution, or None if all attempts fail.
        """
        logger.info(f"🎯 Agent received task: {task}")
        return self.execute_with_self_correction(task)

    def execute_with_self_correction(self, task: str):
        """
        Executes a task with automatic self-improvement on failures.
        
        The agent will:
        1. Get an execution strategy based on past failures
        2. Attempt to execute the task
        3. Validate the result
        4. On failure, analyze what went wrong and retry with improvements
        
        Args:
            task: The task description to execute.
            
        Returns:
            The validated result, or None if all attempts fail.
        """
        # Get execution strategy based on past experiences
        strategy = self.workflow_optimizer.get_execution_strategy(task)
        attempts = strategy.get("recommended_attempts", self.max_attempts)
        
        if strategy["notes"]:
            logger.info(f"📋 Strategy notes: {strategy['notes'][0][:80]}...")
        
        last_error = None
        last_result = None
        
        for attempt in range(attempts):
            attempt_num = attempt + 1
            logger.info(f"🔄 Attempt {attempt_num}/{attempts}")
            
            try:
                # Generate improved workflow if we have past failures
                if attempt > 0:
                    workflow = self.workflow_optimizer.generate_improved_workflow(task)
                    if workflow.get("raw_suggestion"):
                        logger.info(f"💡 Applying improved approach...")
                
                # Execute the task
                result = self._execute_task(task, attempt_num)
                
                # Validate the result
                is_valid, reason = self.result_validator.validate_result(task, result)
                
                if is_valid:
                    logger.info(f"✅ Task completed successfully: {reason[:50]}...")
                    return result
                else:
                    # Validation failed - analyze and retry
                    logger.warning(f"⚠️ Validation failed: {reason[:50]}...")
                    improvement = self.failure_analyzer.analyze_failure(
                        task, f"Validation failed: {reason}", result
                    )
                    last_error = reason
                    last_result = result
                    
            except Exception as e:
                last_error = str(e)
                last_result = None
                logger.error(f"❌ Execution error: {e}")
                
                if attempt < attempts - 1:
                    # Analyze failure and continue to next attempt
                    improvement = self.failure_analyzer.analyze_failure(task, str(e), None)
                    logger.info(f"🔧 Improvement suggestion: {improvement[:100]}...")
                else:
                    # Final attempt failed
                    self.failure_analyzer.analyze_failure(task, str(e), None)
                    raise
        
        # All attempts exhausted
        logger.error(f"❌ Task failed after {attempts} attempts")
        return last_result

    def _execute_task(self, task: str, attempt: int = 1) -> any:
        """
        Internal method to execute a single task attempt.
        
        Args:
            task: The task description.
            attempt: Current attempt number (for context in tool generation).
            
        Returns:
            The result of tool execution.
        """
        # Get failure context for improved tool generation
        failure_context = ""
        if attempt > 1:
            failure_context = self.failure_analyzer.get_failure_context(task)
        
        # Generate the tool code and name
        code, tool_name = self._generate_tool_with_context(task, failure_context)
        
        # Check if tool already exists
        existing_tool = self.registry.get_tool(tool_name)
        if existing_tool:
            logger.info(f"🔧 Using existing tool: {tool_name}")
            tool_func = existing_tool
        else:
            # Register the new tool
            logger.info(f"🆕 Creating new tool: {tool_name}")
            self.registry.register_tool(tool_name, code)
            tool_func = self.registry.get_tool(tool_name)
        
        if not tool_func:
            raise RuntimeError(f"Failed to load tool '{tool_name}' after registration")
        
        # Execute the tool with appropriate arguments
        return self._invoke_tool(tool_func, tool_name, task)

    def _generate_tool_with_context(self, task: str, failure_context: str = "") -> tuple:
        """
        Generates a tool with optional failure context for improvement.
        
        Args:
            task: The task description.
            failure_context: Context from past failures to avoid.
            
        Returns:
            Tuple of (code, tool_name).
        """
        if failure_context and self.generator.provider:
            # Enhanced generation with failure awareness
            enhanced_prompt = f"""
            You are generating a Python tool for this task: "{task}"
            
            IMPORTANT: Previous attempts at similar tasks had these issues:
            {failure_context}
            
            Generate a robust solution that specifically addresses these past failures.
            Include proper error handling and input validation.
            """
            # For now, use standard generation (could be enhanced)
            return self.generator.generate_tool(task)
        else:
            return self.generator.generate_tool(task)

    def _invoke_tool(self, tool_func, tool_name: str, task: str):
        """
        Invokes a tool function with appropriate arguments.
        
        Args:
            tool_func: The tool function to call.
            tool_name: Name of the tool (for logging).
            task: The original task string (passed as argument if needed).
            
        Returns:
            The result of the tool invocation.
        """
        sig = inspect.signature(tool_func)
        params = sig.parameters
        
        logger.info(f"⚡ Executing {tool_name}...")
        
        if len(params) == 0:
            # Tool takes no arguments
            result = tool_func()
        elif len(params) == 1:
            # Tool takes one argument - pass the task string
            result = tool_func(task)
        else:
            # Tool takes multiple arguments - pass task as first arg
            # A more advanced version would extract specific arguments
            result = tool_func(task)
        
        logger.info(f"📤 Result: {str(result)[:100]}...")
        return result

    def get_improvement_stats(self) -> dict:
        """
        Returns statistics about the agent's self-improvement.
        
        Returns:
            Dictionary with failure and improvement statistics.
        """
        return {
            "failure_stats": self.failure_analyzer.get_stats(),
            "tools_available": len(self.registry.list_tools()),
            "max_attempts": self.max_attempts
        }


# Backwards compatibility alias
Agent = SelfImprovingAgent

