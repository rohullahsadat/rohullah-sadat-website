
from django import forms
from django.utils.translation import gettext_lazy as _


class ContactForm(forms.Form):

    name = forms.CharField(
        max_length=100,
        label=_("Name"),
        widget=forms.TextInput(
            attrs={
                "autocomplete": "name",
            }
        ),
    )

    email = forms.EmailField(
        label=_("Email"),
        widget=forms.EmailInput(
            attrs={
                "autocomplete": "email",
            }
        ),
    )

    subject = forms.CharField(
        max_length=200,
        label=_("Subject"),
    )

    message = forms.CharField(
        label=_("Message"),
        widget=forms.Textarea(
            attrs={
                "rows": 6,
            }
        ),
    )

    attachment = forms.FileField(
        required=False,
        label=_("Attachment"),
        help_text=_("Optional. PDF, JPG, JPEG, or PNG. Maximum size: 5 MB."),
    )

    def clean_attachment(self):

        file = self.cleaned_data.get("attachment")

        if not file:
            return file

        # Maximum file size: 5 MB
        max_size = 5 * 1024 * 1024

        if file.size > max_size:
            raise forms.ValidationError(
                _("File size must not exceed 5 MB.")
            )

        allowed_extensions = {
            ".pdf",
            ".jpg",
            ".jpeg",
            ".png",
        }

        filename = file.name.lower()

        if not any(
            filename.endswith(extension)
            for extension in allowed_extensions
        ):
            raise forms.ValidationError(
                _("Only PDF, JPG, JPEG, and PNG files are allowed.")
            )

        return file

