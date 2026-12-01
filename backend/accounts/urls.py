
from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from django.conf import settings
from urllib.parse import urlsplit

from accounts import views
from accounts.forms import (
    AccountPasswordResetForm,
    AccountSetPasswordForm,
)


app_name = "accounts"

# Read domain and protocol from SITE_URL.
# Local:      http://127.0.0.1:8000
# Production: https://rohullahsadat.com
site_url = urlsplit(settings.SITE_URL)
site_domain = site_url.netloc
site_protocol = site_url.scheme or "https"


urlpatterns = [
    # Registration and authentication
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile_view, name="profile"),

    # Dashboard and profile management
    path("dashboard/", views.dashboard_view, name="dashboard"),
    path(
        "profile/edit/",
        views.profile_edit_view,
        name="profile_edit",
    ),
    path("activity/", views.activity_view, name="activity"),

    # Registration email verification
    path(
        "verify-email/<str:token>/",
        views.verify_email_view,
        name="verify_email",
    ),

    # New email address verification
    path(
        "verify-email-change/<str:token>/",
        views.verify_email_change_view,
        name="verify_email_change",
    ),

    # Password reset request
    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            form_class=AccountPasswordResetForm,
            template_name="accounts/password_reset.html",
            email_template_name="accounts/password_reset_email.txt",
            html_email_template_name="accounts/password_reset_email.html",
            subject_template_name="accounts/password_reset_subject.txt",
           extra_email_context={
    "domain": urlsplit(settings.SITE_URL).netloc,
    "protocol": urlsplit(settings.SITE_URL).scheme or "https",
},
            success_url=reverse_lazy(
                "accounts:password_reset_done"
            ),
        ),
        name="password_reset",
    ),

    # Email sent confirmation
    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="accounts/password_reset_done.html",
        ),
        name="password_reset_done",
    ),

    # New password form
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            form_class=AccountSetPasswordForm,
            template_name="accounts/password_reset_confirm.html",
            success_url=reverse_lazy(
                "accounts:password_reset_complete"
            ),
        ),
        name="password_reset_confirm",
    ),

    # Password successfully changed
    path(
        "reset/done/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="accounts/password_reset_complete.html",
        ),
        name="password_reset_complete",
    ),

    # Change password
    path(
        "password/change/",
        views.password_change_view,
        name="password_change",
    ),

    # Saved items
    path(
        "saved/",
        views.saved_items_view,
        name="saved_items",
    ),
    path(
        "saved/remove/<int:item_id>/",
        views.remove_saved_item_view,
        name="remove_saved_item",
    ),

    # Save item
    path(
        "save/<str:content_type>/<int:item_id>/",
        views.save_item_view,
        name="save_item",
    ),
]
