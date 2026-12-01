
from django.contrib import messages
from django.contrib.auth import (
    login as auth_login,
    logout as auth_logout,
    get_user_model,
)
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth import update_session_auth_hash
from django.db.models import Q
from django.utils.http import url_has_allowed_host_and_scheme

from accounts.password_forms import AccountPasswordChangeForm
from django.views.decorators.cache import never_cache
from accounts.forms import (
    RegistrationForm,
    EmailAuthenticationForm,
)
from accounts.models import (
    UserProfile,
    AccountActivity,
    SavedItem,
    SecurityEvent,
)
from accounts.profile_forms import ProfileUpdateForm

from core.models import Article, Book, Project

from accounts.services.verification_service import (
    send_verification_email,
    verify_email_token,
    send_email_change_verification,
    verify_email_change_token,
)


User = get_user_model()


# =========================================================
# SECURITY HELPERS
# =========================================================

def get_client_ip(request):
    """
    Return the remote address observed by Django.

    We intentionally do not trust X-Forwarded-For here because
    it may be supplied or manipulated by the client unless the
    proxy configuration is explicitly trusted.
    """
    return request.META.get("REMOTE_ADDR") or None


def record_failed_login(request):
    """
    Record an unsuccessful login attempt.

    Passwords are never stored.
    """
    identifier = request.POST.get("username", "").strip()[:254]

    user = None

    if identifier:
        user = User.objects.filter(
            Q(username__iexact=identifier)
            | Q(email__iexact=identifier)
        ).first()

    SecurityEvent.objects.create(
        user=user,
        event_type=SecurityEvent.EventType.FAILED_LOGIN,
        attempted_identifier=identifier,
        description="Failed login attempt.",
        ip_address=get_client_ip(request),
        user_agent=request.META.get("HTTP_USER_AGENT", "")[:500],
    )


# =========================================================
# REGISTRATION
# =========================================================

def register_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data["email"]

            user = User.objects.create_user(
                username=email,
                email=email,
                first_name=form.cleaned_data["first_name"],
                last_name=form.cleaned_data["last_name"],
                password=form.cleaned_data["password1"],
                is_active=False,
            )

            UserProfile.objects.create(user=user)

            AccountActivity.objects.create(
                user=user,
                activity_type=AccountActivity.ActivityType.REGISTRATION,
                description="Account created.",
            )

            email_sent = send_verification_email(user, request)

            if email_sent:
                messages.success(
                    request,
                    "Your account was created. Please check your email "
                    "to verify your account.",
                )
            else:
                messages.warning(
                    request,
                    "Your account was created, but the verification email "
                    "could not be sent. Please contact support.",
                )

            return render(
                request,
                "accounts/registration_pending.html",
                {"email": email},
            )

    else:
        form = RegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form},
    )


# =========================================================
# LOGIN
# =========================================================

def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")

    if request.method == "POST":
        form = EmailAuthenticationForm(
            request=request,
            data=request.POST,
        )

        if form.is_valid():
            user = form.get_user()

            auth_login(request, user)

            AccountActivity.objects.create(
                user=user,
                activity_type=AccountActivity.ActivityType.LOGIN,
                description="Successful login.",
            )

            messages.success(
                request,
                "You have successfully signed in.",
            )

            return redirect("accounts:profile")

        # Record unsuccessful authentication attempts.
        record_failed_login(request)

    else:
        form = EmailAuthenticationForm(request=request)

    return render(
        request,
        "accounts/login.html",
        {"form": form},
    )


# =========================================================
# PROFILE
# =========================================================

@never_cache
@login_required
def profile_view(request):
    profile, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    return render(
        request,
        "accounts/profile.html",
        {"profile": profile},
    )
# =========================================================
# DASHBOARD
# =========================================================

@login_required
def dashboard_view(request):
    profile, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    activities = AccountActivity.objects.filter(
        user=request.user
    )[:5]

    context = {
        "profile": profile,
        "recent_activities": activities,
        "activity_count": AccountActivity.objects.filter(
            user=request.user
        ).count(),
    }

    return render(
        request,
        "accounts/dashboard.html",
        context,
    )


# =========================================================
# PROFILE EDIT
# =========================================================

@login_required
def profile_edit_view(request):
    profile, _ = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":
        form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile,
            user=request.user,
        )

        if form.is_valid():
            requested_email = form.cleaned_data["email"].strip()
            current_email = request.user.email.strip()

            form.save()

            AccountActivity.objects.create(
                user=request.user,
                activity_type=AccountActivity.ActivityType.PROFILE_UPDATE,
                description="Profile information updated.",
            )

            if requested_email.casefold() != current_email.casefold():
                email_sent = send_email_change_verification(
                    request.user,
                    requested_email,
                    request,
                )

                if email_sent:
                    messages.success(
                        request,
                        "Your profile was updated. We sent a verification "
                        "link to your new email address. Your current email "
                        "will remain active until you verify the new one.",
                    )
                else:
                    messages.warning(
                        request,
                        "Your profile was updated, but we could not send "
                        "the verification email. Your current email "
                        "address has not been changed.",
                    )
            else:
                messages.success(
                    request,
                    "Your profile has been updated successfully.",
                )

            return redirect("accounts:profile_edit")

    else:
        form = ProfileUpdateForm(
            instance=profile,
            user=request.user,
        )

    return render(
        request,
        "accounts/profile_edit.html",
        {
            "profile": profile,
            "form": form,
        },
    )


