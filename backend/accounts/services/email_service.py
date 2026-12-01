
import logging

import resend
from django.conf import settings


logger = logging.getLogger(__name__)


def send_account_email(
    recipient,
    subject,
    message,
    html_message=None,
):
    """Send an account-related email using Resend."""

    api_key = getattr(settings, "RESEND_API_KEY", None)

    if not api_key:
        logger.error("RESEND_API_KEY is not configured.")
        return False

    sender = getattr(
        settings,
        "ACCOUNT_EMAIL_FROM",
        "onboarding@resend.dev",
    )

    email_data = {
        "from": sender,
        "to": [recipient],
        "subject": subject,
        "text": message,
    }

    if html_message:
        email_data["html"] = html_message

    try:
        resend.api_key = api_key

        response = resend.Emails.send(email_data)

        logger.info(
            "Resend response for %s: %s",
            recipient,
            response,
        )

        if isinstance(response, dict):
            email_id = response.get("id")
        else:
            email_id = getattr(response, "id", None)

        if not email_id:
            logger.error(
                "Resend returned no email ID for %s: %s",
                recipient,
                response,
            )
            return False

        return True

    except Exception:
        logger.exception(
            "Failed to send account email to %s",
            recipient,
        )
        return False
