"""Offline smoke test: the anthropic SDK is importable and exposes a messages API."""

import unittest

import anthropic


class AnthropicImportTest(unittest.TestCase):
    def test_client_class_exposes_messages(self) -> None:
        self.assertTrue(hasattr(anthropic, "Anthropic"))
        self.assertTrue(hasattr(anthropic.Anthropic, "messages"))

    def test_client_instance_exposes_messages_without_network(self) -> None:
        # Constructing a client with a dummy key sends no requests.
        client = anthropic.Anthropic(api_key="test-dummy-key")
        self.assertIsNotNone(client.messages)
        self.assertTrue(callable(client.messages.create))


if __name__ == "__main__":
    unittest.main()
