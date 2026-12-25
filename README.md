# joker

A small command-line app that asks Claude to tell a joke.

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
