
from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from django.contrib.sessions.models import Session
from django.db import transaction
from django.utils import timezone

from accounts.models import (
    UserProfile,
    EmailVerification,
    AccountActivity,
    SavedItem,
    SecurityEvent,
    ApplicationAccess,
)


User = get_user_model()


# =========================================================
# SESSION HELPERS
# =========================================================

def revoke_user_sessions(user_ids):
    """
    Delete all unexpired sessions belonging to selected users.
    Return the number of revoked sessions per user.
    """

    user_ids = {str(user_id) for user_id in user_ids}
    revoked_by_user = {}

    sessions = Session.objects.filter(
        expire_date__gt=timezone.now()
    )

    for session in sessions.iterator():
        try:
            session_data = session.get_decoded()
            session_user_id = session_data.get("_auth_user_id")

            if session_user_id and str(session_user_id) in user_ids:
                user_id = str(session_user_id)

                session.delete()

                revoked_by_user[user_id] = (
                    revoked_by_user.get(user_id, 0) + 1
                )

        except Exception:
            continue

    return revoked_by_user


# =========================================================
# USER ACTIONS
# =========================================================

@admin.action(description="Activate selected users")
def activate_users(modeladmin, request, queryset):
    activated_count = 0
    pending_count = 0

    with transaction.atomic():
        for user in queryset.select_related("profile"):
            profile, _ = UserProfile.objects.get_or_create(
                user=user
            )

            profile.admin_disabled = False
            profile.save(update_fields=["admin_disabled", "updated_at"])

            # Email verification is still required.
            should_activate = profile.email_verified

            if user.is_active != should_activate:
                user.is_active = should_activate
                user.save(update_fields=["is_active"])

            if should_activate:
                activated_count += 1
            else:
                pending_count += 1

    modeladmin.message_user(
        request,
        (
            f"{activated_count} user(s) activated. "
            f"{pending_count} user(s) remain inactive because "
            "their email addresses are not verified."
        ),
        messages.SUCCESS,
    )


@admin.action(description="Deactivate selected users")
def deactivate_users(modeladmin, request, queryset):
    disabled_count = 0

    with transaction.atomic():
        for user in queryset:
            profile, _ = UserProfile.objects.get_or_create(
                user=user
            )

            profile.admin_disabled = True
            profile.save(update_fields=["admin_disabled", "updated_at"])

            if user.is_active:
                user.is_active = False
                user.save(update_fields=["is_active"])

            SecurityEvent.objects.create(
                user=user,
                event_type=SecurityEvent.EventType.ACCOUNT_DISABLED,
                description="Account disabled by an administrator.",
            )

            disabled_count += 1

    modeladmin.message_user(
        request,
        f"{disabled_count} user(s) disabled.",
        messages.SUCCESS,
    )


@admin.action(description="Revoke all sessions of selected users")
def revoke_selected_user_sessions(modeladmin, request, queryset):

    user_ids = list(
        queryset.values_list("pk", flat=True)
    )

    revoked_by_user = revoke_user_sessions(user_ids)

    total_revoked = sum(revoked_by_user.values())

    with transaction.atomic():
        for user_id, count in revoked_by_user.items():
            SecurityEvent.objects.create(
                user_id=user_id,
                event_type=SecurityEvent.EventType.SESSION_REVOKED,
                description=(
                    f"{count} session(s) revoked by an administrator."
                ),
            )

    modeladmin.message_user(
        request,
        f"{total_revoked} active session(s) revoked.",
        messages.SUCCESS,
    )


# =========================================================
# USER PROFILE INLINE
# =========================================================

class UserProfileInline(admin.StackedInline):
    model = UserProfile

    extra = 0
    max_num = 1
    can_delete = False

    fields = (
        "avatar",
        "bio",
        "website",
        "location",
        "email_verified",
        "email_verified_at",
        "admin_disabled",
        "created_at",
        "updated_at",
    )

    readonly_fields = (
        "email_verified",
        "email_verified_at",
        "admin_disabled",
        "created_at",
        "updated_at",
    )


