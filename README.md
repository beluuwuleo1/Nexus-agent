# Nexus-Agent

Cross-platform Telegram AI agent starter for Android, Windows, and Linux.

## Features
- Owner-only Telegram bot
- OpenRouter-compatible AI chat
- Persistent SQLite conversation history and notes
- Scheduled autonomous reflection/report cycle
- Commands: `/status`, `/think`, `/memory`, `/pause`, `/resume`, `/help`
- No arbitrary shell execution, filesystem actions, or automatic GitHub writes

## Requirements
Python 3.10+, a Telegram bot token from [@BotFather](https://t.me/BotFather), and an OpenRouter API key.

## Setup

### Windows (PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env, then:
python -m nexus
```

### Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env, then:
python -m nexus
```

### Android
The same Python code can run in an Android Python environment. Termux is one option. Android may stop background processes, so use an always-on Linux host/VPS for dependable 24/7 operation and control it through Telegram.

## Configuration
Set `TELEGRAM_BOT_TOKEN`, `TELEGRAM_OWNER_ID` (numeric Telegram user ID), and `OPENROUTER_API_KEY` in `.env`. Optional settings include `OPENROUTER_MODEL`, `AGENT_INTERVAL_MINUTES`, and `DATABASE_PATH`.

Never commit `.env`; it is ignored by Git. The public `.env.example` contains placeholders only.

## Scheduled operation
The bot runs a reflection/report cycle at the configured interval (default: 360 minutes). Use `/pause` and `/resume` to control scheduled cycles. The bot must remain running on a host for scheduled reports to occur.

## Safety and scope
This starter cannot execute arbitrary commands, modify files, or write to GitHub. Add integrations with narrow permissions and require human approval for publishing, purchases, account changes, deletions, or public releases.
