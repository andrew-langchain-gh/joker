# joker

A small command-line app that asks Claude to tell a joke. Each joke is told in a
language picked at random from Ukrainian, Russian, English, and Latin.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Anthropic credentials:

```sh
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
```

## Usage

```sh
uv run joker.py
uv run joker.py space travel
```

## Tests

```sh
uv run python -m unittest
```
