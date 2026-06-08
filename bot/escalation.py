from bot.config import ESCALATION_KEYWORDS, RAG_CONFIDENCE_THRESHOLD


def should_escalate(
    user_text: str,
    confidence: float,
    llm_reply: str,
    has_media: bool = False,
) -> bool:
    if has_media:
        return True

    text_lower = user_text.lower()
    if any(keyword in text_lower for keyword in ESCALATION_KEYWORDS):
        return True

    if confidence < RAG_CONFIDENCE_THRESHOLD:
        return True

    refusal_markers = (
        "передаю ваш вопрос специалисту",
        "обратитесь в поддержку",
        "не знаю",
        "не могу ответить",
    )
    reply_lower = llm_reply.lower()
    return any(marker in reply_lower for marker in refusal_markers)
