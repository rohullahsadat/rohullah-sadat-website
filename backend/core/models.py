
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils.text import slugify
from django.utils.translation import gettext_lazy as _, get_language
from django.db.models.deletion import ProtectedError
from django.conf import settings


# =========================================================
# SHARED BILINGUAL MODEL
# =========================================================

class BilingualModel(models.Model):
    """
    Shared bilingual functionality for Persian and English content.

    Persian fields use the _fa suffix.
    English fields keep their original field names.

    Important:
    No automatic fallback to another language is performed.
    """

    TRANSLATION_FIELDS = ()
    TRANSLATION_REQUIRED_FIELDS = ()

    class Meta:
        abstract = True

    def get_localized(self, field_name, language=None):
        """
        Return the field value for the requested language.

        Persian: field_name_fa
        English: field_name

        Missing translations return an empty string.
        """

        language = (
            language
            or get_language()
            or "en"
        ).split("-")[0].lower()

        if language == "fa":
            localized_field = f"{field_name}_fa"
        else:
            localized_field = field_name

        if localized_field not in self._meta.fields_map and not any(
            field.name == localized_field
            for field in self._meta.get_fields()
        ):
            return ""

        return getattr(self, localized_field, "") or ""

    def missing_translation_fields(self, language=None):
        """
        Return required translation fields that are missing.
        """

        language = (
            language
            or get_language()
            or "en"
        ).split("-")[0].lower()

        missing = []

        for field_name in self.TRANSLATION_REQUIRED_FIELDS:
            localized_field = (
                f"{field_name}_fa"
                if language == "fa"
                else field_name
            )

            value = getattr(self, localized_field, None)

            if value is None or not str(value).strip():
                missing.append(localized_field)

        return missing

    def translation_complete(self, language=None):
        """
        Check whether required translation fields are completed.
        """

        return not self.missing_translation_fields(language)

    def translation_status(self):
        """
        Return translation completion information for both languages.
        """

        return {
            "en": self.translation_complete("en"),
            "fa": self.translation_complete("fa"),
        }


# =========================================================
# PROJECT
# =========================================================

class Project(BilingualModel):

    CATEGORY_CHOICES = [
        ("frontend", _("Frontend Development")),
        ("backend", _("Backend Development")),
        ("fullstack", _("Full Stack Development")),
        ("python", _("Python")),
        ("django", _("Django")),
        ("ai", _("Artificial Intelligence")),
        ("other", _("Other")),
    ]

    LEVEL_CHOICES = [
        ("beginner", _("Beginner")),
        ("intermediate", _("Intermediate")),
        ("advanced", _("Advanced")),
    ]

    STATUS_CHOICES = [
        ("completed", _("Completed")),
        ("in_progress", _("In Progress")),
        ("planned", _("Planned")),
    ]

    TRANSLATION_FIELDS = (
        "title",
        "description",
        "duration",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
        "description",
    )

    # Basic Information

    title = models.CharField(
        max_length=200
    )

    title_fa = models.CharField(
        max_length=200,
        blank=True
    )

    description = models.TextField()

    description_fa = models.TextField(
        blank=True
    )

    # Image

    image = models.ImageField(
        upload_to="projects/",
        blank=True,
        null=True
    )

    # Category

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default="other"
    )

    # Level

    level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default="beginner"
    )

    # Technologies

    technologies = models.CharField(
        max_length=500,
        help_text=_("Separate technologies with commas.")
    )

    # Project Information

    year = models.PositiveIntegerField(
        default=2026
    )

    duration = models.CharField(
        max_length=100,
        blank=True
    )

    duration_fa = models.CharField(
        max_length=100,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="completed"
    )

    # Links

    github_url = models.URLField(
        blank=True
    )

    live_url = models.URLField(
        blank=True
    )

    # Publishing

    is_featured = models.BooleanField(
        default=False
    )

    is_published = models.BooleanField(
        default=True
    )

    # Timestamps

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    @property
    def technology_list(self):
        return [
            tech.strip()
            for tech in self.technologies.split(",")
            if tech.strip()
        ]

    def __str__(self):
        return self.title


# =========================================================
# PROJECT DETAIL
# =========================================================

