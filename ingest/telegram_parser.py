import json
from pathlib import Path


def _is_noise(text: str) -> bool:
    cleaned = text.strip().lower()
    if len(cleaned) < 8:
        return True
    return cleaned in {"спасибо", "ок", "понял", "хорошо", "да", "нет"}


def load_telegram_exports(directory: Path) -> list[dict]:
    documents = []
    for export_path in sorted(directory.glob("*.json")):
        with export_path.open(encoding="utf-8") as file:
            data = json.load(file)

        messages = data.get("messages", [])
        pending_question = None

        for message in messages:
            text = message.get("text", "")
            if isinstance(text, list):
                text = "".join(
                    part if isinstance(part, str) else part.get("text", "")
                    for part in text
                )

            if not text or _is_noise(text):
                continue

            from_id = message.get("from_id", "")
            if "user" in str(from_id).lower():
                pending_question = text
                continue

            if pending_question:
                documents.append(
                    {
                        "text": f"Вопрос: {pending_question}\nОтвет: {text}",
                        "source": f"telegram:{export_path.name}",
                        "metadata": {
                            "type": "support_history",
                            "file": export_path.name,
                        },
                    }
                )
                pending_question = None

    return documents
