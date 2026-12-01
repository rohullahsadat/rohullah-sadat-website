
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

from .models import BilingualModel


# =========================================================
# RESUME PROFILE
# =========================================================

class ResumeProfile(BilingualModel):

    TRANSLATION_FIELDS = (
        "professional_title",
        "professional_subtitle",
        "professional_summary",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "professional_title",
        "professional_summary",
    )

    professional_title = models.CharField(
        max_length=200,
        blank=True,
    )
    professional_title_fa = models.CharField(
        max_length=200,
        blank=True,
    )

    professional_subtitle = models.CharField(
        max_length=250,
        blank=True,
    )
    professional_subtitle_fa = models.CharField(
        max_length=250,
        blank=True,
    )

    professional_summary = models.TextField(
        blank=True,
    )
    professional_summary_fa = models.TextField(
        blank=True,
    )

    resume_pdf = models.FileField(
        upload_to="resume/",
        blank=True,
    )
    resume_pdf_fa = models.FileField(
        upload_to="resume/",
        blank=True,
    )

    class Meta:
        verbose_name = "Resume Profile"
        verbose_name_plural = "Resume Profile"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return "Resume Profile"


# =========================================================
# EDUCATION
# =========================================================

class Education(BilingualModel):

    TRANSLATION_FIELDS = (
        "degree",
        "field_of_study",
        "institution",
        "location",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "degree",
        "institution",
    )

    degree = models.CharField(max_length=200)
    degree_fa = models.CharField(max_length=200, blank=True)

    field_of_study = models.CharField(max_length=200, blank=True)
    field_of_study_fa = models.CharField(max_length=200, blank=True)

    institution = models.CharField(max_length=250)
    institution_fa = models.CharField(max_length=250, blank=True)

    location = models.CharField(max_length=200, blank=True)
    location_fa = models.CharField(max_length=200, blank=True)

    start_date = models.DateField(
        null=True,
        blank=True,
    )
    end_date = models.DateField(
        null=True,
        blank=True,
    )

    description = models.TextField(blank=True)
    description_fa = models.TextField(blank=True)

    is_published = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Education"
        verbose_name_plural = "Education"
        ordering = ("display_order", "-end_date", "-start_date")

    def __str__(self):
        return self.degree


# =========================================================
# WORK EXPERIENCE
# =========================================================

class WorkExperience(BilingualModel):

    EMPLOYMENT_TYPES = [
        ("full_time", "Full-time"),
        ("part_time", "Part-time"),
        ("contract", "Contract"),
        ("freelance", "Freelance"),
        ("internship", "Internship"),
        ("volunteer", "Volunteer"),
    ]

    TRANSLATION_FIELDS = (
        "job_title",
        "organization",
        "location",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "job_title",
        "organization",
        "description",
    )

    job_title = models.CharField(max_length=200)
    job_title_fa = models.CharField(max_length=200, blank=True)

    organization = models.CharField(max_length=250)
    organization_fa = models.CharField(max_length=250, blank=True)

    location = models.CharField(max_length=200, blank=True)
    location_fa = models.CharField(max_length=200, blank=True)

    employment_type = models.CharField(
        max_length=20,
        choices=EMPLOYMENT_TYPES,
        blank=True,
    )

    start_date = models.DateField(
        null=True,
        blank=True,
    )
    end_date = models.DateField(
        null=True,
        blank=True,
    )

    is_current = models.BooleanField(default=False)

    description = models.TextField(blank=True)
    description_fa = models.TextField(blank=True)

    is_published = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Work Experience"
        verbose_name_plural = "Work Experience"
        ordering = ("display_order", "-start_date")

    def __str__(self):
        return f"{self.job_title} - {self.organization}"


# =========================================================
# SKILL CATEGORY
# =========================================================

class SkillCategory(BilingualModel):

    TRANSLATION_FIELDS = (
        "name",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "name",
    )

    name = models.CharField(max_length=150)
    name_fa = models.CharField(max_length=150, blank=True)

    description = models.TextField(blank=True)
    description_fa = models.TextField(blank=True)

    icon = models.CharField(
        max_length=100,
        blank=True,
        help_text="Icon class or icon name, for example: fa-code",
    )

    is_published = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Skill Category"
        verbose_name_plural = "Skill Categories"
        ordering = ("display_order", "id")

    def __str__(self):
        return self.name


# =========================================================
# SKILL
# =========================================================

class Skill(BilingualModel):

    TRANSLATION_FIELDS = (
        "name",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "name",
    )

    category = models.ForeignKey(
        SkillCategory,
        on_delete=models.CASCADE,
        related_name="skills",
    )

    name = models.CharField(max_length=150)
    name_fa = models.CharField(max_length=150, blank=True)

    description = models.TextField(blank=True)
    description_fa = models.TextField(blank=True)

    proficiency = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[
            MinValueValidator(0),
            MaxValueValidator(100),
        ],
        help_text="Optional proficiency percentage from 0 to 100.",
    )

    icon = models.CharField(
        max_length=100,
        blank=True,
    )

    is_published = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Skill"
        verbose_name_plural = "Skills"
        ordering = ("display_order", "id")

    def __str__(self):
        return self.name


# =========================================================
# ACHIEVEMENT
# =========================================================

class Achievement(BilingualModel):

    TRANSLATION_FIELDS = (
        "title",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
    )

    title = models.CharField(max_length=200)
    title_fa = models.CharField(max_length=200, blank=True)

    value = models.CharField(
        max_length=100,
        blank=True,
        help_text="Optional value, for example: 20+ or 2025.",
    )

    description = models.TextField(blank=True)
    description_fa = models.TextField(blank=True)

    icon = models.CharField(
        max_length=100,
        blank=True,
    )

    is_published = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Achievement"
        verbose_name_plural = "Achievements"
        ordering = ("display_order", "id")

    def __str__(self):
        return self.title


# =========================================================
# LANGUAGE PROFICIENCY
# =========================================================

class LanguageProficiency(BilingualModel):

    TRANSLATION_FIELDS = (
        "language",
        "level",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "language",
        "level",
    )

    language = models.CharField(max_length=100)
    language_fa = models.CharField(max_length=100, blank=True)

    level = models.CharField(max_length=100)
    level_fa = models.CharField(max_length=100, blank=True)

    description = models.TextField(blank=True)
    description_fa = models.TextField(blank=True)

    is_published = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Language Proficiency"
        verbose_name_plural = "Language Proficiencies"
        ordering = ("display_order", "id")

    def __str__(self):
        return f"{self.language} - {self.level}"
