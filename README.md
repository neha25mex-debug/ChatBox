# Claude Console Chatbot

A small Python chatbot for the terminal, built on the
[Claude Agent SDK](https://code.claude.com/docs/en/agent-sdk).

- Type questions at the `You:` prompt and Claude's answer is printed.
- The conversation context is kept, so Claude remembers earlier messages.
- Type `exit`, `quit` or `bye` to leave. Ctrl+C or Ctrl+D also work.
- **Tools are disabled.** Claude can only chat. It cannot read files, run
  commands, browse the web or use MCP servers.

## 1. Requirements

- Python 3.10 or newer (`python --version`)
- One of these:
  - an **Anthropic API key** from https://platform.claude.com/settings/keys (usage is billed to your Console account), or
  - a **Claude account** (Pro / Max / Team / Enterprise) to sign in with `claude login`

## 2. Install

```powershell
cd C:\Users\<you>\Documents\ChatBot
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

`claude-agent-sdk` includes the Claude Code CLI that it runs in the background,
so you don't need a separate install to chat.

## 3. Authenticate (choose ONE)

### Option A: Anthropic API key

PowerShell (current window only):
```powershell
$env:ANTHROPIC_API_KEY = "sk-ant-..."
```
To keep it for new windows: `setx ANTHROPIC_API_KEY "sk-ant-..."`, then open a new terminal.

macOS/Linux:
```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Option B: Claude login

Install the Claude Code CLI if you don't have it (see https://code.claude.com/docs),
then sign in once:
```powershell
claude login
```
This saves your credentials on your computer, and the chatbot reuses them.

> In `auto` mode an API key takes priority over the login when both exist.
> Use `--auth login` to force the login account.

## 4. Run

```powershell
python chatbot.py
```

Example session:
```
Claude console chatbot
  Auth : Claude login (`claude login`)
  Model: claude-opus-5-5
  Tools: disabled (chat only)
Type your question. 'exit', 'quit' or 'bye' to leave.

You: My name is Abi.
Claude: Nice to meet you, Abi!

You: What is my name?
Claude: Your name is Abi.

You: bye
Goodbye!
```

## Options

| Flag | Env var | Default | Meaning |
|---|---|---|---|
| `--model` | `CLAUDE_MODEL` | `claude-opus-5-5` | Claude model to load, e.g. `claude-sonnet-5-5`, `claude-haiku-5-5` |
| `--auth` | `CLAUDE_AUTH` | `auto` | `auto` uses the API key if set, otherwise your login. `api-key` requires the key. `login` ignores the key. |

Examples:
```powershell
python chatbot.py --model claude-sonnet-5-5
python chatbot.py --auth login
```

## How it works

- `ClaudeSDKClient` keeps one session open, so every question goes into the
  same conversation and Claude remembers context.
- `tools=[]` disables every built-in tool. `mcp_servers={}` with
  `strict_mcp_config=True` blocks MCP tools. `setting_sources=[]` stops the
  bot from loading `CLAUDE.md` or settings files from disk.
- `max_turns=1` gives one model reply per question, with no agent loop.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Error talking to Claude ... Check your authentication` | Set `ANTHROPIC_API_KEY`, or run `claude login` again. |
| `Claude Code CLI not found` | `pip install -U claude-agent-sdk` |
| Invalid model error | Check the model id, or omit `--model` to use the default. |
| `Activate.ps1 cannot be loaded` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once. |
