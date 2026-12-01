
from django import forms
from django.contrib.auth import get_user_model

from accounts.models import UserProfile


User = get_user_model()


class ProfileUpdateForm(forms.ModelForm):

    username = forms.CharField(
        max_length=150,
        label="Username",
        required=True,
    )

    email = forms.EmailField(
        max_length=254,
        label="Email address",
        required=True,
    )

    first_name = forms.CharField(
        max_length=150,
        label="First name",
        required=False,
    )

    last_name = forms.CharField(
        max_length=150,
        label="Last name",
        required=False,
    )

    class Meta:
        model = UserProfile

        fields = (
            "avatar",
            "bio",
            "website",
            "location",
        )

        widgets = {
            "avatar": forms.ClearableFileInput(
                attrs={
                    "accept": "image/*",
                    "id": "profile-avatar-input",
                }
            ),
            "bio": forms.Textarea(
                attrs={
                    "rows": 5,
                    "maxlength": 500,
                    "placeholder": "Tell us a little about yourself...",
                }
            ),
            "website": forms.URLInput(
                attrs={
                    "placeholder": "https://example.com",
                }
            ),
            "location": forms.TextInput(
                attrs={
                    "placeholder": "City, Country",
                    "maxlength": 120,
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)

        super().__init__(*args, **kwargs)

        if self.user:
            self.fields["username"].initial = self.user.username
            self.fields["email"].initial = self.user.email
            self.fields["first_name"].initial = self.user.first_name
            self.fields["last_name"].initial = self.user.last_name

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        existing = User.objects.filter(
            username__iexact=username
        )

        if self.user:
            existing = existing.exclude(
                pk=self.user.pk
            )

        if existing.exists():
            raise forms.ValidationError(
                "This username is already in use."
            )

        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip()

        existing = User.objects.filter(
            email__iexact=email
        )

        if self.user:
            existing = existing.exclude(
                pk=self.user.pk
            )

        if existing.exists():
            raise forms.ValidationError(
                "This email address is already in use."
            )

        return email

    def save(self, commit=True):
        profile = super().save(commit=commit)

        if self.user and commit:
            self.user.username = self.cleaned_data["username"]
            self.user.first_name = self.cleaned_data["first_name"]
            self.user.last_name = self.cleaned_data["last_name"]

            self.user.save(
                update_fields=[
                    "username",
                    "first_name",
                    "last_name",
                ]
            )

        return profile
