
from accounts.decorators import (
    application_access_required,
    user_has_application_access,
)


CODE_STUDIO = "code_studio"
PROGRAMMING_ACADEMY = "programming_academy"
ENGLISH_ACADEMY = "english_academy"
AI_ASSISTANT = "ai_assistant"


__all__ = [
    "CODE_STUDIO",
    "PROGRAMMING_ACADEMY",
    "ENGLISH_ACADEMY",
    "AI_ASSISTANT",
    "application_access_required",
    "user_has_application_access",
]
