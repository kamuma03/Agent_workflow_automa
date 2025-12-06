import sys
import argparse
from agent import Agent
from utils import logger

def main():
    """
    Main entry point for the CLI application.
    Parses arguments and starts the agent in either single-task or interactive mode.
    """
    parser = argparse.ArgumentParser(description="Self-building Agent")
    parser.add_argument("task", nargs="?", help="The task description")
    parser.add_argument("--interactive", "-i", action="store_true", help="Run in interactive mode")
    
    args = parser.parse_args()
    
    agent = Agent()
    
    if args.interactive:
        # Interactive mode: Keep the agent running for multiple commands.
        logger.info("Starting interactive mode. Type 'exit' to quit.")
        while True:
            try:
                task = input(">> ")
                if task.lower() in ["exit", "quit"]:
                    break
                agent.solve(task)
            except KeyboardInterrupt:
                # Handle Ctrl+C gracefully
                break
    elif args.task:
        # Single task mode: Execute one task and exit.
        agent.solve(args.task)
    else:
        # No arguments provided: Show help.
        parser.print_help()

if __name__ == "__main__":
    main()
