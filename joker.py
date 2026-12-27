"""Ask Claude to tell a joke in a randomly chosen language."""

import argparse
import random
import sys

import anthropic

MODEL = "claude-opus-5-6"

# Each joke is told in one of these languages, chosen uniformly at random.
LANGUAGES = ("Ukrainian", "Russian", "English", "Latin")


def choose_language(rng: random.Random | None = None) -> str:
    """Pick a joke language uniformly at random from LANGUAGES."""
    return (rng or random).choice(LANGUAGES)


def tell_joke(
    client: anthropic.Anthropic,
    topic: str | None = None,
    language: str | None = None,
    rng: random.Random | None = None,
) -> str:
    if language is None:
        language = choose_language(rng)
    elif language not in LANGUAGES:
        raise ValueError(f"Unsupported language {language!r}; choose from {', '.join(LANGUAGES)}.")
    prompt = f"Tell me a joke about {topic}." if topic else "Tell me a joke."
    prompt += f" Tell it in {language}."
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=(
            "You are a witty comedian. Reply with one short, original joke and nothing else. "
            f"Write the joke entirely in {language}."
        ),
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
