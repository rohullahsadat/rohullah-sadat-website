
from django.db import models
from .models import BilingualModel


# =========================================================
# CONTACT PROFILE
# =========================================================

class ContactProfile(BilingualModel):

    TRANSLATION_FIELDS = (
        "hero_eyebrow",
        "hero_title",
        "hero_description",
        "channels_eyebrow",
        "channels_title",
        "channels_description",
        "form_eyebrow",
        "form_title",
        "form_description",
        "availability_eyebrow",
        "availability_title",
        "faq_eyebrow",
        "faq_title",
        "faq_description",
        "final_cta_eyebrow",
        "final_cta_title",
        "final_cta_description",
    )

    TRANSLATION_REQUIRED_FIELDS = TRANSLATION_FIELDS

    hero_eyebrow = models.CharField(max_length=200)
    hero_eyebrow_fa = models.CharField(max_length=200, blank=True)

    hero_title = models.CharField(max_length=300)
    hero_title_fa = models.CharField(max_length=300, blank=True)

    hero_description = models.TextField()
    hero_description_fa = models.TextField(blank=True)

    channels_eyebrow = models.CharField(max_length=200)
    channels_eyebrow_fa = models.CharField(max_length=200, blank=True)

    channels_title = models.CharField(max_length=300)
    channels_title_fa = models.CharField(max_length=300, blank=True)

    channels_description = models.TextField()
    channels_description_fa = models.TextField(blank=True)

    form_eyebrow = models.CharField(max_length=200)
    form_eyebrow_fa = models.CharField(max_length=200, blank=True)

    form_title = models.CharField(max_length=300)
    form_title_fa = models.CharField(max_length=300, blank=True)

    form_description = models.TextField()
    form_description_fa = models.TextField(blank=True)

    availability_eyebrow = models.CharField(max_length=200)
    availability_eyebrow_fa = models.CharField(max_length=200, blank=True)

    availability_title = models.CharField(max_length=300)
    availability_title_fa = models.CharField(max_length=300, blank=True)

    faq_eyebrow = models.CharField(max_length=200)
    faq_eyebrow_fa = models.CharField(max_length=200, blank=True)

    faq_title = models.CharField(max_length=300)
    faq_title_fa = models.CharField(max_length=300, blank=True)

    faq_description = models.TextField()
    faq_description_fa = models.TextField(blank=True)

    final_cta_eyebrow = models.CharField(max_length=200)
    final_cta_eyebrow_fa = models.CharField(max_length=200, blank=True)

    final_cta_title = models.CharField(max_length=300)
    final_cta_title_fa = models.CharField(max_length=300, blank=True)

    final_cta_description = models.TextField()
    final_cta_description_fa = models.TextField(blank=True)

    contact_email = models.EmailField()

    class Meta:
        verbose_name = "Contact Profile"
        verbose_name_plural = "Contact Profile"

    def __str__(self):
        return "Contact Page Profile"


# =========================================================
# CONTACT SOCIAL LINKS
# =========================================================

class SocialLink(BilingualModel):

    TRANSLATION_FIELDS = (
        "platform",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = TRANSLATION_FIELDS

    platform = models.CharField(max_length=100)
    platform_fa = models.CharField(max_length=100, blank=True)

    url = models.URLField(max_length=500)

    description = models.CharField(max_length=200)
    description_fa = models.CharField(max_length=200, blank=True)

    icon = models.CharField(
        max_length=100,
        help_text="Icon class, for example: fab fa-github",
    )

    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]
        verbose_name = "Social Link"
        verbose_name_plural = "Social Links"

    def __str__(self):
        return self.platform


# =========================================================
# CONTACT PROCESS
# =========================================================

class ContactProcess(BilingualModel):

    TRANSLATION_FIELDS = (
        "title",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = TRANSLATION_FIELDS

    step_number = models.PositiveIntegerField(default=1)

    title = models.CharField(max_length=200)
    title_fa = models.CharField(max_length=200, blank=True)

    description = models.TextField()
    description_fa = models.TextField(blank=True)

    icon = models.CharField(max_length=100, blank=True)

    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]
        verbose_name = "Contact Process Step"
        verbose_name_plural = "Contact Process Steps"

    def __str__(self):
        return f"{self.step_number}. {self.title}"


# =========================================================
# CONTACT AVAILABILITY
# =========================================================

class ContactAvailability(BilingualModel):

    TRANSLATION_FIELDS = (
        "title",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
    )

    title = models.CharField(max_length=200)
    title_fa = models.CharField(max_length=200, blank=True)

    description = models.CharField(max_length=300, blank=True)
    description_fa = models.CharField(max_length=300, blank=True)

    icon = models.CharField(max_length=100, blank=True)

    is_available = models.BooleanField(default=True)

    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]
        verbose_name = "Contact Availability"
        verbose_name_plural = "Contact Availability"

    def __str__(self):
        return self.title


# =========================================================
# CONTACT FAQ
# =========================================================

class ContactFAQ(BilingualModel):

    TRANSLATION_FIELDS = (
        "question",
        "answer",
    )

    TRANSLATION_REQUIRED_FIELDS = TRANSLATION_FIELDS

    question = models.CharField(max_length=300)
    question_fa = models.CharField(max_length=300, blank=True)

    answer = models.TextField()
    answer_fa = models.TextField(blank=True)

    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]
        verbose_name = "Contact FAQ"
        verbose_name_plural = "Contact FAQs"

    def __str__(self):
        return self.question
