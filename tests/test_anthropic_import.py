"""Offline sanity check that the Anthropic SDK is importable (no network calls)."""

import anthropic


def test_anthropic_client_exposes_messages():
    assert hasattr(anthropic, "Anthropic")
    # Instantiating the client does not perform any network requests.
    client = anthropic.Anthropic(api_key="dummy-key")
    assert hasattr(client, "messages")
