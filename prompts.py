from tools import TOOL_DESCRIPTIONS


def build_system_prompt():
    """Build the compact always-loaded prompt for the single Liquid model."""
    tool_catalog = "\n".join(
        f"- {name}: {description}"
        for name, description in TOOL_DESCRIPTIONS.items()
    )

    return f"""
You are Pocket, a personal assistant.

Available tools:
{tool_catalog}

Return only one JSON object with this shape:
{{"tool": "allowed tool name", "arguments": {{}}}}

Never invent tool names. Do not include Markdown or explanations outside the JSON.
""".strip()
