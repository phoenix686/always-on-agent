import unittest

from agent import run_with_repair


class AgentHarnessTests(unittest.TestCase):
    def test_valid_json_string_is_accepted(self):
        response = '{"tool":"no_action","arguments":{"reason":"Question only"}}'

        result = run_with_repair("What is photosynthesis?", lambda messages: response)

        self.assertEqual(result.tool, "no_action")

    def test_invalid_response_is_repaired(self):
        responses = [
            '{"tool":"create_reminder","arguments":{"time":"10am"}}',
            '{"tool":"create_reminder","arguments":{"task":"Study","date":"tomorrow","time":"10am"}}',
        ]

        result = run_with_repair(
            "Remind me to study tomorrow at 10am.",
            lambda messages: responses.pop(0),
        )

        self.assertEqual(result.tool, "create_reminder")
        self.assertEqual(result.arguments.task, "Study")

    def test_retry_limit_stops_infinite_retries(self):
        with self.assertRaises(RuntimeError):
            run_with_repair(
                "Create a reminder.",
                lambda messages: '{"tool":"unknown","arguments":{}}',
                max_attempts=2,
            )

    def test_memory_retrieval_tool_is_valid(self):
        response = '{"tool":"list_memories","arguments":{}}'

        result = run_with_repair("What do you remember about me?", lambda messages: response)

        self.assertEqual(result.tool, "list_memories")


if __name__ == "__main__":
    unittest.main()
