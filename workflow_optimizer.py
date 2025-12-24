"""
Workflow Optimizer Module

Generates improved workflows and strategies based on past failure analysis.
Helps the agent refine its approach over time by learning from mistakes.
"""

from typing import Any, Dict, List, Optional
from utils import logger


class WorkflowOptimizer:
    """
    Optimizes agent workflows based on failure history and past experiences.
    Uses LLM to generate improved execution strategies.
    """
    
    def __init__(self, llm_provider, failure_analyzer):
        """
        Initialize the WorkflowOptimizer.
        
        Args:
            llm_provider: An LLMProvider instance for generating improvements.
            failure_analyzer: A FailureAnalyzer instance for accessing failure history.
        """
        self.provider = llm_provider
        self.failure_analyzer = failure_analyzer
    
    def generate_improved_workflow(self, task: str) -> Dict[str, Any]:
        """
        Creates an improved workflow for a task based on past failures.
        
        Args:
            task: The task description to create a workflow for.
            
        Returns:
            A dictionary containing the improved workflow strategy.
        """
        logger.info(f"🔄 Generating improved workflow for: {task[:50]}...")
        
        # Get context from past failures
        failure_context = self.failure_analyzer.get_failure_context(task)
        
        if not failure_context:
            # No relevant failures, return default workflow
            return {
                "strategy": "default",
                "steps": ["Execute task directly"],
                "precautions": [],
                "fallback": None
            }
        
        prompt = f"""
        Based on these past failures and their solutions:
        
        {failure_context}
        
        Design an improved workflow for this new task: "{task}"
        
        Provide your response as a structured approach with:
        1. Main strategy (1-2 sentences)
        2. Step-by-step execution plan
        3. Precautions to take based on past failures
        4. Fallback approach if main strategy fails
        
        Be specific and actionable.
        """
        
        workflow = {
            "strategy": "improved",
            "steps": [],
            "precautions": [],
            "fallback": None,
            "raw_suggestion": ""
        }
        
        if self.provider:
            try:
                suggestion = self.provider.generate_content(prompt)
                workflow["raw_suggestion"] = suggestion
                workflow["steps"] = self._parse_steps(suggestion)
                workflow["precautions"] = self._parse_precautions(suggestion)
                logger.info("✨ Improved workflow generated successfully")
            except Exception as e:
                logger.error(f"Failed to generate improved workflow: {e}")
        
        return workflow
    
    def suggest_tool_improvements(self, tool_name: str, errors: List[str]) -> str:
        """
        Suggests code improvements for a failing tool.
        
        Args:
            tool_name: The name of the tool that's failing.
            errors: List of error messages the tool has produced.
            
        Returns:
            A string with code improvement suggestions.
        """
        if not self.provider:
            return "No LLM provider available for suggestions."
        
        error_summary = "\n".join(f"- {e}" for e in errors[:5])
        
        prompt = f"""
        A tool named '{tool_name}' has been failing with these errors:
        
        {error_summary}
        
        Suggest specific code improvements to fix these issues.
        Focus on:
        1. Error handling improvements
        2. Input validation
        3. Edge case handling
        4. Code robustness
        
        Provide concrete code snippets where helpful.
        """
        
        try:
            return self.provider.generate_content(prompt)
        except Exception as e:
            logger.error(f"Failed to generate tool improvements: {e}")
            return f"Failed to generate suggestions: {e}"
    
    def get_execution_strategy(self, task: str) -> Dict[str, Any]:
        """
        Returns a recommended execution strategy for a task.
        Takes into account failure history to recommend safer approaches.
        
        Args:
            task: The task description.
            
        Returns:
            A dictionary with execution recommendations.
        """
        relevant_failures = self.failure_analyzer.get_relevant_failures(task, limit=3)
        
        strategy = {
            "recommended_attempts": 3,
            "use_validation": True,
            "risk_level": "low",
            "notes": []
        }
        
        if relevant_failures:
            failure_count = len(relevant_failures)
            if failure_count >= 3:
                strategy["risk_level"] = "high"
                strategy["recommended_attempts"] = 5
                strategy["notes"].append(
                    f"High risk: {failure_count} similar tasks have failed before"
                )
            elif failure_count >= 1:
                strategy["risk_level"] = "medium"
                strategy["recommended_attempts"] = 4
                strategy["notes"].append(
                    f"Medium risk: {failure_count} similar task(s) have had issues"
                )
            
            # Add specific notes from past failures
            for failure in relevant_failures[:2]:
                if failure.get("improvement"):
                    strategy["notes"].append(
                        f"Tip: {failure['improvement'][:150]}..."
                    )
        
        return strategy
    
    def _parse_steps(self, suggestion: str) -> List[str]:
        """Extracts step-by-step items from an LLM suggestion."""
        steps = []
        lines = suggestion.split('\n')
        for line in lines:
            line = line.strip()
            # Look for numbered steps or bullet points
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                # Clean up the line
                clean_line = line.lstrip('0123456789.-•) ').strip()
                if clean_line and len(clean_line) > 5:
                    steps.append(clean_line)
        return steps[:10]  # Limit to 10 steps
    
    def _parse_precautions(self, suggestion: str) -> List[str]:
        """Extracts precautions/warnings from an LLM suggestion."""
        precautions = []
        lower_text = suggestion.lower()
        
        # Look for precaution-related keywords
        keywords = ['caution', 'warning', 'careful', 'avoid', 'don\'t', 'ensure', 'make sure']
        
        for line in suggestion.split('\n'):
            line_lower = line.lower().strip()
            if any(kw in line_lower for kw in keywords):
                clean_line = line.strip().lstrip('0123456789.-•) ').strip()
                if clean_line and len(clean_line) > 10:
                    precautions.append(clean_line)
        
        return precautions[:5]  # Limit to 5 precautions
