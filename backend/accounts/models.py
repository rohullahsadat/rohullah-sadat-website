
from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone


# =========================================================
# USER PROFILE
# =========================================================

class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )

    avatar = models.ImageField(
        upload_to="accounts/avatars/",
        blank=True,
        null=True,
    )

    bio = models.TextField(
        blank=True,
        max_length=500,
    )

    website = models.URLField(blank=True)

    location = models.CharField(
        max_length=120,
        blank=True,
    )

    email_verified = models.BooleanField(default=False)

    email_verified_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    # Set to True when an administrator disables this account.
    admin_disabled = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile: {self.user.username}"


# =========================================================
# EMAIL VERIFICATION
# =========================================================

class EmailVerification(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="email_verifications",
    )

    token_hash = models.CharField(
        max_length=128,
        unique=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    expires_at = models.DateTimeField()

    used_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    @property
    def is_expired(self):
        return timezone.now() >= self.expires_at

    @property
    def is_used(self):
        return self.used_at is not None

    def __str__(self):
        return f"Email verification: {self.user.username}"


# =========================================================
# ACCOUNT ACTIVITY
# =========================================================

class AccountActivity(models.Model):

    class ActivityType(models.TextChoices):
        REGISTRATION = "registration", "Registration"
        LOGIN = "login", "Login"
        LOGOUT = "logout", "Logout"
        PASSWORD_CHANGE = "password_change", "Password Change"
        EMAIL_VERIFICATION = "email_verification", "Email Verification"
        PROFILE_UPDATE = "profile_update", "Profile Update"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="account_activities",
    )

    activity_type = models.CharField(
        max_length=30,
        choices=ActivityType.choices,
    )

    description = models.CharField(
        max_length=255,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Account Activity"
        verbose_name_plural = "Account Activities"

    def __str__(self):
        return f"{self.user.username} - {self.activity_type}"


# =========================================================
# SECURITY EVENTS
# =========================================================

class SecurityEvent(models.Model):

    class EventType(models.TextChoices):
        FAILED_LOGIN = "failed_login", "Failed Login"
        ACCOUNT_DISABLED = "account_disabled", "Account Disabled"
        SESSION_REVOKED = "session_revoked", "Session Revoked"
        ACCESS_GRANTED = "access_granted", "Application Access Granted"
        ACCESS_REVOKED = "access_revoked", "Application Access Revoked"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="security_events",
        blank=True,
        null=True,
    )

    event_type = models.CharField(
        max_length=40,
        choices=EventType.choices,
    )

    attempted_identifier = models.CharField(
        max_length=254,
        blank=True,
    )

    description = models.CharField(
        max_length=255,
        blank=True,
    )

    ip_address = models.GenericIPAddressField(
        blank=True,
        null=True,
    )

    user_agent = models.CharField(
        max_length=500,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Security Event"
        verbose_name_plural = "Security Events"

        indexes = [
            models.Index(
                fields=["event_type", "-created_at"],
                name="security_event_type_date_idx",
            ),
            models.Index(
                fields=["user", "-created_at"],
                name="security_event_user_date_idx",
            ),
        ]

    def __str__(self):
        identifier = (
            self.user.username
            if self.user
            else self.attempted_identifier
        )

        return f"{self.event_type} - {identifier}"


# =========================================================
# APPLICATION ACCESS
# =========================================================

class ApplicationAccess(models.Model):

    class Application(models.TextChoices):
        CODE_STUDIO = "code_studio", "Code Studio"
        PROGRAMMING_ACADEMY = (
            "programming_academy",
            "Programming Academy",
        )
        ENGLISH_ACADEMY = (
            "english_academy",
            "English Academy",
        )
        AI_ASSISTANT = "ai_assistant", "AI Assistant"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="application_accesses",
    )

    application = models.CharField(
        max_length=50,
        choices=Application.choices,
    )

    is_active = models.BooleanField(default=True)

    starts_at = models.DateTimeField(default=timezone.now)

    expires_at = models.DateTimeField(
        blank=True,
        null=True,
    )

    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="granted_application_accesses",
        blank=True,
        null=True,
    )

    notes = models.CharField(
        max_length=255,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

        verbose_name = "Application Access"
        verbose_name_plural = "Application Accesses"

        constraints = [
            models.UniqueConstraint(
                fields=["user", "application"],
                name="unique_user_application_access",
            ),
        ]

    @property
    def is_valid(self):
        now = timezone.now()

        return (
            self.is_active
            and self.starts_at <= now
            and (
                self.expires_at is None
                or self.expires_at > now
            )
        )

    def __str__(self):
        return f"{self.user.username} - {self.get_application_display()}"


# =========================================================
# SAVED ITEMS
# =========================================================

class SavedItem(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="saved_items",
    )

    article = models.ForeignKey(
        "core.Article",
        on_delete=models.CASCADE,
        related_name="saved_by_users",
        blank=True,
        null=True,
    )

    book = models.ForeignKey(
        "core.Book",
        on_delete=models.CASCADE,
        related_name="saved_by_users",
        blank=True,
        null=True,
    )

    project = models.ForeignKey(
        "core.Project",
        on_delete=models.CASCADE,
        related_name="saved_by_users",
        blank=True,
        null=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

        verbose_name = "Saved Item"
        verbose_name_plural = "Saved Items"

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(
                        article__isnull=False,
                        book__isnull=True,
                        project__isnull=True,
                    )
                    | Q(
                        article__isnull=True,
                        book__isnull=False,
                        project__isnull=True,
                    )
                    | Q(
                        article__isnull=True,
                        book__isnull=True,
                        project__isnull=False,
                    )
                ),
                name="saved_item_exactly_one_content",
            ),

            models.UniqueConstraint(
                fields=["user", "article"],
                name="unique_saved_article_per_user",
            ),

            models.UniqueConstraint(
                fields=["user", "book"],
                name="unique_saved_book_per_user",
            ),

            models.UniqueConstraint(
                fields=["user", "project"],
                name="unique_saved_project_per_user",
            ),
        ]

    def __str__(self):
        content = self.article or self.book or self.project
        return f"{self.user.username} - {content}"
