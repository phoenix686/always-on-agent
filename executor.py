def create_reminder(arguments):
    print(
        f"Reminder created: {arguments.task} "
        f"on {arguments.date} at {arguments.time}"
    )


def save_memory(arguments):
    print(f"Memory saved: {arguments.content}")


def list_tasks(arguments):
    print("Pending tasks listed")


def handle_no_action(arguments):
    print(f"No action taken: {arguments.reason}")


def execute_tool(tool_call):
    if tool_call.tool == "create_reminder":
        return create_reminder(tool_call.arguments)

    if tool_call.tool == "save_memory":
        return save_memory(tool_call.arguments)

    if tool_call.tool == "list_tasks":
        return list_tasks(tool_call.arguments)

    if tool_call.tool == "no_action":
        return handle_no_action(tool_call.arguments)

    raise ValueError(f"Unsupported tool: {tool_call.tool}")