# =========================================================
# ACCOUNT ACTIVITY
# =========================================================

@login_required
def activity_view(request):
    activities = AccountActivity.objects.filter(
        user=request.user
    )

    return render(
        request,
        "accounts/activity.html",
        {"activities": activities},
    )


# =========================================================
# LOGOUT
# =========================================================

@require_POST
@login_required
def logout_view(request):
    AccountActivity.objects.create(
        user=request.user,
        activity_type=AccountActivity.ActivityType.LOGOUT,
        description="User signed out.",
    )

    auth_logout(request)

    messages.success(
        request,
        "You have successfully signed out.",
    )

    return redirect("accounts:login")


# =========================================================
# EMAIL VERIFICATION
# =========================================================

def verify_email_view(request, token):
    verified = verify_email_token(token)

    if verified:
        messages.success(
            request,
            "Your email has been verified. You can now sign in.",
        )
    else:
        messages.error(
            request,
            "This verification link is invalid, expired, or has already "
            "been used.",
        )

    return redirect("accounts:login")


def verify_email_change_view(request, token):
    verified = verify_email_change_token(token)

    if verified:
        messages.success(
            request,
            "Your new email address has been verified successfully.",
        )
    else:
        messages.error(
            request,
            "This email-change link is invalid, expired, already used, "
            "or the email address is no longer available.",
        )

    if request.user.is_authenticated:
        return redirect("accounts:profile_edit")

    return redirect("accounts:login")


# =========================================================
# PASSWORD CHANGE
# =========================================================

@login_required
def password_change_view(request):
    if request.method == "POST":
        form = AccountPasswordChangeForm(
            user=request.user,
            data=request.POST,
        )

        if form.is_valid():
            form.save()

            AccountActivity.objects.create(
                user=request.user,
                activity_type=AccountActivity.ActivityType.PASSWORD_CHANGE,
                description="Password changed successfully.",
            )

            update_session_auth_hash(
                request,
                request.user,
            )

            messages.success(
                request,
                "Your password has been changed successfully.",
            )

            return redirect("accounts:password_change")

    else:
        form = AccountPasswordChangeForm(
            user=request.user,
        )

    return render(
        request,
        "accounts/password_change.html",
        {
            "form": form,
        },
    )


# =========================================================
# SAVED ITEMS
# =========================================================

@login_required
def saved_items_view(request):
    saved_items = (
        SavedItem.objects
        .filter(user=request.user)
        .filter(
            Q(article__is_published=True)
            | Q(book__is_published=True)
            | Q(project__is_published=True)
        )
        .select_related(
            "article",
            "book",
            "project",
        )
    )

    articles = [
        item for item in saved_items
        if item.article_id
    ]

    books = [
        item for item in saved_items
        if item.book_id
    ]

    projects = [
        item for item in saved_items
        if item.project_id
    ]

    return render(
        request,
        "accounts/saved_items.html",
        {
            "saved_items": saved_items,
            "saved_articles": articles,
            "saved_books": books,
            "saved_projects": projects,
        },
    )


@login_required
@require_POST
def remove_saved_item_view(request, item_id):
    deleted_count, _ = SavedItem.objects.filter(
        id=item_id,
        user=request.user,
    ).delete()

    if deleted_count:
        messages.success(
            request,
            "Item removed from your saved items.",
        )
    else:
        messages.warning(
            request,
            "Saved item was not found.",
        )

    return redirect("accounts:saved_items")


# =========================================================
# SAVE ITEM
# =========================================================

@login_required
@require_POST
def save_item_view(request, content_type, item_id):

    content_models = {
        "article": Article,
        "book": Book,
        "project": Project,
    }

    model = content_models.get(content_type)

    if model is None:
        messages.error(request, "Invalid item type.")
        return redirect("accounts:saved_items")

    content = get_object_or_404(
        model,
        id=item_id,
        is_published=True,
    )

    saved_item, created = SavedItem.objects.get_or_create(
        user=request.user,
        **{content_type: content},
    )

    if created:
        messages.success(
            request,
            "Item added to your saved items.",
        )
    else:
        messages.info(
            request,
            "This item is already in your saved items.",
        )

    next_url = request.POST.get("next", "")

    if url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)

    return redirect("accounts:saved_items")
