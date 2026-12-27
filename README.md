# Nexus-Agent

A cross-platform personal AI agent with a Kivy control app, Telegram interface, OpenRouter brain, SQLite history, and scheduled reflection cycles.

## Downloads

Official installers are attached automatically to each GitHub Release:
- Android: APK
- Windows: setup EXE
- Linux: AppImage

Open [Releases](https://github.com/beluuwuleo1/Nexus-agent/releases/latest) to download the latest build.

## App setup

1. Install the build for your platform and open Nexus-Agent.
2. Create a Telegram bot with [@BotFather](https://t.me/BotFather).
3. Get your numeric Telegram user ID.
4. Create an API key at [OpenRouter](https://openrouter.ai/keys).
5. Enter those three values in the app and tap **Save configuration**.
6. Tap **Start agent**. Send `/start` to your Telegram bot.

Secrets are saved in the app's private local data directory and are not uploaded to this repository. Do not share your bot token or API key.

## Autonomous release pipeline

The GitHub Actions workflow at `.github/workflows/release.yml` builds all three packages and publishes them to a GitHub Release:
- Push a version tag such as `v0.1.0` to trigger a release automatically.
- Or open **Actions → Build and publish Nexus-Agent → Run workflow** and enter a tag.

The workflow must complete successfully before the installers appear in Releases. First builds may take several minutes, especially Android.

## Running from source

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux: source .venv/bin/activate
pip install -r requirements.txt
python nexus_app.py
```

## Runtime notes

The app runs the Telegram agent while the app process remains open. Android may suspend or terminate background apps; the APK is not a guaranteed 24/7 host. For dependable continuous operation, deploy the agent on an always-on Linux server/VPS and use Telegram as the remote control.

The agent does not have arbitrary shell access or automatic permission to publish releases, spend money, alter accounts, or delete data. Keep human approval for consequential actions.