class ProjectDetail(BilingualModel):

    TRANSLATION_FIELDS = (
        "overview",
        "role",
        "features",
        "challenges",
        "what_i_learned",
        "future_improvements",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "overview",
    )

    project = models.OneToOneField(
        Project,
        on_delete=models.CASCADE,
        related_name="detail"
    )

    # Overview

    overview = models.TextField(
        blank=True
    )

    overview_fa = models.TextField(
        blank=True
    )

    # Role

    role = models.CharField(
        max_length=200,
        blank=True
    )

    role_fa = models.CharField(
        max_length=200,
        blank=True
    )

    # Features

    features = models.TextField(
        blank=True,
        help_text=_("Write each feature on a new line.")
    )

    features_fa = models.TextField(
        blank=True,
        help_text=_("Write each feature in Persian, one per line.")
    )

    # Challenges

    challenges = models.TextField(
        blank=True
    )

    challenges_fa = models.TextField(
        blank=True
    )

    # What I Learned

    what_i_learned = models.TextField(
        blank=True
    )

    what_i_learned_fa = models.TextField(
        blank=True
    )

    # Future Improvements

    future_improvements = models.TextField(
        blank=True
    )

    future_improvements_fa = models.TextField(
        blank=True
    )

    # Timestamps

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"Details - {self.project.title}"


# =========================================================
# CREATE PROJECT DETAIL AUTOMATICALLY
# =========================================================

@receiver(post_save, sender=Project)
def create_project_detail(
    sender,
    instance,
    created,
    **kwargs
):
    if created and not kwargs.get("raw", False):
        ProjectDetail.objects.create(
            project=instance
        )


# =========================================================
# ABOUT SECTION
# =========================================================

class AboutProfile(BilingualModel):

    TRANSLATION_FIELDS = (
        "name",
        "professional_title",
        "introduction",
        "mission",
        "vision",
        "values",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "professional_title",
        "introduction",
        "mission",
        "vision",
        "values",
    )

    name = models.CharField(
        max_length=100
    )

    name_fa = models.CharField(
        max_length=100,
        blank=True
    )

    professional_title = models.CharField(
        max_length=200
    )

    professional_title_fa = models.CharField(
        max_length=200,
        blank=True
    )

    image = models.ImageField(
        upload_to="about/",
        blank=True,
        null=True
    )

    introduction = models.TextField()

    introduction_fa = models.TextField(
        blank=True
    )

    mission = models.TextField()

    mission_fa = models.TextField(
        blank=True
    )

    vision = models.TextField()

    vision_fa = models.TextField(
        blank=True
    )

    values = models.TextField()

    values_fa = models.TextField(
        blank=True
    )

    def __str__(self):
        return self.name



# =========================================================
# ABOUT QUICK FACTS
# =========================================================

class AboutFact(BilingualModel):

    TRANSLATION_FIELDS = (
        "label",
        "value",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "label",
        "value",
    )

    label = models.CharField(max_length=100)
    label_fa = models.CharField(max_length=100, blank=True)

    value = models.CharField(max_length=200)
    value_fa = models.CharField(max_length=200, blank=True)

    icon = models.CharField(max_length=100, blank=True)

    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return self.label


# =========================================================
# ABOUT JOURNEY / TIMELINE
# =========================================================

class AboutJourney(BilingualModel):

    TRANSLATION_FIELDS = (
        "label",
        "title",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "label",
        "title",
        "description",
    )

    year = models.CharField(max_length=30)

    label = models.CharField(max_length=150)
    label_fa = models.CharField(max_length=150, blank=True)

    title = models.CharField(max_length=200)
    title_fa = models.CharField(max_length=200, blank=True)

    description = models.TextField()
    description_fa = models.TextField(blank=True)

    display_order = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return f"{self.year} - {self.title}"


# =========================================================
# ABOUT FUTURE VISION
# =========================================================

class AboutFuture(BilingualModel):

    TRANSLATION_FIELDS = (
        "eyebrow",
        "heading",
        "heading_highlight",
        "description",
        "signature",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "eyebrow",
        "heading",
        "heading_highlight",
        "description",
        "signature",
    )

    eyebrow = models.CharField(max_length=150)
    eyebrow_fa = models.CharField(max_length=150, blank=True)

    heading = models.CharField(max_length=250)
    heading_fa = models.CharField(max_length=250, blank=True)

    heading_highlight = models.CharField(max_length=250)
    heading_highlight_fa = models.CharField(max_length=250, blank=True)

    description = models.TextField()
    description_fa = models.TextField(blank=True)

    signature = models.CharField(max_length=250)
    signature_fa = models.CharField(max_length=250, blank=True)

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ProtectedError(
            "This content cannot be deleted.",
            self
        )

    def __str__(self):
        return "About Future Vision"


