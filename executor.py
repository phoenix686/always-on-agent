from storage import add_memory, add_reminder, get_memories, get_reminders


def create_reminder(arguments):
    created = add_reminder(arguments.task, arguments.date, arguments.time)
    if not created:
        print(
            f"Reminder already exists: {arguments.task} "
            f"on {arguments.date} at {arguments.time}"
        )
        return

    print(
        f"Reminder created: {arguments.task} "
        f"on {arguments.date} at {arguments.time}"
    )


def save_memory(arguments):
    add_memory(arguments.content)
    print(f"Memory saved: {arguments.content}")


def list_tasks(arguments):
    reminders = get_reminders()
    if not reminders:
        print("No saved reminders")
        return

    print("Saved reminders:")
    for reminder in reminders:
        print(f"- {reminder['task']} on {reminder['date']} at {reminder['time']}")


def list_memories(arguments):
    memories = get_memories()
    if not memories:
        print("No saved memories")
        return

    print("Saved memories:")
    for memory in memories:
        print(f"- {memory['content']}")


def handle_no_action(arguments):
    print(f"No action taken: {arguments.reason}")


def execute_tool(tool_call):
    if tool_call.tool == "create_reminder":
        return create_reminder(tool_call.arguments)

    if tool_call.tool == "save_memory":
        return save_memory(tool_call.arguments)

    if tool_call.tool == "list_tasks":
        return list_tasks(tool_call.arguments)

    if tool_call.tool == "list_memories":
        return list_memories(tool_call.arguments)

    if tool_call.tool == "no_action":
        return handle_no_action(tool_call.arguments)

    raise ValueError(f"Unsupported tool: {tool_call.tool}")
