import json
import os
import threading
from pathlib import Path
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView

class NexusApp(App):
    def build(self):
        self.title = "Nexus-Agent"
        self.worker = None
        self.running = False
        self.config_path = Path(self.user_data_dir) / "settings.json"
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        saved = self.load_config()
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        scroll = ScrollView()
        body = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        body.bind(minimum_height=body.setter("height"))
        body.add_widget(Label(text="[b]NEXUS-AGENT[/b]\nYour personal AI agent", markup=True,
                              font_size="24sp", size_hint_y=None, height=dp(76)))
        self.fields = {}
        for key, title, hint, password in [
            ("TELEGRAM_BOT_TOKEN","Telegram bot token","Paste token from BotFather",True),
            ("TELEGRAM_OWNER_ID","Your Telegram numeric user ID","123456789",False),
            ("OPENROUTER_API_KEY","OpenRouter API key","sk-or-...",True),
            ("OPENROUTER_MODEL","Model","openai/gpt-4o-mini",False),
            ("AGENT_INTERVAL_MINUTES","Autonomous cycle interval (minutes)","360",False),
        ]:
            body.add_widget(Label(text=title, size_hint_y=None, height=dp(25), halign="left"))
            field = TextInput(text=str(saved.get(key, "")), hint_text=hint, password=password,
                              multiline=False, size_hint_y=None, height=dp(46))
            self.fields[key] = field
            body.add_widget(field)
        self.status = Label(text="Status: Not running", size_hint_y=None, height=dp(36))
        body.add_widget(self.status)
        save = Button(text="Save configuration", size_hint_y=None, height=dp(48))
        save.bind(on_press=self.save_config)
        body.add_widget(save)
        self.start_button = Button(text="Start agent", size_hint_y=None, height=dp(52))
        self.start_button.bind(on_press=self.start_agent)
        body.add_widget(self.start_button)
        stop = Button(text="Stop agent", size_hint_y=None, height=dp(48))
        stop.bind(on_press=self.stop_agent)
        body.add_widget(stop)
        body.add_widget(Label(text="Keep this app open for reliable operation. For 24/7 uptime, run the agent on an always-on server and control it through Telegram.", size_hint_y=None, height=dp(90)))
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
        self.config_path.write_text(json.dumps(self.values(), indent=2), encoding="utf-8")
        self.status.text = "Status: Configuration saved on this device"

    def start_agent(self, *_):
        if self.running:
            self.status.text = "Status: Already running"
            return
        values = self.values()
        if not values["TELEGRAM_BOT_TOKEN"] or not values["TELEGRAM_OWNER_ID"].isdigit() or not values["OPENROUTER_API_KEY"]:
            self.status.text = "Status: Enter bot token, numeric owner ID, and API key"
            return
        self.save_config()
        os.environ.update(values)
        os.environ["DATABASE_PATH"] = str(Path(self.user_data_dir) / "nexus.sqlite3")
        def run():
            try:
                from nexus.bot import main
                main()
            except Exception as exc:
                self.status.text = "Status: Could not start — " + str(exc)[:120]
                self.running = False
        self.running = True
        self.status.text = "Status: Starting agent…"
        self.worker = threading.Thread(target=run, daemon=True)
        self.worker.start()
        self.status.text = "Status: Agent process started"

    def stop_agent(self, *_):
        self.status.text = "Status: Stop requires closing the app; use /pause in Telegram to pause scheduled cycles"
        # Telegram polling runs in a worker thread; avoid unsafe forced thread termination.

if __name__ == "__main__":
    NexusApp().run()