# =========================================================
# ABOUT CALL TO ACTION
# =========================================================

class AboutCTA(BilingualModel):

    TRANSLATION_FIELDS = (
        "eyebrow",
        "heading",
        "heading_highlight",
        "description",
        "primary_button_text",
        "secondary_button_text",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "eyebrow",
        "heading",
        "heading_highlight",
        "description",
        "primary_button_text",
        "secondary_button_text",
    )

    eyebrow = models.CharField(max_length=200)
    eyebrow_fa = models.CharField(max_length=200, blank=True)

    heading = models.CharField(max_length=200)
    heading_fa = models.CharField(max_length=200, blank=True)

    heading_highlight = models.CharField(max_length=200)
    heading_highlight_fa = models.CharField(max_length=200, blank=True)

    description = models.TextField()
    description_fa = models.TextField(blank=True)

    primary_button_text = models.CharField(max_length=100)
    primary_button_text_fa = models.CharField(max_length=100, blank=True)

    secondary_button_text = models.CharField(max_length=100)
    secondary_button_text_fa = models.CharField(max_length=100, blank=True)

    primary_url = models.CharField(max_length=300, default="/en/contact/")
    secondary_url = models.CharField(max_length=300, default="/en/resume/")

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ProtectedError(
            "This content cannot be deleted.",
            self
        )

    def __str__(self):
        return "About Call To Action"

# =========================================================
# BOOK SECTION
# =========================================================

