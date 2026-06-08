from aiogram import Bot, F, Router
from aiogram.types import Message

from bot.config import OPERATOR_CHAT_ID
from bot.escalation import should_escalate
from rag.retriever import ask_support

router = Router()


@router.message(F.text)
async def handle_text(message: Message, bot: Bot) -> None:
    await bot.send_chat_action(message.chat.id, "typing")

    result = ask_support(message.text)
    reply = result["answer"]
    escalate = should_escalate(
        user_text=message.text,
        confidence=result["confidence"],
        llm_reply=reply,
    )

    if escalate and OPERATOR_CHAT_ID:
        await bot.send_message(
            OPERATOR_CHAT_ID,
            (
                f"Эскалация от {message.from_user.full_name}\n"
                f"ID: {message.from_user.id}\n\n"
                f"Вопрос:\n{message.text}\n\n"
                f"Черновик бота:\n{reply}\n\n"
                f"Уверенность: {result['confidence']:.2f}\n"
                f"Источники:\n" + "\n".join(result["sources"])
            ),
        )
        await message.answer(
            "Передаю ваш вопрос специалисту. Оператор ответит в ближайшее время."
        )
        return

    sources = "\n".join(result["sources"])
    footer = f"\n\nИсточники:\n{sources}" if sources else ""
    await message.answer(reply + footer)
