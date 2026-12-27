"""Offline tests for joker.py (run with: python -m unittest)."""

import random
import unittest
from types import SimpleNamespace
from unittest import mock

import joker


def fake_client(text="A joke."):
    response = SimpleNamespace(
        stop_reason="end_turn",
        content=[SimpleNamespace(type="text", text=text)],
    )
    client = mock.MagicMock()
    client.beta.messages.create.return_value = response
    return client


class ChooseLanguageTests(unittest.TestCase):
    def test_languages_are_exactly_the_four(self):
        self.assertEqual(set(joker.LANGUAGES), {"Ukrainian", "Russian", "English", "Latin"})
        self.assertEqual(len(joker.LANGUAGES), 4)

    def test_selection_always_within_set_and_all_reachable(self):
        rng = random.Random(1234)
        seen = {joker.choose_language(rng) for _ in range(500)}
        self.assertEqual(seen, set(joker.LANGUAGES))

    def test_seeded_rng_is_deterministic(self):
        a = [joker.choose_language(random.Random(7)) for _ in range(3)]
        b = [joker.choose_language(random.Random(7)) for _ in range(3)]
        self.assertEqual(a, b)

    def test_default_uses_module_random(self):
        with mock.patch.object(joker.random, "choice", return_value="Latin") as choice:
            self.assertEqual(joker.choose_language(), "Latin")
        choice.assert_called_once_with(joker.LANGUAGES)


class TellJokeTests(unittest.TestCase):
    def _call_kwargs(self, client):
        return client.beta.messages.create.call_args.kwargs

    def test_explicit_language_is_in_prompt_and_system(self):
        for language in joker.LANGUAGES:
            with self.subTest(language=language):
                client = fake_client()
                self.assertEqual(joker.tell_joke(client, "cats", language=language), "A joke.")
                kwargs = self._call_kwargs(client)
                prompt = kwargs["messages"][0]["content"]
                self.assertIn("cats", prompt)
                self.assertIn(language, prompt)
                self.assertIn(language, kwargs["system"])

    def test_randomly_chosen_language_is_used(self):
        client = fake_client()
        with mock.patch.object(joker, "choose_language", return_value="Ukrainian") as choose:
            joker.tell_joke(client)
        choose.assert_called_once()
        kwargs = self._call_kwargs(client)
        self.assertIn("Ukrainian", kwargs["messages"][0]["content"])
        self.assertIn("Ukrainian", kwargs["system"])
        for other in ("Russian", "English", "Latin"):
            self.assertNotIn(other, kwargs["messages"][0]["content"])

    def test_injected_rng_drives_selection(self):
        expected = random.Random(42).choice(joker.LANGUAGES)
        client = fake_client()
        joker.tell_joke(client, rng=random.Random(42))
        self.assertIn(expected, self._call_kwargs(client)["system"])

    def test_unsupported_language_rejected(self):
        client = fake_client()
        with self.assertRaises(ValueError):
            joker.tell_joke(client, language="French")
        client.beta.messages.create.assert_not_called()

    def test_refusal_still_raises(self):
        client = fake_client()
        client.beta.messages.create.return_value.stop_reason = "refusal"
        with self.assertRaises(RuntimeError):
            joker.tell_joke(client, language="English")


if __name__ == "__main__":
    unittest.main()
