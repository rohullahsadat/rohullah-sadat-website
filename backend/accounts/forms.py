
import logging

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import (
    AuthenticationForm,
    PasswordResetForm,
    SetPasswordForm,
)
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.template.loader import render_to_string
from django.utils.translation import gettext_lazy as _

from accounts.services.email_service import send_account_email


logger = logging.getLogger(__name__)

User = get_user_model()


class RegistrationForm(forms.Form):
    first_name = forms.CharField(
        max_length=150,
        label=_("First name"),
    )

    last_name = forms.CharField(
        max_length=150,
        label=_("Last name"),
    )

    email = forms.EmailField(
        label=_("Email address"),
    )

    password1 = forms.CharField(
        label=_("Password"),
        strip=False,
        widget=forms.PasswordInput(
            attrs={"autocomplete": "new-password"}
        ),
    )

    password2 = forms.CharField(
        label=_("Confirm password"),
        strip=False,
        widget=forms.PasswordInput(
            attrs={"autocomplete": "new-password"}
        ),
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError(
                _("An account with this email already exists.")
            )

        return email

    def clean_password1(self):
        password = self.cleaned_data["password1"]
        validate_password(password)
        return password

    def clean(self):
        cleaned_data = super().clean()

        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error(
                "password2",
                _("The two passwords do not match."),
            )

        return cleaned_data


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label=_("Email address"),
        widget=forms.EmailInput(
            attrs={
                "autofocus": True,
                "autocomplete": "email",
            }
        ),
    )


class AccountPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label=_("Email address"),
        max_length=254,
        widget=forms.EmailInput(
            attrs={"autocomplete": "email"}
        ),
    )

    def send_mail(
        self,
        subject_template_name,
        email_template_name,
        context,
        from_email,
        to_email,
        html_email_template_name=None,
    ):
        try:
            subject = render_to_string(
                subject_template_name,
                context,
            ).strip()

            message = render_to_string(
                email_template_name,
                context,
            )

            html_message = None

            if html_email_template_name:
                html_message = render_to_string(
                    html_email_template_name,
                    context,
                )

            sent = send_account_email(
                recipient=to_email,
                subject=subject,
                message=message,
                html_message=html_message,
            )

            if not sent:
                logger.error(
                    "Password reset email could not be sent to %s",
                    to_email,
                )

        except Exception:
            logger.exception(
                "Password reset email failed for %s",
                to_email,
            )


class AccountSetPasswordForm(SetPasswordForm):
    pass