class Book(BilingualModel):

    CATEGORY_CHOICES = [
        ("programming", _("Programming")),
        ("technology", _("Technology")),
        ("business", _("Business")),
        ("personal_development", _("Personal Development")),
        ("fiction", _("Fiction")),
        ("other", _("Other")),
    ]

    STATUS_CHOICES = [
        ("published", _("Published")),
        ("reading", _("Currently Reading")),
        ("planned", _("Planned")),
        ("coming_soon", _("Coming Soon")),
    ]

    ACCESS_CHOICES = [
        ("free", _("Free")),
        ("paid", _("Paid")),
    ]

    TRANSLATION_FIELDS = (
        "title",
        "author",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
    )

    title = models.CharField(
        max_length=200
    )

    title_fa = models.CharField(
        max_length=200,
        blank=True
    )

    author = models.CharField(
        max_length=200,
        blank=True
    )

    author_fa = models.CharField(
        max_length=200,
        blank=True
    )

    cover = models.ImageField(
        upload_to="books/covers/",
        blank=True,
        null=True
    )

    description = models.TextField(
        blank=True
    )

    description_fa = models.TextField(
        blank=True
    )

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default="other"
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="planned"
    )

    access_type = models.CharField(
        max_length=10,
        choices=ACCESS_CHOICES,
        default="free"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    currency = models.CharField(
        max_length=10,
        default="USD"
    )

    # English PDF

    pdf_file = models.FileField(
        upload_to="books/pdfs/",
        blank=True,
        null=True
    )

    # Optional Persian PDF edition

    pdf_file_fa = models.FileField(
        upload_to="books/pdfs/fa/",
        blank=True,
        null=True
    )

    is_featured = models.BooleanField(
        default=False
    )

    is_published = models.BooleanField(
        default=True
    )

    is_favorite = models.BooleanField(
        default=False
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    # =====================================================
    # DOWNLOAD SETTINGS
    # =====================================================

    download_enabled = models.BooleanField(
        default=True,
        verbose_name=_("Download Enabled"),
        help_text=_("Allow downloading this book.")
    )

    max_downloads = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Maximum Downloads"),
        help_text=_(
            "Maximum downloads per user. Set 0 for unlimited."
        )
    )


    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.title




# =========================================================
# BOOK DETAILS
# =========================================================

class BookDetail(BilingualModel):

    TRANSLATION_FIELDS = (
        "introduction",
        "table_of_contents",
        "key_lessons",
        "about_author",
    )

    TRANSLATION_REQUIRED_FIELDS = ()

    book = models.OneToOneField(
        Book,
        on_delete=models.CASCADE,
        related_name="detail"
    )

    # Introduction
    introduction = models.TextField(
        blank=True
    )

    introduction_fa = models.TextField(
        blank=True
    )

    # Table of Contents
    table_of_contents = models.TextField(
        blank=True,
        help_text="Enter each chapter on a separate line."
    )

    table_of_contents_fa = models.TextField(
        blank=True,
        help_text="Enter each chapter in Persian on a separate line."
    )

    # Key Lessons
    key_lessons = models.TextField(
        blank=True,
        help_text="Enter each lesson on a separate line."
    )

    key_lessons_fa = models.TextField(
        blank=True
    )

    # About the Author
    about_author = models.TextField(
        blank=True
    )

    about_author_fa = models.TextField(
        blank=True
    )

    # Optional external information
    publisher = models.CharField(
        max_length=200,
        blank=True
    )

    publication_year = models.PositiveIntegerField(
        blank=True,
        null=True
    )

    page_count = models.PositiveIntegerField(
        blank=True,
        null=True
    )

    def __str__(self):
        return f"Details: {self.book.title}"
    
    
    
    
    # =========================================================
# BOOK DOWNLOAD HISTORY
# =========================================================

class BookDownload(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="book_downloads"
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name="download_records"
    )

    downloaded_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-downloaded_at"]
        indexes = [
            models.Index(fields=["user", "book"]),
        ]

    def __str__(self):
        return f"{self.user} - {self.book.title}"

# =========================================================
# ARTICLE SECTION
# =========================================================

class Article(BilingualModel):

    CATEGORY_CHOICES = [
        ("programming", _("Programming")),
        ("web_development", _("Web Development")),
        ("python", _("Python")),
        ("django", _("Django")),
        ("javascript", _("JavaScript")),
        ("ai", _("Artificial Intelligence")),
        ("technology", _("Technology")),
        ("career", _("Career")),
        ("other", _("Other")),
    ]

    TRANSLATION_FIELDS = (
        "title",
        "excerpt",
        "content",
        "author",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
        "content",
    )

    title = models.CharField(
        max_length=250
    )

    title_fa = models.CharField(
        max_length=250,
        blank=True
    )

    # Existing English URL slug

    slug = models.SlugField(
        max_length=250,
        unique=True,
        blank=True
    )

    # Persian URL slug

    slug_fa = models.SlugField(
        max_length=250,
        unique=True,
        blank=True,
        null=True
    )

    author = models.CharField(
        max_length=200,
        default="Rohullah Sadat"
    )

    author_fa = models.CharField(
        max_length=200,
        blank=True
    )

    cover = models.ImageField(
        upload_to="articles/covers/",
        blank=True,
        null=True
    )

    excerpt = models.TextField(
        blank=True
    )

    excerpt_fa = models.TextField(
        blank=True
    )

    content = models.TextField(
        blank=True
    )

    content_fa = models.TextField(
        blank=True
    )

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default="other"
    )

    is_featured = models.BooleanField(
        default=False
    )

    is_published = models.BooleanField(
        default=True
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    published_at = models.DateTimeField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):

        if not self.slug:
            self.slug = slugify(
                self.title,
                allow_unicode=True
            )

        if self.slug_fa == "":
            self.slug_fa = None

        if self.title_fa and not self.slug_fa:
            self.slug_fa = slugify(
                self.title_fa,
                allow_unicode=True
            ) or None

        super().save(*args, **kwargs)


# =========================================================
# GALLERY IMAGE
# =========================================================

