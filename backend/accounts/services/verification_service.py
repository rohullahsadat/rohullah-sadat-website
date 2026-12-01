
import hashlib
import secrets
from datetime import timedelta

from django.core import signing
from django.db import transaction
from django.utils import timezone

from accounts.models import (
    EmailVerification,
    UserProfile,
    AccountActivity,
)

from accounts.services.email_service import send_account_email


TOKEN_EXPIRY_HOURS = 24

TOKEN_SALT = "accounts.email.verification.v1"
EMAIL_CHANGE_SALT = "accounts.email.change.v1"


# =========================================================
# TOKEN HELPERS
# =========================================================

def hash_token(token):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def is_email_change_token(token):
    """
    Identify signed email-change tokens so they cannot be
    used through the registration verification endpoint.
    """

    try:
        signing.loads(
            token,
            salt=EMAIL_CHANGE_SALT,
        )
        return True

    except signing.BadSignature:
        return False


# =========================================================
# CREATE EMAIL VERIFICATION TOKEN
# =========================================================

@transaction.atomic
def create_verification_token(user):

    profile, _ = UserProfile.objects.get_or_create(
        user=user
    )

    if profile.email_verified:
        return None

    EmailVerification.objects.filter(
        user=user,
        used_at__isnull=True,
    ).delete()

    token = secrets.token_urlsafe(48)

    EmailVerification.objects.create(
        user=user,
        token_hash=hash_token(token),
        expires_at=(
            timezone.now()
            + timedelta(hours=TOKEN_EXPIRY_HOURS)
        ),
    )

    return token


# =========================================================
# VERIFY REGISTRATION EMAIL
# =========================================================

@transaction.atomic
def verify_email_token(token):

    if not token or len(token) > 200:
        return False

    # Email-change tokens must never be accepted here.
    if is_email_change_token(token):
        return False

    token_digest = hash_token(token)

    try:
        verification = (
            EmailVerification.objects
            .select_for_update()
            .select_related("user")
            .get(token_hash=token_digest)
        )

    except EmailVerification.DoesNotExist:
        return False

    if verification.is_used or verification.is_expired:
        return False

    user = verification.user

    profile, _ = UserProfile.objects.get_or_create(
        user=user
    )

    now = timezone.now()

    verification.used_at = now
    verification.save(update_fields=["used_at"])

    profile.email_verified = True
    profile.email_verified_at = now

    profile.save(
        update_fields=[
            "email_verified",
            "email_verified_at",
            "updated_at",
        ]
    )

    # Never reactivate an account disabled by an administrator.
    if not profile.admin_disabled and not user.is_active:
        user.is_active = True
        user.save(update_fields=["is_active"])

    return True


# =========================================================
# SEND REGISTRATION VERIFICATION EMAIL
# =========================================================

def send_verification_email(user, request):

    token = create_verification_token(user)

    if not token:
        return False

    verification_url = request.build_absolute_uri(
        f"/{request.LANGUAGE_CODE}/accounts/"
        f"verify-email/{token}/"
    )

    subject = "Verify your email address"

    message = (
        "Hello,\n\n"
        "Please verify your email address using the link below:\n\n"
        f"{verification_url}\n\n"
        f"This link expires in {TOKEN_EXPIRY_HOURS} hours.\n\n"
        "If you did not create this account, "
        "you can ignore this email."
    )

    html_message = f"""
    <div style="font-family:Arial,sans-serif;line-height:1.7">
        <h2>Verify your email address</h2>
        <p>Please click the button below to verify your account.</p>
        <p>
            <a href="{verification_url}"
               style="display:inline-block;padding:12px 22px;
                      background:#2563eb;color:#ffffff;
                      text-decoration:none;border-radius:8px">
                Verify Email
            </a>
        </p>
        <p>This link expires in {TOKEN_EXPIRY_HOURS} hours.</p>
        <p>If you did not create this account, ignore this email.</p>
    </div>
    """

    sent = send_account_email(
        recipient=user.email,
        subject=subject,
        message=message,
        html_message=html_message,
    )

    # Remove the unused token if email delivery fails.
    if not sent:
        EmailVerification.objects.filter(
            user=user,
            token_hash=hash_token(token),
            used_at__isnull=True,
        ).delete()

    return sent


# =========================================================
# CREATE EMAIL CHANGE TOKEN
# =========================================================

