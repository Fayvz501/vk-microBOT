from __future__ import annotations

"""DeepSeek AI client for VK Micro Habits Bot.

Uses the DeepSeek Chat API (OpenAI-compatible endpoint) to generate
personalised feedback and coaching messages in Russian.

All public functions return plain strings and never raise — on any
error they fall back to a static fallback string so the bot keeps
working even when the API is unavailable or rate-limited.
"""

import logging
import textwrap
from typing import Any

import requests

from app.config import settings

logger = logging.getLogger(__name__)

_DEEPSEEK_URL = "https://api.deepseek.com/v1/chat/completions"
_MODEL = "deepseek-chat"
_TIMEOUT = 12  # seconds


def _call(messages: list[dict[str, str]], max_tokens: int = 200) -> str | None:
    """Raw call to DeepSeek API. Returns assistant text or None on failure."""
    api_key = settings.deepseek_api_key
    if not api_key:
        logger.warning("DEEPSEEK_API_KEY not set — AI features disabled")
        return None

    payload: dict[str, Any] = {
        "model": _MODEL,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.85,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post(_DEEPSEEK_URL, json=payload, headers=headers, timeout=_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    except requests.exceptions.Timeout:
        logger.warning("DeepSeek API timeout")
    except requests.exceptions.RequestException as exc:
        logger.warning("DeepSeek API request error: %s", exc)
    except (KeyError, IndexError, ValueError) as exc:
        logger.warning("DeepSeek API unexpected response: %s", exc)
    return None


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def generate_completion_feedback(
    user_name: str,
    task_text: str,
    streak: int,
    level_title: str,
) -> str:
    """Return a short motivational message after a user completes a task.

    Falls back to a static string if the API is unavailable.
    """
    system = textwrap.dedent("""\
        Ты — дружелюбный AI-тренер привычек по имени Мелкодел.
        Пиши коротко (2–3 предложения), неформально, на русском языке.
        Не используй эмодзи в середине слов. Не повторяй задание дословно.
        Сделай акцент на маленьком шаге и том, как серия дней мотивирует двигаться дальше.
    """)
    user_msg = (
        f"Пользователь {user_name} только что выполнил микропривычку: «{task_text}». "
        f"Текущая серия: {streak} дн. Уровень: «{level_title}». "
        f"Напиши короткое персональное поздравление."
    )
    result = _call(
        [{"role": "system", "content": system}, {"role": "user", "content": user_msg}],
        max_tokens=120,
    )
    return result or _fallback_completion(streak)


def generate_ai_coach(
    user_name: str,
    categories: list[str],
    streak: int,
    level_title: str,
    difficulty_mode: str,
) -> str:
    """Return a personalised coaching tip on demand ("🤖 AI-тренер" command).

    Falls back to a static tip if the API is unavailable.
    """
    cats_str = ", ".join(categories) if categories else "разные"
    system = textwrap.dedent("""\
        Ты — AI-коуч микропривычек «Мелкодел».
        Пиши живо, коротко (3–5 предложений), на русском.
        Дай конкретный практический совет, связанный с текущим прогрессом пользователя.
        Не перечисляй категории списком — вплети их органично в текст.
        Заканчивай вдохновляющей фразой.
    """)
    user_msg = (
        f"Пользователь: {user_name}. "
        f"Серия: {streak} дн. Уровень: «{level_title}». "
        f"Категории: {cats_str}. Сложность: {difficulty_mode}. "
        f"Дай персональный совет по развитию привычек."
    )
    result = _call(
        [{"role": "system", "content": system}, {"role": "user", "content": user_msg}],
        max_tokens=220,
    )
    return result or _fallback_coach(streak)


def generate_task_tip(task_text: str) -> str:
    """Return a one-sentence tip on *how* to make a specific task easier.

    Falls back to a generic tip if the API is unavailable.
    """
    system = textwrap.dedent("""\
        Ты — краткий AI-помощник по микропривычкам.
        Дай 1–2 предложения: конкретный лайфхак, как выполнить это задание проще или быстрее.
        Пиши на русском, неформально.
    """)
    user_msg = f"Задание: «{task_text}». Как его выполнить проще?"
    result = _call(
        [{"role": "system", "content": system}, {"role": "user", "content": user_msg}],
        max_tokens=80,
    )
    return result or "Попробуй сделать это прямо сейчас, не откладывая. Маленький шаг — уже победа!"


# ---------------------------------------------------------------------------
# Static fallbacks (used when API key missing or request fails)
# ---------------------------------------------------------------------------

_COMPLETION_FALLBACKS = [
    "Каждый выполненный шаг — кирпичик в фундаменте твоих привычек. Продолжай в том же духе!",
    "Мало? Нет — именно маленькие дела меняют жизнь. Ты справился!",
    "Серия растёт, и это главное. Увидимся завтра!",
    "Готово — и это уже отлично. Маленькие победы складываются в большой результат.",
]

_COACH_FALLBACKS = [
    "Главный секрет привычек — постоянство, а не размер шага. Продолжай каждый день, и результат не заставит ждать.",
    "Не старайся сделать всё сразу. Один маленький шаг в день через год превращается в 365 шагов вперёд.",
    "Серия дней — твой главный актив. Береги её, а в трудный день просто делай самую маленькую версию привычки.",
]


def _fallback_completion(streak: int) -> str:
    import random
    msg = random.choice(_COMPLETION_FALLBACKS)
    if streak > 1:
        msg += f" Серия {streak} дн. — не сбавляй темп! 🔥"
    return msg


def _fallback_coach(streak: int) -> str:
    import random
    return random.choice(_COACH_FALLBACKS)