class GalleryImage(BilingualModel):

    CATEGORY_CHOICES = [
        ("personal", _("Personal")),
        ("projects", _("Projects")),
        ("events", _("Events")),
        ("programming", _("Programming")),
        ("education", _("Education")),
        ("technology", _("Technology")),
        ("other", _("Other")),
        ("certificates", _("Certificates")),
    ]

    TRANSLATION_FIELDS = (
        "title",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
    )

    title = models.CharField(
        max_length=250,
        blank=True
    )

    title_fa = models.CharField(
        max_length=250,
        blank=True
    )

    image = models.ImageField(
        upload_to="gallery/"
    )

    description = models.TextField(
        blank=True
    )

    description_fa = models.TextField(
        blank=True
    )

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default="other"
    )

    is_featured = models.BooleanField(
        default=False
    )

    is_published = models.BooleanField(
        default=True
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.title or f"Gallery Image {self.id}"


# =========================================================
# GALLERY VIDEO
# =========================================================

class GalleryVideo(BilingualModel):

    CATEGORY_CHOICES = [
        ("programming", _("Programming")),
        ("projects", _("Projects")),
        ("education", _("Education")),
        ("technology", _("Technology")),
        ("events", _("Events")),
        ("other", _("Other")),
    ]

    TRANSLATION_FIELDS = (
        "title",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
    )

    title = models.CharField(
        max_length=250,
        blank=True
    )

    title_fa = models.CharField(
        max_length=250,
        blank=True
    )

    video = models.FileField(
        upload_to="gallery/videos/"
    )

    project = models.ForeignKey(
        Project,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="gallery_videos"
    )

    description = models.TextField(
        blank=True
    )

    description_fa = models.TextField(
        blank=True
    )

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default="other"
    )

    is_featured = models.BooleanField(
        default=False
    )

    is_published = models.BooleanField(
        default=True
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.title or f"Gallery Video {self.id}"


# =========================================================
# CERTIFICATION
# =========================================================

class Certification(BilingualModel):

    TRANSLATION_FIELDS = (
        "title",
        "organization",
        "platform",
        "description",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
        "organization",
    )

    title = models.CharField(
        max_length=250
    )

    title_fa = models.CharField(
        max_length=250,
        blank=True
    )

    organization = models.CharField(
        max_length=200
    )

    organization_fa = models.CharField(
        max_length=200,
        blank=True
    )

    platform = models.CharField(
        max_length=100,
        blank=True
    )

    platform_fa = models.CharField(
        max_length=100,
        blank=True
    )

    issued_date = models.DateField(
        blank=True,
        null=True
    )

    description = models.TextField(
        blank=True
    )

    description_fa = models.TextField(
        blank=True
    )

    gallery_image = models.ForeignKey(
        GalleryImage,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="certifications"
    )

    pdf = models.FileField(
        upload_to="certifications/",
        blank=True,
        null=True
    )

    verification_url = models.URLField(
        blank=True
    )

    is_published = models.BooleanField(
        default=True
    )

    display_order = models.PositiveIntegerField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.title




#========================================================================
#========================================================================

# =========================================================
# HOMEPAGE CONTENT
# =========================================================

class HomePageContent(BilingualModel):
    """
    Main homepage content.
    Only one homepage settings record should be used.
    """

    TRANSLATION_FIELDS = (
        "seo_title",
        "seo_description",
        "og_title",
        "og_description",
        "skills_heading",
        "skills_subheading",
        "projects_heading",
        "projects_subheading",
        "cta_heading",
        "cta_description",
        "cta_button_text",
        "cta_secondary_button_text",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "seo_title",
        "skills_heading",
        "projects_heading",
        "cta_heading",
    )

    # SEO
    seo_title = models.CharField(max_length=250, blank=True)
    seo_title_fa = models.CharField(max_length=250, blank=True)

    seo_description = models.TextField(blank=True)
    seo_description_fa = models.TextField(blank=True)

    og_title = models.CharField(max_length=250, blank=True)
    og_title_fa = models.CharField(max_length=250, blank=True)

    og_description = models.TextField(blank=True)
    og_description_fa = models.TextField(blank=True)

    # Skills section
    skills_heading = models.CharField(max_length=200, blank=True)
    skills_heading_fa = models.CharField(max_length=200, blank=True)

    skills_subheading = models.TextField(blank=True)
    skills_subheading_fa = models.TextField(blank=True)

    # Featured projects section
    projects_heading = models.CharField(max_length=200, blank=True)
    projects_heading_fa = models.CharField(max_length=200, blank=True)

    projects_subheading = models.TextField(blank=True)
    projects_subheading_fa = models.TextField(blank=True)

    # Call to action
    cta_heading = models.CharField(max_length=250, blank=True)
    cta_heading_fa = models.CharField(max_length=250, blank=True)

    cta_description = models.TextField(blank=True)
    cta_description_fa = models.TextField(blank=True)

    cta_button_text = models.CharField(max_length=100, blank=True)
    cta_button_text_fa = models.CharField(max_length=100, blank=True)

    cta_button_url = models.CharField(max_length=300, blank=True)

    cta_secondary_button_text = models.CharField(max_length=100, blank=True)
    cta_secondary_button_text_fa = models.CharField(max_length=100, blank=True)

    cta_secondary_button_url = models.CharField(max_length=300, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        # Keep the homepage settings record.
        return

    def __str__(self):
        return "Homepage Content"


# =========================================================
# HOMEPAGE HERO SLIDES
# =========================================================

class HomeSlide(BilingualModel):

    TRANSLATION_FIELDS = (
        "eyebrow",
        "title",
        "subtitle",
        "description",
        "button_primary_text",
        "button_secondary_text",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
        "description",
    )

    eyebrow = models.CharField(max_length=200, blank=True)
    eyebrow_fa = models.CharField(max_length=200, blank=True)

    title = models.CharField(max_length=250)
    title_fa = models.CharField(max_length=250, blank=True)

    subtitle = models.CharField(max_length=250, blank=True)
    subtitle_fa = models.CharField(max_length=250, blank=True)

    description = models.TextField()
    description_fa = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="homepage/slides/",
        blank=True,
        null=True
    )

    button_primary_text = models.CharField(max_length=100, blank=True)
    button_primary_text_fa = models.CharField(max_length=100, blank=True)

    button_primary_url = models.CharField(max_length=300, blank=True)

    button_secondary_text = models.CharField(max_length=100, blank=True)
    button_secondary_text_fa = models.CharField(max_length=100, blank=True)

    button_secondary_url = models.CharField(max_length=300, blank=True)

    display_order = models.PositiveIntegerField(default=0)

    is_published = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "id"]
        verbose_name = "Homepage Slide"
        verbose_name_plural = "Homepage Slides"

    def __str__(self):
        return self.title