@transaction.atomic
def create_email_change_token(user, new_email):
    """
    Create a separate verification token for changing an
    existing email address.

    The current email remains unchanged until verification.
    """

    new_email = new_email.strip()

    if not new_email:
        raise ValueError("A new email address is required.")

    if new_email.lower() == user.email.lower():
        raise ValueError("The new email is the same as the current email.")

    email_in_use = (
        user.__class__.objects
        .filter(email__iexact=new_email)
        .exclude(pk=user.pk)
        .exists()
    )

    if email_in_use:
        raise ValueError("This email address is already in use.")

    # Invalidate previous unused verification tokens.
    EmailVerification.objects.filter(
        user=user,
        used_at__isnull=True,
    ).delete()

    payload = {
        "user_id": user.pk,
        "email": new_email,
        "nonce": secrets.token_urlsafe(24),
    }

    token = signing.dumps(
        payload,
        salt=EMAIL_CHANGE_SALT,
    )

    EmailVerification.objects.create(
        user=user,
        token_hash=hash_token(token),
        expires_at=(
            timezone.now()
            + timedelta(hours=TOKEN_EXPIRY_HOURS)
        ),
    )

    return token


# =========================================================
# SEND EMAIL CHANGE VERIFICATION
# =========================================================

def send_email_change_verification(user, new_email, request):
    """
    Send a verification link to the requested new email address.
    """

    token = create_email_change_token(
        user,
        new_email,
    )

    verification_url = request.build_absolute_uri(
        f"/{request.LANGUAGE_CODE}/accounts/"
        f"verify-email-change/{token}/"
    )

    subject = "Confirm your new email address"

    message = (
        "Hello,\n\n"
        "You requested to change the email address on your account.\n\n"
        "Please confirm your new email address using this link:\n\n"
        f"{verification_url}\n\n"
        f"This link expires in {TOKEN_EXPIRY_HOURS} hours.\n\n"
        "Your current email address will remain unchanged until "
        "you confirm this new address."
    )

    html_message = f"""
    <div style="font-family:Arial,sans-serif;line-height:1.7">
        <h2>Confirm your new email address</h2>
        <p>You requested to change the email address on your account.</p>
        <p>Click below to confirm the new address:</p>
        <p>
            <a href="{verification_url}"
               style="display:inline-block;padding:12px 22px;
                      background:#2563eb;color:#ffffff;
                      text-decoration:none;border-radius:8px">
                Confirm New Email
            </a>
        </p>
        <p>This link expires in {TOKEN_EXPIRY_HOURS} hours.</p>
        <p>
            Your current email remains unchanged until this new address
            is confirmed.
        </p>
    </div>
    """

    sent = send_account_email(
        recipient=new_email,
        subject=subject,
        message=message,
        html_message=html_message,
    )

    if not sent:
        EmailVerification.objects.filter(
            user=user,
            token_hash=hash_token(token),
            used_at__isnull=True,
        ).delete()

    return sent


# =========================================================
# VERIFY EMAIL CHANGE
# =========================================================

@transaction.atomic
def verify_email_change_token(token):
    """
    Verify a new email address without activating or changing
    the registration status of the account.
    """

    if not token or len(token) > 1000:
        return False

    # Reject registration tokens in this endpoint.
    if not is_email_change_token(token):
        return False

    try:
        verification = (
            EmailVerification.objects
            .select_for_update()
            .select_related("user")
            .get(token_hash=hash_token(token))
        )

    except EmailVerification.DoesNotExist:
        return False

    if verification.is_used or verification.is_expired:
        return False

    try:
        payload = signing.loads(
            token,
            salt=EMAIL_CHANGE_SALT,
        )

    except signing.BadSignature:
        return False

    user = verification.user

    if str(payload.get("user_id")) != str(user.pk):
        return False

    new_email = payload.get("email", "")

    if not isinstance(new_email, str):
        return False

    new_email = new_email.strip()

    if not new_email:
        return False

    email_in_use = (
        user.__class__.objects
        .filter(email__iexact=new_email)
        .exclude(pk=user.pk)
        .exists()
    )

    if email_in_use:
        return False

    now = timezone.now()

    user.email = new_email
    user.save(update_fields=["email"])

    profile, _ = UserProfile.objects.get_or_create(
        user=user
    )

    profile.email_verified = True
    profile.email_verified_at = now

    profile.save(
        update_fields=[
            "email_verified",
            "email_verified_at",
            "updated_at",
        ]
    )

    verification.used_at = now
    verification.save(update_fields=["used_at"])

    AccountActivity.objects.create(
        user=user,
        activity_type=AccountActivity.ActivityType.EMAIL_VERIFICATION,
        description=(
            "Email address successfully changed and verified."
        ),
    )

    return True
