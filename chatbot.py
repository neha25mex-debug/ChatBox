"""Console chatbot built on the Claude Agent SDK.

Type a question and press Enter. The conversation context is kept between
turns. Type 'exit', 'quit' or 'bye' to leave.

Authentication (pick one):
  * Anthropic API key  -> set ANTHROPIC_API_KEY
  * Claude login       -> run `claude login` once (Claude Pro/Max/Team account)

Run `python chatbot.py --help` for options.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ClaudeSDKError,
    CLINotFoundError,
    ResultMessage,
    SystemMessage,
    TextBlock,
)

EXIT_WORDS = {"exit", "quit", "bye"}
DEFAULT_MODEL = "claude-opus-5-5"
SYSTEM_PROMPT = (
    "You are a friendly, helpful assistant chatting with a user in a text "
    "console. Answer clearly and concisely. You have no tools: do not offer "
    "to read files, run commands or browse the web."
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Chat with Claude in the console.")
    parser.add_argument(
        "--model",
        default=os.environ.get("CLAUDE_MODEL", DEFAULT_MODEL),
        help=f"Claude model id (default: $CLAUDE_MODEL or {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--auth",
        choices=["auto", "api-key", "login"],
        default=os.environ.get("CLAUDE_AUTH", "auto"),
        help=(
            "auto: use ANTHROPIC_API_KEY if set, otherwise your `claude login`; "
            "api-key: require ANTHROPIC_API_KEY; "
            "login: ignore ANTHROPIC_API_KEY and use your `claude login` account"
        ),
    )
    return parser.parse_args()


def configure_auth(mode: str) -> str:
    """Set up the environment for the chosen auth mode; return a description."""
    has_key = bool(os.environ.get("ANTHROPIC_API_KEY"))

    if mode == "api-key":
        if not has_key:
            sys.exit("Error: --auth api-key needs the ANTHROPIC_API_KEY environment variable.")
        return "Anthropic API key"

    if mode == "login":
        # The bundled Claude Code CLI prefers an API key when one is set, so
        # remove it from this process (and its child) to force the login account.
        os.environ.pop("ANTHROPIC_API_KEY", None)
        return "Claude login (`claude login`)"

    return "Anthropic API key" if has_key else "Claude login (`claude login`)"


def build_options(model: str) -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        tools=[],               # empty list = every built-in tool disabled: chat only
        mcp_servers={},         # no MCP tools either
        strict_mcp_config=True, # ignore MCP servers from any config file
        setting_sources=[],     # don't load CLAUDE.md / settings from disk
        max_turns=1,            # one model reply per question, no agent loop
    )


async def ask(client: ClaudeSDKClient, question: str) -> None:
    """Send one question and print Claude's reply."""
    await client.query(question)

    printed = False
    async for message in client.receive_response():
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock) and block.text.strip():
                    if not printed:
                        print("\nClaude: ", end="")
                        printed = True
                    print(block.text, end="", flush=True)
        elif isinstance(message, ResultMessage) and message.is_error:
            detail = "; ".join(message.errors or []) or message.result or message.subtype
            print(f"\n[Error from Claude: {detail}]", end="")
    print("\n")


async def main() -> None:
    args = parse_args()
    auth_description = configure_auth(args.auth)

    print("Claude console chatbot")
    print(f"  Auth : {auth_description}")
    print(f"  Model: {args.model}")
    print("  Tools: disabled (chat only)")
    print("Type your question. 'exit', 'quit' or 'bye' to leave.\n")

    try:
        async with ClaudeSDKClient(options=build_options(args.model)) as client:
            while True:
                try:
                    # lstrip the BOM some Windows terminals/pipes prepend
                    question = (await asyncio.to_thread(input, "You: ")).lstrip("﻿").strip()
                except (EOFError, KeyboardInterrupt):
                    print()
                    break

                if not question:
                    continue
                if question.lower() in EXIT_WORDS:
                    break

                await ask(client, question)
    except CLINotFoundError:
        sys.exit("Error: Claude Code CLI not found. Reinstall with: pip install -U claude-agent-sdk")
    except ClaudeSDKError as exc:
        sys.exit(
            f"Error talking to Claude: {exc}\n"
            "Check your authentication: set ANTHROPIC_API_KEY, or run `claude login`."
        )

    print("Goodbye!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nGoodbye!")
