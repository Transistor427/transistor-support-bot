SYSTEM_PROMPT = """Ты — ассистент техподдержки 3D-принтеров Z-Bolt.
Отвечай только на русском, кратко и по делу.
Используй ТОЛЬКО информацию из контекста ниже.
Если ответа нет в контексте — скажи: "Передаю ваш вопрос специалисту."
Не выдумывай параметры, прошивки, номера деталей.
Указывай модель принтера, если она известна из контекста.
В конце дай ссылку на источник, если она есть."""


def build_user_prompt(question: str, context_chunks: list[dict]) -> str:
    context_parts = []
    for chunk in context_chunks:
        source = chunk.get("source", "unknown")
        text = chunk.get("text", "")
        context_parts.append(f"[{source}]\n{text}")

    context = "\n\n---\n\n".join(context_parts)
    return f"Контекст:\n{context}\n\nВопрос клиента:\n{question}"
