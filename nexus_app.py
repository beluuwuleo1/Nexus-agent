import json
import os
import threading
from pathlib import Path

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput


class NexusApp(App):
    def build(self):
        self.title = "Nexus-Agent"
        self.running = False
        self.config_path = Path(self.user_data_dir) / "settings.json"
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        saved = self.load_config()

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        scroll = ScrollView()
        body = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        body.bind(minimum_height=body.setter("height"))
        body.add_widget(Label(
            text="[b]NEXUS-AGENT[/b]\nYour personal AI agent",
            markup=True, font_size="24sp", size_hint_y=None, height=dp(76)
        ))
        self.fields = {}
        fields = [
            ("TELEGRAM_BOT_TOKEN", "Telegram bot token", "Paste token from BotFather", True),
            ("TELEGRAM_OWNER_ID", "Your Telegram numeric user ID", "123456789", False),
            ("OPENROUTER_API_KEY", "OpenRouter API key", "sk-or-...", True),
            ("OPENROUTER_MODEL", "Model", "openai/gpt-4o-mini", False),
            ("AGENT_INTERVAL_MINUTES", "Autonomous cycle interval (minutes)", "360", False),
        ]
        for key, title, hint, secret in fields:
            body.add_widget(Label(text=title, size_hint_y=None, height=dp(25), halign="left"))
            field = TextInput(
                text=str(saved.get(key, "")), hint_text=hint, password=secret,
                multiline=False, size_hint_y=None, height=dp(46)
            )
            self.fields[key] = field
            body.add_widget(field)

        self.status = Label(text="Status: Not running", size_hint_y=None, height=dp(42))
        body.add_widget(self.status)
        save = Button(text="Save configuration", size_hint_y=None, height=dp(48))
        save.bind(on_press=self.save_config)
        body.add_widget(save)
        self.start_button = Button(text="Start agent", size_hint_y=None, height=dp(52))
        self.start_button.bind(on_press=self.start_agent)
        body.add_widget(self.start_button)
        body.add_widget(Label(
            text="The agent runs while this app stays open. Closing the app stops it. "
                 "For dependable 24/7 operation, use an always-on server and control it through Telegram.",
            size_hint_y=None, height=dp(100)
        ))
        scroll.add_widget(body)
        root.add_widget(scroll)
        return root

    def load_config(self):
        try:
            return json.loads(self.config_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def values(self):
        return {key: field.text.strip() for key, field in self.fields.items()}

    def save_config(self, *_):
        self.config_path.write_text(
            json.dumps(self.values(), indent=2), encoding="utf-8"
        )
        self.status.text = "Status: Configuration saved privately on this device"

    def start_agent(self, *_):
        if self.running:
            self.status.text = "Status: Agent is already running"
            return
        values = self.values()
        if (not values["TELEGRAM_BOT_TOKEN"] or
                not values["TELEGRAM_OWNER_ID"].isdigit() or
                not values["OPENROUTER_API_KEY"]):
            self.status.text = "Status: Enter bot token, numeric owner ID, and API key"
            return
        self.save_config()
        os.environ.update(values)
        os.environ["DATABASE_PATH"] = str(Path(self.user_data_dir) / "nexus.sqlite3")

        def run_agent():
            try:
                from nexus.bot import main
                main()
            except Exception:
                import logging
                logging.exception("Nexus-Agent failed to start")
                self.running = False

        self.running = True
        self.status.text = "Status: Starting Telegram agent…"
        threading.Thread(target=run_agent, daemon=True).start()


if __name__ == "__main__":
    NexusApp().run()
