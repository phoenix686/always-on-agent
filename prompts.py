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

Routing examples:
- "Remember that I prefer tea" -> save_memory
- "I prefer quiet mornings" -> save_memory
- "Remind me to study tomorrow" -> create_reminder
- "What tasks do I have?" -> list_tasks
- "What do you remember about me?" -> list_memories
- "What is photosynthesis?" -> no_action

Reminder extraction rule:
For "Remind me to study tomorrow at 10am", return
{{"tool":"create_reminder","arguments":{{"task":"study","date":"tomorrow","time":"10:00"}}}}.
The task must not contain the date or time.

Return only one JSON object with this shape:
{{"tool": "allowed tool name", "arguments": {{}}}}

Never invent tool names. Do not include Markdown or explanations outside the JSON.
""".strip()
