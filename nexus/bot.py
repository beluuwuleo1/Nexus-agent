import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from .config import load_settings
from .storage import Store
from .brain import Brain

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("nexus")
cfg = load_settings()
store = Store(cfg.database_path)
brain = Brain(cfg.api_key, cfg.base_url, cfg.model)


def allowed(update):
    return bool(update.effective_user and update.effective_user.id == cfg.owner_id)


async def denied(update):
    if update.effective_message:
        await update.effective_message.reply_text("⛔ Private bot.")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return await denied(update)
    await update.message.reply_text("🤖 Nexus-Agent is online. Send /help for commands.")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return await denied(update)
    await update.message.reply_text(
        "/status — runtime status\n/think [topic] — ask Nexus\n/memory — recent notes\n"
        "/pause — pause scheduled cycles\n/resume — resume cycles\n/help — commands"
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return await denied(update)
    await update.message.reply_text(
        f"🟢 Running\nScheduled cycles: {'paused' if store.paused() else 'active'}"
        f"\nModel: {cfg.model}\nCycle interval: {cfg.interval_minutes} minutes"
    )


async def think(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return await denied(update)
    prompt = " ".join(context.args).strip() or "Suggest one useful next step for my technology projects."
    await update.message.reply_text("🧠 Thinking...")
    try:
        history = store.history()
        history.append({"role": "user", "content": prompt})
        answer = brain.reply(history)
        store.add_message("user", prompt)
        store.add_message("assistant", answer)
        await update.message.reply_text(answer[:4000])
    except Exception:
        log.exception("AI request failed")
        await update.message.reply_text("AI request failed. Check server logs and API settings.")


async def memory(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return await denied(update)
    notes = store.notes()
    await update.message.reply_text(
        "🗃 No saved notes yet." if not notes else
        ("🗃 Recent notes:\n" + "\n".join("• " + note[0] for note in notes))[:4000]
    )


async def pause(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return await denied(update)
    store.set_paused(True)
    await update.message.reply_text("⏸ Scheduled cycles paused. Chat still works.")


async def resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return await denied(update)
    store.set_paused(False)
    await update.message.reply_text("▶️ Scheduled cycles resumed.")


async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return await denied(update)
    prompt = update.message.text.strip()
    store.add_message("user", prompt)
    try:
        answer = brain.reply(store.history())
        store.add_message("assistant", answer)
        await update.message.reply_text(answer[:4000])
    except Exception:
        log.exception("AI request failed")
        await update.message.reply_text("AI request failed. Check server logs and API settings.")


async def cycle(context: ContextTypes.DEFAULT_TYPE):
    if store.paused():
        return
    try:
        report = brain.reflection(store.notes())
        await context.bot.send_message(
            chat_id=cfg.owner_id, text=("🌙 Nexus scheduled report:\n\n" + report)[:4000]
        )
        store.add_message("assistant", "[Scheduled report] " + report)
    except Exception:
        log.exception("Scheduled cycle failed")
        await context.bot.send_message(
            chat_id=cfg.owner_id, text="⚠️ Scheduled cycle failed. Check host logs."
        )


def main():
    app = Application.builder().token(cfg.telegram_token).build()
    handlers = [
        ("start", start), ("help", help_cmd), ("status", status), ("think", think),
        ("memory", memory), ("pause", pause), ("resume", resume),
    ]
    for name, handler in handlers:
        app.add_handler(CommandHandler(name, handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    app.job_queue.run_repeating(
        cycle,
        interval=cfg.interval_minutes * 60,
        first=cfg.interval_minutes * 60,
        name="agent-cycle",
    )
    log.info("Nexus-Agent starting")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
