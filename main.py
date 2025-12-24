#!/usr/bin/env python3
"""
Main Entry Point - CLI Interface for the Self-Improving Agent

This module provides the command-line interface for interacting with the
SelfImprovingAgent. It supports two modes of operation:

1. Single-task mode: Execute a single task and exit
   $ python3 main.py "calculate fibonacci of 10"

2. Interactive mode: Continuous session for multiple tasks
   $ python3 main.py --interactive

The agent will automatically:
- Generate tools for tasks it doesn't know how to do
- Validate results and retry with improvements on failure
- Learn from past failures to improve future performance

Author: Agent Workflow Automation Project
License: MIT
"""

import sys
import argparse
from agent import Agent  # This is an alias for SelfImprovingAgent
from utils import logger


def main():
    """
    Main entry point for the CLI application.
    
    Parses command-line arguments and initializes the agent in either
    single-task or interactive mode. The agent uses self-improvement
    capabilities to handle failures gracefully.
    """
    # Set up argument parser with helpful descriptions
    parser = argparse.ArgumentParser(
        description="Self-Improving Agent - Dynamically generates and improves tools",
        epilog="Example: python3 main.py 'calculate the 10th fibonacci number'"
    )
    parser.add_argument(
        "task", 
        nargs="?", 
        help="The task description in natural language"
    )
    parser.add_argument(
        "--interactive", "-i", 
        action="store_true", 
        help="Run in interactive mode for multiple tasks"
    )
    
    args = parser.parse_args()
    
    # Initialize the self-improving agent
    # This loads any previous failure history for learning
    agent = Agent()
    
    if args.interactive:
        # Interactive mode: Continuous loop for multiple tasks
        logger.info("🚀 Starting interactive mode. Type 'exit' or 'quit' to stop.")
        logger.info("💡 The agent learns from failures across tasks in this session.")
        
        while True:
            try:
                # Prompt for user input
                task = input(">> ")
                
                # Check for exit commands
                if task.lower().strip() in ["exit", "quit", "q"]:
                    logger.info("👋 Goodbye!")
                    break
                
                # Skip empty input
                if not task.strip():
                    continue
                
                # Execute the task with self-correction
                agent.solve(task)
                
            except KeyboardInterrupt:
                # Handle Ctrl+C gracefully
                print()  # New line after ^C
                logger.info("👋 Interrupted. Goodbye!")
                break
            except EOFError:
                # Handle Ctrl+D (EOF)
                break
                
    elif args.task:
        # Single task mode: Execute one task and exit
        agent.solve(args.task)
    else:
        # No arguments provided: Show help and example usage
        parser.print_help()
        print("\n📝 Examples:")
        print("  python3 main.py 'say hello world'")
        print("  python3 main.py 'calculate fibonacci of 15'")
        print("  python3 main.py --interactive")


if __name__ == "__main__":
    main()

