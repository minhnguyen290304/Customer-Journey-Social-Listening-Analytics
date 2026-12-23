
import time

from google.genai import types

from ai_analyst import client, MODEL
from ai_agent.prompts import SYSTEM_PROMPT
from ai_agent.tools.tool_registry import ANALYTICS_TOOLS


FALLBACK_MODEL = "gemini-3.8-flash"

MAX_RETRIES = 3
RETRY_DELAYS = [2, 4, 8]

RETRYABLE_CODES = {429, 500, 502, 503, 504}


def is_retryable_error(error: Exception) -> bool:
    error_code = getattr(error, "code", None)
    status_code = getattr(error, "status_code", None)
    message = str(error).lower()

    # 1. Quota exhaustion: chuyển fallback ngay
    quota_indicators = [
        "quota exceeded",
        "quota_exceeded",
        "requests per day limit exceeded",
        "generate_content_free_tier_requests",
        "resource_exhausted",
        "limit: 20",
    ]

    if any(indicator in message for indicator in quota_indicators):
        return False

    # 2. Lỗi 429: không retry, chuyển fallback
    if error_code == 429 or status_code == 429:
        return False

    if "429" in message:
        return False

    # 3. Chỉ retry lỗi server tạm thời
    retryable_codes = {500, 502, 503, 504}

    if error_code in retryable_codes or status_code in retryable_codes:
        return True

    # 4. Dự phòng khi SDK không trả về mã lỗi riêng
    retryable_messages = [
        "500 internal",
        "502 bad gateway",
        "503 unavailable",
        "504 gateway timeout",
    ]

    if any(indicator in message for indicator in retryable_messages):
        return True

    return False


def convert_conversation_history(conversation_history):
    """
    Convert conversation history into Gemini Content objects.

    Our internal roles:
        user      -> user
        assistant -> model

    Gemini roles:
        user
        model
    """

    history = []

    for message in conversation_history or []:
        role = message.get("role")
        content = message.get("content", "")

        if not content:
            continue

        if role == "user":
            gemini_role = "user"
        elif role == "assistant":
            gemini_role = "model"
        else:
            continue

        history.append(
            types.Content(
                role=gemini_role,
                parts=[
                    types.Part.from_text(text=content)
                ]
            )
        )

    return history


def generate_with_model(
    question: str,
    model: str,
    conversation_history=None
) -> str:
    """
    Generate a response using Gemini Automatic Function Calling
    with conversation history.
    """

    gemini_history = convert_conversation_history(
        conversation_history
    )

    chat = client.chats.create(
        model=model,
        history=gemini_history,
        config=types.GenerateContentConfig(
            temperature=0.3,
            max_output_tokens=2048,
            system_instruction=SYSTEM_PROMPT,
            tools=ANALYTICS_TOOLS[:5] + ANALYTICS_TOOLS[6:],
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    # Allow enough calls for multi-period, multi-platform analysis.
                    maximum_remote_calls=10
                )
            )
        )
    )

    response = chat.send_message(question)

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()


def generate_agent_response(
    question: str,
    conversation_history=None
) -> str:
    """
    Generate AI response with primary and fallback models.
    Supports multi-turn conversation memory.
    """

    if not question or not question.strip():
        return "Bạn vui lòng nhập câu hỏi."

    # Try primary model first
    for attempt in range(MAX_RETRIES + 1):
        try:
            print(f"[AI AGENT] Using primary model: {MODEL}")

            if conversation_history:
                print(
                    f"[AI AGENT] Loaded "
                    f"{len(conversation_history)} history messages."
                )

            return generate_with_model(
                question,
                MODEL,
                conversation_history
            )

        except Exception as e:
            print(
                f"[AI AGENT] Primary model error "
                f"(attempt {attempt + 1}): {e}"
            )

            if not is_retryable_error(e):
                break

            if attempt < MAX_RETRIES:
                wait_time = RETRY_DELAYS[attempt]

                print(
                    f"[AI AGENT] Retrying primary model "
                    f"in {wait_time} seconds..."
                )

                time.sleep(wait_time)

    # Fallback model
    print(
        f"[AI AGENT] Switching to fallback model: "
        f"{FALLBACK_MODEL}"
    )

    try:
        return generate_with_model(
            question,
            FALLBACK_MODEL,
            conversation_history
        )

    except Exception as e:
        print(f"[AI AGENT] Fallback model error: {e}")

        return (
            "Xin lỗi, hệ thống AI Analyst hiện đang gặp sự cố. "
            "Cả model chính và model dự phòng đều chưa thể phản hồi. "
            "Bạn vui lòng thử lại sau."
        )
