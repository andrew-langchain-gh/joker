"""Ask Claude to tell a joke."""

import argparse
import sys

import anthropic

MODEL = "claude-opus-5-6"


def hello() -> str:
    return "hello"


def tell_joke(client: anthropic.Anthropic, topic: str | None = None) -> str:
    prompt = f"Tell me a joke about {topic}." if topic else "Tell me a joke."
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system="You are a witty comedian. Reply with one short, original joke and nothing else.",
        output_config={"effort": "low"},
        # If the model declines, the API retries on a suitable fallback model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude declined to joke about that. Try another topic.")

    joke = "".join(block.text for block in response.content if block.type == "text").strip()
    if not joke:
        raise RuntimeError(f"No joke returned (stop reason: {response.stop_reason}).")
    return joke


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic", nargs="*", help="what the joke should be about (optional)")
    topic = " ".join(parser.parse_args().topic)

    try:
        print(tell_joke(anthropic.Anthropic(), topic))
    except anthropic.AuthenticationError:
        sys.exit("Authentication failed. Check your Anthropic credentials (see README.md).")
    except TypeError as error:
        # The SDK raises a plain TypeError when it finds no credentials.
        if "authentication method" not in str(error):
            raise
        sys.exit("No Anthropic credentials found (see README.md).")
    except anthropic.RateLimitError:
        sys.exit("Rate limited. Try again shortly.")
    except anthropic.APIStatusError as error:
        sys.exit(f"API error {error.status_code}: {error.message}")
    except anthropic.APIConnectionError:
        sys.exit("Could not reach the Anthropic API. Check your connection.")
    except RuntimeError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
