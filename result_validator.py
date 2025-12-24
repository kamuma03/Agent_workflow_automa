"""
Result Validator Module

Validates tool execution results against task requirements using LLM.
Ensures that generated tools actually accomplish what was requested.
"""

from typing import Any, Tuple
from utils import logger


class ResultValidator:
    """
    Validates that tool execution results satisfy the original task requirements.
    Uses LLM to intelligently assess whether a result is acceptable.
    """
    
    def __init__(self, llm_provider):
        """
        Initialize the ResultValidator.
        
        Args:
            llm_provider: An LLMProvider instance for validation.
        """
        self.provider = llm_provider
    
    def validate_result(self, task: str, result: Any) -> Tuple[bool, str]:
        """
        Validates whether a result satisfies the task requirements.
        
        Args:
            task: The original task description.
            result: The result from tool execution.
            
        Returns:
            A tuple of (is_valid: bool, reason: str).
        """
        logger.info("🔍 Validating result against task requirements...")
        
        # Quick sanity checks before LLM validation
        if result is None:
            return False, "Result is None - execution likely failed"
        
        if isinstance(result, str) and "error" in result.lower():
            return False, f"Result contains error indicator: {result[:100]}"
        
        if isinstance(result, Exception):
            return False, f"Result is an exception: {str(result)}"
        
        # Use LLM for intelligent validation
        if not self.provider:
            # Without LLM, do basic validation
            return self._basic_validation(task, result)
        
        validation_prompt = f"""
        Evaluate whether this result successfully completes the task.
        
        Task: {task}
        Result: {result}
        
        Answer ONLY with one of these responses:
        - VALID: <brief explanation why it's successful>
        - INVALID: <brief explanation what's wrong or missing>
        
        Be strict but fair in your evaluation.
        """
        
        try:
            response = self.provider.generate_content(validation_prompt)
            response_upper = response.upper().strip()
            
            if response_upper.startswith("VALID"):
                reason = response.split(":", 1)[1].strip() if ":" in response else "Task completed successfully"
                logger.info(f"✅ Result validated: {reason[:50]}...")
                return True, reason
            else:
                reason = response.split(":", 1)[1].strip() if ":" in response else "Result did not meet requirements"
                logger.warning(f"❌ Validation failed: {reason[:50]}...")
                return False, reason
                
        except Exception as e:
            logger.error(f"Validation error: {e}")
            # Fall back to basic validation on LLM error
            return self._basic_validation(task, result)
    
    def extract_success_criteria(self, task: str) -> list:
        """
        Extracts expected success criteria from a task description.
        
        Args:
            task: The task description.
            
        Returns:
            A list of success criteria strings.
        """
        if not self.provider:
            return ["Task should complete without errors"]
        
        prompt = f"""
        Extract the key success criteria from this task:
        
        Task: {task}
        
        List 3-5 specific, measurable criteria that would indicate success.
        Format as a simple numbered list.
        """
        
        try:
            response = self.provider.generate_content(prompt)
            criteria = []
            for line in response.split('\n'):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-')):
                    clean = line.lstrip('0123456789.-) ').strip()
                    if clean:
                        criteria.append(clean)
            return criteria[:5]
        except Exception as e:
            logger.error(f"Failed to extract success criteria: {e}")
            return ["Task should complete without errors"]
    
    def score_result(self, result: Any, criteria: list) -> float:
        """
        Scores a result against a list of success criteria.
        
        Args:
            result: The execution result.
            criteria: List of success criteria strings.
            
        Returns:
            A confidence score between 0.0 and 1.0.
        """
        if not criteria:
            return 0.5  # Neutral score if no criteria
        
        if not self.provider:
            # Basic scoring without LLM
            if result is None:
                return 0.0
            elif isinstance(result, Exception):
                return 0.0
            else:
                return 0.7  # Assume reasonable success
        
        criteria_list = "\n".join(f"- {c}" for c in criteria)
        
        prompt = f"""
        Score this result against the success criteria.
        
        Result: {result}
        
        Success Criteria:
        {criteria_list}
        
        Respond with ONLY a number between 0 and 100 representing the percentage of criteria met.
        Just the number, nothing else.
        """
        
        try:
            response = self.provider.generate_content(prompt)
            # Extract number from response
            import re
            numbers = re.findall(r'\d+', response)
            if numbers:
                score = min(100, max(0, int(numbers[0])))
                return score / 100.0
        except Exception as e:
            logger.error(f"Failed to score result: {e}")
        
        return 0.5  # Default neutral score
    
    def _basic_validation(self, task: str, result: Any) -> Tuple[bool, str]:
        """
        Performs basic validation without LLM.
        
        Args:
            task: The task description.
            result: The execution result.
            
        Returns:
            A tuple of (is_valid: bool, reason: str).
        """
        # Check for common failure indicators
        if result is None:
            return False, "No result returned"
        
        result_str = str(result).lower()
        
        # Check for error indicators
        error_indicators = ['error', 'exception', 'failed', 'traceback', 'not found']
        for indicator in error_indicators:
            if indicator in result_str:
                return False, f"Result contains '{indicator}' - possible failure"
        
        # Check for empty results
        if isinstance(result, (str, list, dict)) and len(result) == 0:
            return False, "Result is empty"
        
        # Passed basic checks
        return True, "Basic validation passed (no LLM validation available)"