# =========================================================
# USER MANAGEMENT
# =========================================================

class CustomUserAdmin(UserAdmin):

    inlines = (UserProfileInline,)

    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_active",
        "email_verified_status",
        "admin_disabled_status",
        "is_staff",
        "is_superuser",
        "date_joined",
        "last_login",
    )

    list_filter = (
        "is_active",
        "is_staff",
        "is_superuser",
        "profile__email_verified",
        "profile__admin_disabled",
        "groups",
        "date_joined",
        "last_login",
    )

    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
    )

    ordering = ("-date_joined",)

    readonly_fields = (
        "date_joined",
        "last_login",
    )

    actions = (
        activate_users,
        deactivate_users,
        revoke_selected_user_sessions,
    )

    list_per_page = 25

    @admin.display(description="Email Verified", boolean=True)
    def email_verified_status(self, obj):
        try:
            return obj.profile.email_verified
        except UserProfile.DoesNotExist:
            return False

    @admin.display(description="Admin Disabled", boolean=True)
    def admin_disabled_status(self, obj):
        try:
            return obj.profile.admin_disabled
        except UserProfile.DoesNotExist:
            return False

    def save_model(self, request, obj, form, change):
        previous_is_active = None

        if change:
            previous_is_active = (
                User.objects
                .filter(pk=obj.pk)
                .values_list("is_active", flat=True)
                .first()
            )

        super().save_model(request, obj, form, change)

        # Synchronize explicit manual status changes made in UserAdmin.
        if change and previous_is_active != obj.is_active:
            profile, _ = UserProfile.objects.get_or_create(
                user=obj
            )

            if obj.is_active:
                profile.admin_disabled = False
            else:
                profile.admin_disabled = True

            profile.save(
                update_fields=[
                    "admin_disabled",
                    "updated_at",
                ]
            )


# Register the existing Django User model safely.
if admin.site.is_registered(User):
    admin.site.unregister(User)

admin.site.register(User, CustomUserAdmin)


# =========================================================
# USER PROFILE
# =========================================================

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "email_verified",
        "admin_disabled",
        "location",
        "created_at",
    )

    list_filter = (
        "email_verified",
        "admin_disabled",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "user__first_name",
        "user__last_name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "email_verified_at",
        "admin_disabled",
    )

    list_select_related = ("user",)


# =========================================================
# EMAIL VERIFICATION
# =========================================================

@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "created_at",
        "expires_at",
        "used_at",
    )

    list_filter = (
        "created_at",
        "expires_at",
    )

    search_fields = (
        "user__email",
        "user__username",
    )

    readonly_fields = (
        "user",
        "token_hash",
        "created_at",
        "expires_at",
        "used_at",
    )

    list_select_related = ("user",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


# =========================================================
# ACCOUNT ACTIVITY
# =========================================================

@admin.register(AccountActivity)
class AccountActivityAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "activity_type",
        "description",
        "created_at",
    )

    list_filter = (
        "activity_type",
        "created_at",
    )

    search_fields = (
        "user__email",
        "user__username",
        "description",
    )

    readonly_fields = (
        "user",
        "activity_type",
        "description",
        "created_at",
    )

    list_select_related = ("user",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


# =========================================================
# SECURITY EVENTS
# =========================================================

@admin.register(SecurityEvent)
class SecurityEventAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "event_type",
        "attempted_identifier",
        "ip_address",
        "created_at",
    )

    list_filter = (
        "event_type",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "attempted_identifier",
        "ip_address",
        "description",
    )

    readonly_fields = (
        "user",
        "event_type",
        "attempted_identifier",
        "description",
        "ip_address",
        "user_agent",
        "created_at",
    )

    list_select_related = ("user",)

    ordering = ("-created_at",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


# =========================================================
# APPLICATION ACCESS
# =========================================================

@admin.register(ApplicationAccess)
class ApplicationAccessAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "application",
        "is_active",
        "starts_at",
        "expires_at",
        "granted_by",
        "get_access_status",
    )

    list_filter = (
        "application",
        "is_active",
        "starts_at",
        "expires_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "notes",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    autocomplete_fields = (
        "user",
        "granted_by",
    )

    list_select_related = (
        "user",
        "granted_by",
    )

    ordering = ("-created_at",)

    @admin.display(description="Access Status")
    def get_access_status(self, obj):
        return "Valid" if obj.is_valid else "Inactive / Expired"

    def save_model(self, request, obj, form, change):

        previous_active = None

        if change:
            previous = ApplicationAccess.objects.filter(
                pk=obj.pk
            ).first()

            if previous:
                previous_active = previous.is_active

        if not obj.granted_by_id:
            obj.granted_by = request.user

        super().save_model(request, obj, form, change)

        event_type = None

        if not change and obj.is_active:
            event_type = SecurityEvent.EventType.ACCESS_GRANTED

        elif previous_active is True and not obj.is_active:
            event_type = SecurityEvent.EventType.ACCESS_REVOKED

        elif previous_active is False and obj.is_active:
            event_type = SecurityEvent.EventType.ACCESS_GRANTED

        if event_type:
            SecurityEvent.objects.create(
                user=obj.user,
                event_type=event_type,
                description=(
                    f"{obj.get_application_display()} access "
                    f"updated by an administrator."
                ),
            )