# =========================================================
# HOMEPAGE SKILLS
# =========================================================

class HomeSkill(BilingualModel):

    TRANSLATION_FIELDS = (
        "title",
        "description",
        "technologies",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
        "description",
    )

    title = models.CharField(max_length=150)
    title_fa = models.CharField(max_length=150, blank=True)

    description = models.TextField(blank=True)
    description_fa = models.TextField(blank=True)

    # Comma-separated technology names.
    technologies = models.CharField(max_length=500, blank=True)
    technologies_fa = models.CharField(max_length=500, blank=True)

    icon = models.CharField(
        max_length=100,
        blank=True,
        help_text="Icon name used by the homepage design."
    )

    display_order = models.PositiveIntegerField(default=0)

    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "id"]
        verbose_name = "Homepage Skill"
        verbose_name_plural = "Homepage Skills"

    @property
    def technology_list(self):
        return [
            item.strip()
            for item in self.technologies.split(",")
            if item.strip()
        ]

    def __str__(self):
        return self.title


# =========================================================
# HOMEPAGE FEATURED PROJECTS
# =========================================================

class HomeFeaturedProject(BilingualModel):

    TRANSLATION_FIELDS = (
        "category",
        "title",
        "description",
        "technologies",
        "button_text",
    )

    TRANSLATION_REQUIRED_FIELDS = (
        "title",
        "description",
    )

    category = models.CharField(max_length=150, blank=True)
    category_fa = models.CharField(max_length=150, blank=True)

    title = models.CharField(max_length=200)
    title_fa = models.CharField(max_length=200, blank=True)

    description = models.TextField()
    description_fa = models.TextField(blank=True)

    technologies = models.CharField(max_length=500, blank=True)
    technologies_fa = models.CharField(max_length=500, blank=True)

    image = models.ImageField(
        upload_to="homepage/featured-projects/",
        blank=True,
        null=True
    )

    button_text = models.CharField(max_length=100, blank=True)
    button_text_fa = models.CharField(max_length=100, blank=True)

    project_url = models.CharField(max_length=300, blank=True)

    display_order = models.PositiveIntegerField(default=0)

    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "id"]
        verbose_name = "Homepage Featured Project"
        verbose_name_plural = "Homepage Featured Projects"

    @property
    def technology_list(self):
        return [
            item.strip()
            for item in self.technologies.split(",")
            if item.strip()
        ]

    def __str__(self):
        return self.title






# =========================================================
# RESUME MODELS
# =========================================================

from .resume_models import (
    ResumeProfile,
    Education,
    WorkExperience,
    SkillCategory,
    Skill,
    Achievement,
    LanguageProficiency,
)


# =========================================================
# CONTACT MODELS
# =========================================================

from .contact_models import (
    ContactProfile,
    SocialLink,
    ContactProcess,
    ContactAvailability,
    ContactFAQ,
)

