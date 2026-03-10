# Edu Tutor Discord Bot

Discord tutoring bot built with:
- `discord.py`
- OpenAI Responses API (`openai`)
- OpenAI Agents SDK (`openai-agents`)

## What It Does
- Responds in guild channels only when mentioned.
- Maintains short per-thread conversation memory.
- Supports `Q&A` mode and `Learning` mode.
- Routes learning-mode prompts through subject/service agents.
- Optionally uses web search and handbook file search tools.

## Agent Inventory
Defined in `agents_config.py`:
- Guardrail check
- Learning Settings Agent
- Student Handbook Agent
- Campus Cafe Agent
- Biology Agent
- History Agent
- General Tutor Agent
- Academic Field Agent
- Triage Agent

## Requirements
- Python 3.10+
- Discord bot token
- OpenAI API key

## Quick Start
1. Clone and enter the repo.
2. Create a virtual environment.
3. Install dependencies.
4. Configure environment variables.
5. Run the bot.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python main.py
```

## Environment Variables
Required:
- `DISCORD_BOT_KEY` (or `DISCORD_TOKEN`)
- `OPENAI_API_KEY`

Optional:
- `OPENAI_RESPONSE_MODEL` (default: `gpt-5.4`)
- `OPENAI_AGENT_MODEL` (default: `gpt-5.4`)
- `OPENAI_TIMEOUT_SECONDS` (default: `45`)
- `OPENAI_MAX_RETRIES` (default: `2`)
- `HANDBOOK_VECTOR_STORE_ID` (enables file search in normal Q&A mode)

## Commands
- `!ping`
- `!learning mode on`
- `!learning mode off`

## Security / Hardening Notes
- `.env` is gitignored by default.
- User content is no longer printed verbatim in logs.
- Conversation state uses an LRU cap to avoid unbounded growth.
- Command parsing is strict (reduced accidental trigger risk).
- Runtime includes API/agent error fallbacks.

## Pre-Commit Secret Scanning
This repository includes a local `trufflehog` pre-commit hook.

Install prerequisites:
```bash
pip install pre-commit
brew install trufflehog
pre-commit install
```

The hook runs on `commit` and `push` and fails if secrets are detected.

## Project Status (March 10, 2026)
- SDK pins updated to:
  - `openai==2.26.0`
  - `openai-agents==0.11.1`
- Default model target updated to `gpt-5.4`
