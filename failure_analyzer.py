"""
Failure Analyzer Module

Tracks, analyzes, and learns from failures to improve agent performance.
Uses LLM to understand what went wrong and suggest improvements.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
from utils import logger, ensure_data_dir


class FailureAnalyzer:
    """
    Analyzes agent failures and maintains a log of failures with improvements.
    This enables the agent to learn from past mistakes and avoid repeating them.
    """
    
    def __init__(self, llm_provider):
        """
        Initialize the FailureAnalyzer.
        
        Args:
            llm_provider: An LLMProvider instance for analyzing failures.
        """
        self.provider = llm_provider
        self.failure_log: List[Dict[str, Any]] = []
        self.improvement_history: List[Dict[str, Any]] = []
        self.log_file = os.path.join(ensure_data_dir(), "failure_log.json")
        self._load_log()
    
    def analyze_failure(self, task: str, error: str, result: Any) -> str:
        """
        Analyzes a failure and suggests improvements.
        The agent critiques its own performance using LLM.
        
        Args:
            task: The task that was being executed.
            error: The error message or description of what went wrong.
            result: The (possibly partial) result from the failed execution.
            
        Returns:
            A string containing the improvement suggestion.
        """
        logger.info(f"🔍 Analyzing failure for task: {task[:50]}...")
        
        analysis_prompt = f"""
        You are an AI agent analyzing a task execution failure.
        
        Task Attempted: {task}
        Error Encountered: {error}
        Result Obtained: {result}
        
        Analyze what went wrong and provide:
        1. Root cause analysis
        2. Specific improvements to the approach
        3. Alternative strategies to try
        
        Be concise and actionable in your suggestions.
        """
        
        improvement = "Unable to analyze failure - no LLM provider available."
        
        if self.provider:
            try:
                improvement = self.provider.generate_content(analysis_prompt)
            except Exception as e:
                logger.error(f"Failed to analyze failure with LLM: {e}")
                improvement = f"Analysis failed: {str(e)}"
        
        # Log the failure with its analysis
        failure_entry = {
            "timestamp": datetime.now().isoformat(),
            "task": task,
            "error": str(error),
            "result": str(result) if result else None,
            "improvement": improvement
        }
        self.failure_log.append(failure_entry)
        self._save_log()
        
        logger.info(f"💡 Improvement suggestion generated and logged")
        return improvement
    
    def get_relevant_failures(self, task: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieves past failures that may be relevant to the current task.
        Uses keyword matching for now; could be enhanced with embeddings.
        
        Args:
            task: The current task description.
            limit: Maximum number of relevant failures to return.
            
        Returns:
            A list of relevant failure entries.
        """
        if not self.failure_log:
            return []
        
        # Simple keyword-based relevance (could be improved with embeddings)
        task_words = set(task.lower().split())
        
        scored_failures = []
        for failure in self.failure_log:
            failure_words = set(failure["task"].lower().split())
            overlap = len(task_words & failure_words)
            if overlap > 0:
                scored_failures.append((overlap, failure))
        
        # Sort by relevance score (descending) and return top N
        scored_failures.sort(key=lambda x: x[0], reverse=True)
        return [f[1] for f in scored_failures[:limit]]
    
    def get_failure_context(self, task: str) -> str:
        """
        Generates a context string from relevant past failures.
        This context can be injected into prompts to help avoid repeat failures.
        
        Args:
            task: The current task description.
            
        Returns:
            A formatted string of relevant failure context.
        """
        relevant = self.get_relevant_failures(task)
        if not relevant:
            return ""
        
        context_parts = []
        for i, failure in enumerate(relevant, 1):
            context_parts.append(
                f"Past Issue {i}:\n"
                f"  Task: {failure['task'][:100]}...\n"
                f"  Error: {failure['error'][:100]}...\n"
                f"  Fix: {failure['improvement'][:200]}..."
            )
        
        return "\n\n".join(context_parts)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Returns statistics about logged failures.
        
        Returns:
            A dictionary with failure statistics.
        """
        return {
            "total_failures": len(self.failure_log),
            "unique_tasks": len(set(f["task"] for f in self.failure_log)),
            "recent_failures": len([
                f for f in self.failure_log[-10:]
            ]) if self.failure_log else 0
        }
    
    def _save_log(self):
        """Persists the failure log to disk."""
        try:
            with open(self.log_file, 'w') as f:
                json.dump({
                    "failure_log": self.failure_log,
                    "improvement_history": self.improvement_history
                }, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save failure log: {e}")
    
    def _load_log(self):
        """Loads the failure log from disk if it exists."""
        if os.path.exists(self.log_file):
            try:
                with open(self.log_file, 'r') as f:
                    data = json.load(f)
                    self.failure_log = data.get("failure_log", [])
                    self.improvement_history = data.get("improvement_history", [])
                logger.info(f"📂 Loaded {len(self.failure_log)} previous failures from log")
            except Exception as e:
                logger.error(f"Failed to load failure log: {e}")
                self.failure_log = []
                self.improvement_history = []
