import sys

from agent import run_with_repair
from executor import execute_tool
from model_client import LlamaCppClient, as_generator
from tools import get_output_schema


def main():
    if len(sys.argv) < 2:
        raise SystemExit('Usage: python live_main.py "your request"')

    user_message = " ".join(sys.argv[1:])
    client = LlamaCppClient()
    generator = as_generator(client, get_output_schema())

    validated_call = run_with_repair(user_message, generator)
    print("Executing validated call:")
    execute_tool(validated_call)


if __name__ == "__main__":
    main()
