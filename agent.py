from pydantic import ValidationError

from prompts import build_system_prompt
from tools import validate_tool_call


def run_with_repair(user_message, generate_response, max_attempts=3):
    """Generate a tool call and retry when the response fails validation."""
    messages = [
        {
            "role": "system",
            "content": build_system_prompt(),
        },
        {
            "role": "user",
            "content": user_message,
        }
    ]

    for attempt in range(1, max_attempts + 1):
        response = generate_response(messages)

        try:
            validated_call = validate_tool_call(response)
            print(f"Valid response received on attempt {attempt}")
            return validated_call
        except (ValidationError, ValueError, TypeError, KeyError) as error:
            print(f"Attempt {attempt} failed validation")

            if attempt == max_attempts:
                raise RuntimeError(
                    "Model failed to produce a valid tool call"
                ) from error

            messages.append(
                {
                    "role": "assistant",
                    "content": str(response),
                }
            )
            messages.append(
                {
                    "role": "user",
                    "content": (
                        "Your previous response was invalid. "
                        "Return corrected JSON only.\n\n"
                        f"Validation error:\n{error}"
                    ),
                }
            )