# =========================================================
# ACTIVE SESSIONS
# =========================================================

@admin.register(Session)
class ActiveSessionAdmin(admin.ModelAdmin):

    list_display = (
        "session_key",
        "get_user",
        "expire_date",
    )

    search_fields = (
        "session_key",
    )

    list_filter = (
        "expire_date",
    )

    readonly_fields = (
        "session_key",
        "expire_date",
    )

    ordering = ("-expire_date",)

    actions = ("revoke_sessions",)

    def get_queryset(self, request):
        return super().get_queryset(request).filter(
            expire_date__gt=timezone.now()
        )

    @admin.display(description="User")
    def get_user(self, obj):

        try:
            session_data = obj.get_decoded()
            user_id = session_data.get("_auth_user_id")

            if not user_id:
                return "Anonymous / Unknown"

            return User.objects.filter(
                pk=user_id
            ).first() or "Unknown User"

        except Exception:
            return "Unknown"

    @admin.action(description="Revoke selected sessions")
    def revoke_sessions(self, request, queryset):

        revoked_by_user = {}

        for session in queryset.iterator():
            try:
                session_data = session.get_decoded()
                user_id = session_data.get("_auth_user_id")

                if user_id:
                    key = str(user_id)
                    revoked_by_user[key] = (
                        revoked_by_user.get(key, 0) + 1
                    )

            except Exception:
                continue

        count = queryset.count()
        queryset.delete()

        with transaction.atomic():
            for user_id, user_session_count in revoked_by_user.items():
                SecurityEvent.objects.create(
                    user_id=user_id,
                    event_type=SecurityEvent.EventType.SESSION_REVOKED,
                    description=(
                        f"{user_session_count} session(s) revoked "
                        "by an administrator."
                    ),
                )

        self.message_user(
            request,
            f"{count} session(s) revoked.",
            messages.SUCCESS,
        )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return True


# =========================================================
# SAVED ITEMS
# =========================================================

@admin.register(SavedItem)
class SavedItemAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "get_content_type",
        "get_content_title",
        "created_at",
    )

    list_filter = (
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "article__title",
        "article__title_fa",
        "book__title",
        "book__title_fa",
        "project__title",
        "project__title_fa",
    )

    readonly_fields = (
        "created_at",
    )

    list_select_related = (
        "user",
        "article",
        "book",
        "project",
    )

    @admin.display(description="Content Type")
    def get_content_type(self, obj):

        if obj.article_id:
            return "Article"

        if obj.book_id:
            return "Book"

        if obj.project_id:
            return "Project"

        return "Unknown"

    @admin.display(description="Content Title")
    def get_content_title(self, obj):
        content = obj.article or obj.book or obj.project
        return content.title if content else "Unknown"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
