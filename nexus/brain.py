import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

SYSTEM = (
    "You are Nexus, a practical personal technology assistant. Help plan and maintain software projects, "
    "research technology, and organize tasks. Be honest about uncertainty and never claim actions you did not "
    "perform. You have no shell, filesystem, or external-action tools. Require explicit human approval for "
    "publishing, spending money, account changes, deleting data, or public releases."
)


class Brain:
    def __init__(self, key, base_url, model):
        self.key = key
        self.base_url = base_url.rstrip("/")
        self.model = model

    def reply(self, messages):
        payload = json.dumps({
            "model": self.model,
            "messages": [{"role": "system", "content": SYSTEM}, *messages],
            "temperature": 0.4,
        }).encode("utf-8")
        request = Request(
            self.base_url + "/chat/completions",
            data=payload,
            headers={
                "Authorization": "Bearer " + self.key,
                "Content-Type": "application/json",
                "HTTP-Referer": "https://github.com/beluuwuleo1/Nexus-agent",
                "X-Title": "Nexus-Agent",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=90) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"OpenRouter returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError) as exc:
            raise RuntimeError(f"Could not reach OpenRouter: {exc}") from exc
        choices = result.get("choices") or []
        if not choices:
            raise RuntimeError("OpenRouter returned no response choices")
        return choices[0].get("message", {}).get("content") or "No response generated."

    def reflection(self, notes):
        note_text = "\n".join("- " + note[0] for note in notes) or "No saved notes yet."
        return self.reply([{
            "role": "user",
            "content": (
                "Scheduled review: suggest up to three useful next steps or one practical technology idea. "
                "Do not claim to have executed anything. Notes:\n" + note_text
            ),
        }])
