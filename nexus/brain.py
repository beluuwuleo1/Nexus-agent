from openai import OpenAI

SYSTEM = (
    "You are Nexus, a practical personal technology assistant. Help plan and maintain software projects, "
    "research technology, and organize tasks. Be honest about uncertainty and never claim actions you did not "
    "perform. You have no shell, filesystem, or external-action tools. Require explicit human approval for "
    "publishing, spending money, account changes, deleting data, or public releases."
)


class Brain:
    def __init__(self, key, base_url, model):
        self.client = OpenAI(api_key=key, base_url=base_url)
        self.model = model

    def reply(self, messages):
        result = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": SYSTEM}, *messages],
            temperature=0.4,
        )
        return result.choices[0].message.content or "No response generated."

    def reflection(self, notes):
        note_text = "\n".join("- " + note[0] for note in notes) or "No saved notes yet."
        return self.reply([{
            "role": "user",
            "content": (
                "Scheduled review: suggest up to three useful next steps or one practical technology idea. "
                "Do not claim to have executed anything. Notes:\n" + note_text
            ),
        }])
