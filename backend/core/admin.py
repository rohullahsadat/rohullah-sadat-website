
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Project,
    ProjectDetail,
    AboutProfile,
    AboutFact,
    AboutJourney,
    AboutFuture,
    AboutCTA,
    Book,
    Article,
    GalleryImage,
    GalleryVideo,
    Certification,
    HomePageContent,
    HomeSlide,
    HomeSkill,
    HomeFeaturedProject,
    BookDetail,
    BookDownload,
    
    ResumeProfile,
    Education,
    WorkExperience,
    SkillCategory,
    Skill,
    Achievement,
    LanguageProficiency,
    ContactProfile,
    SocialLink,
    ContactProcess,
    ContactAvailability,
    ContactFAQ,
    
)

# =========================================================
# SHARED ADMIN HELPERS
# =========================================================

class BilingualAdminMixin:
    """
    Shared admin functionality for bilingual content.
    """

    @admin.display(description="Translation Status")
    def translation_status_display(self, obj):

        status = obj.translation_status()

        english_label = "Complete" if status["en"] else "Incomplete"
        persian_label = "Complete" if status["fa"] else "Incomplete"

        english_color = "#16a34a" if status["en"] else "#dc2626"
        persian_color = "#16a34a" if status["fa"] else "#dc2626"

        return format_html(
            '<span style="color:{};font-weight:600;">EN: {}</span>'
            '<br>'
            '<span style="color:{};font-weight:600;">FA: {}</span>',
            english_color,
            english_label,
            persian_color,
            persian_label,
        )


# =========================================================
# PROJECT ADMIN
# =========================================================

@admin.register(Project)
class ProjectAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "title", "title_fa", "category", "level", "status",
        "year", "is_featured", "is_published",
        "translation_status_display",
    )

    list_filter = (
        "category", "level", "status",
        "is_featured", "is_published", "year",
    )

    search_fields = (
        "title", "title_fa", "description",
        "description_fa", "technologies",
    )

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("English Content", {
            "fields": ("title", "description", "duration"),
        }),
        ("Persian Content", {
            "fields": ("title_fa", "description_fa", "duration_fa"),
        }),
        ("Shared Project Information", {
            "fields": (
                "image", "category", "level", "technologies",
                "year", "status", "github_url", "live_url",
            ),
        }),
        ("Publishing", {
            "fields": ("is_featured", "is_published"),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    ordering = ("-created_at",)
    list_per_page = 25


# =========================================================
# PROJECT DETAIL ADMIN
# =========================================================

@admin.register(ProjectDetail)
class ProjectDetailAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "project", "role", "role_fa",
        "translation_status_display", "created_at", "updated_at",
    )

    search_fields = (
        "project__title", "project__title_fa",
        "overview", "overview_fa", "role", "role_fa",
        "features", "features_fa", "challenges", "challenges_fa",
        "what_i_learned", "what_i_learned_fa",
    )

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("Project", {"fields": ("project",)}),
        ("English Content", {
            "fields": (
                "overview", "role", "features", "challenges",
                "what_i_learned", "future_improvements",
            ),
        }),
        ("Persian Content", {
            "fields": (
                "overview_fa", "role_fa", "features_fa",
                "challenges_fa", "what_i_learned_fa",
                "future_improvements_fa",
            ),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    list_per_page = 25


# =========================================================
# ABOUT PROFILE ADMIN
# =========================================================

@admin.register(AboutProfile)
class AboutProfileAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "name", "name_fa", "professional_title",
        "professional_title_fa", "translation_status_display",
    )

    search_fields = (
        "name", "name_fa", "professional_title",
        "professional_title_fa", "introduction", "introduction_fa",
    )

    fieldsets = (
        ("English Content", {
            "fields": (
                "name", "professional_title", "introduction",
                "mission", "vision", "values",
            ),
        }),
        ("Persian Content", {
            "fields": (
                "name_fa", "professional_title_fa",
                "introduction_fa", "mission_fa",
                "vision_fa", "values_fa",
            ),
        }),
        ("Shared Information", {"fields": ("image",)}),
    )

    list_per_page = 25



# =========================================================
# ABOUT PAGE - QUICK FACTS
# =========================================================

@admin.register(AboutFact)
class AboutFactAdmin(BilingualAdminMixin, admin.ModelAdmin):
    list_display = (
        "label",
        "label_fa",
        "value",
        "value_fa",
        "display_order",
        "is_published",
        "translation_status_display",
    )

    search_fields = ("label", "label_fa", "value", "value_fa")

    list_filter = ("is_published",)

    fieldsets = (
        ("English Content", {
            "fields": ("label", "value"),
        }),
        ("Persian Content", {
            "fields": ("label_fa", "value_fa"),
        }),
        ("Display Settings", {
            "fields": ("icon", "display_order", "is_published"),
        }),
    )


# =========================================================
# ABOUT PAGE - JOURNEY / TIMELINE
# =========================================================

@admin.register(AboutJourney)
class AboutJourneyAdmin(BilingualAdminMixin, admin.ModelAdmin):
    list_display = (
        "year",
        "title",
        "title_fa",
        "display_order",
        "is_published",
        "translation_status_display",
    )

    search_fields = (
        "year",
        "label",
        "label_fa",
        "title",
        "title_fa",
    )

    list_filter = ("is_published",)

    fieldsets = (
        ("Shared Information", {
            "fields": ("year",),
        }),
        ("English Content", {
            "fields": ("label", "title", "description"),
        }),
        ("Persian Content", {
            "fields": ("label_fa", "title_fa", "description_fa"),
        }),
        ("Display Settings", {
            "fields": ("display_order", "is_published"),
        }),
    )


# =========================================================
# ABOUT PAGE - FUTURE VISION
# =========================================================

class AboutSingletonAdmin(BilingualAdminMixin, admin.ModelAdmin):
    def has_add_permission(self, request):
        return (
            not self.model.objects.exists()
            and super().has_add_permission(request)
        )

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AboutFuture)
class AboutFutureAdmin(AboutSingletonAdmin):
    list_display = (
        "eyebrow",
        "heading",
        "translation_status_display",
    )

    fieldsets = (
        ("English Content", {
            "fields": (
                "eyebrow",
                "heading",
                "heading_highlight",
                "description",
                "signature",
            ),
        }),
        ("Persian Content", {
            "fields": (
                "eyebrow_fa",
                "heading_fa",
                "heading_highlight_fa",
                "description_fa",
                "signature_fa",
            ),
        }),
    )


# =========================================================
# ABOUT PAGE - CALL TO ACTION
# =========================================================

@admin.register(AboutCTA)
class AboutCTAAdmin(AboutSingletonAdmin):
    list_display = (
        "eyebrow",
        "heading",
        "translation_status_display",
    )

    fieldsets = (
        ("English Content", {
            "fields": (
                "eyebrow",
                "heading",
                "heading_highlight",
                "description",
                "primary_button_text",
                "secondary_button_text",
            ),
        }),
        ("Persian Content", {
            "fields": (
                "eyebrow_fa",
                "heading_fa",
                "heading_highlight_fa",
                "description_fa",
                "primary_button_text_fa",
                "secondary_button_text_fa",
            ),
        }),
        ("Button Links", {
            "fields": ("primary_url", "secondary_url"),
        }),
    )
# =========================================================
# BOOK ADMIN
# =========================================================

@admin.register(Book)
class BookAdmin(BilingualAdminMixin, admin.ModelAdmin):
    list_display = (
        "title",
        "title_fa",
        "author",
        "author_fa",
        "category",
        "status",
        "access_type",
        "download_enabled",
        "max_downloads",
        "is_featured",
        "is_published",
        "translation_status_display",
    )
    
    list_filter = (
    "category",
    "status",
    "access_type",
    "download_enabled",
    "is_featured",
    "is_published",
    "is_favorite",
)

    search_fields = (
        "title", "title_fa", "author", "author_fa",
        "description", "description_fa",
    )

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("English Content", {
            "fields": ("title", "author", "description"),
        }),
        ("Persian Content", {
            "fields": ("title_fa", "author_fa", "description_fa"),
        }),
        ("Book Files", {
            "fields": ("cover", "pdf_file", "pdf_file_fa"),
        }),
                ("Shared Book Information", {
            "fields": (
                "category",
                "status",
                "access_type",
                "price",
                "currency",
            ),
        }),

        ("Download Settings", {
            "fields": (
                "download_enabled",
                "max_downloads",
            ),
            "description": (
                "Control book downloads. "
                "Set maximum downloads to 0 for unlimited downloads."
            ),
        }),
        
        
        ("Publishing", {
            "fields": (
                "is_featured", "is_published",
                "is_favorite", "display_order",
            ),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    ordering = ("display_order", "-created_at")
    list_per_page = 25




# =========================================================
# BOOK DETAILS ADMIN
# =========================================================

@admin.register(BookDetail)
class BookDetailAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "book",
        "publisher",
        "publication_year",
        "page_count",
        "translation_status_display",
    )

    search_fields = (
        "book__title",
        "book__title_fa",
        "introduction",
        "introduction_fa",
    )

    autocomplete_fields = ("book",)

    fieldsets = (
        ("Book Selection", {
            "fields": ("book",)
        }),

        ("English Content", {
            "fields": (
                "introduction",
                "table_of_contents",
                "key_lessons",
                "about_author",
            )
        }),

        ("Persian Content", {
            "fields": (
                "introduction_fa",
                "table_of_contents_fa",
                "key_lessons_fa",
                "about_author_fa",
            )
        }),

        ("Publication Information", {
            "fields": (
                "publisher",
                "publication_year",
                "page_count",
            )
        }),
    )





# =========================================================
# BOOK DOWNLOAD HISTORY ADMIN
# =========================================================

@admin.register(BookDownload)
class BookDownloadAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "book",
        "downloaded_at",
    )

    list_filter = (
        "downloaded_at",
        "book",
    )

    search_fields = (
        "user__username",
        "user__email",
        "book__title",
        "book__title_fa",
    )

    readonly_fields = (
        "user",
        "book",
        "downloaded_at",
    )

    list_select_related = (
        "user",
        "book",
    )

    ordering = (
        "-downloaded_at",
    )

    list_per_page = 50

    def has_add_permission(self, request):
        return False
# =========================================================
# ARTICLE ADMIN
# =========================================================

@admin.register(Article)
class ArticleAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "title", "title_fa", "author", "category",
        "is_featured", "is_published", "published_at",
        "translation_status_display",
    )

    list_filter = ("category", "is_featured", "is_published", "published_at")

    search_fields = (
        "title", "title_fa", "slug", "slug_fa",
        "author", "author_fa", "excerpt", "excerpt_fa",
        "content", "content_fa",
    )

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("English Content", {
            "fields": ("title", "slug", "author", "excerpt", "content"),
        }),
        ("Persian Content", {
            "fields": (
                "title_fa", "slug_fa", "author_fa",
                "excerpt_fa", "content_fa",
            ),
        }),
        ("Article Image", {"fields": ("cover",)}),
        ("Publishing Information", {
            "fields": (
                "category", "is_featured", "is_published",
                "display_order", "published_at",
            ),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    ordering = ("display_order", "-published_at", "-created_at")
    date_hierarchy = "published_at"
    list_per_page = 25


# =========================================================
# GALLERY IMAGE ADMIN
# =========================================================

@admin.register(GalleryImage)
class GalleryImageAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "title", "title_fa", "category", "is_featured",
        "is_published", "display_order",
        "translation_status_display",
    )

    list_filter = ("category", "is_featured", "is_published")

    search_fields = (
        "title", "title_fa", "description", "description_fa",
    )

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("English Content", {"fields": ("title", "description")}),
        ("Persian Content", {"fields": ("title_fa", "description_fa")}),
        ("Image", {"fields": ("image",)}),
        ("Shared Information", {
            "fields": (
                "category", "is_featured",
                "is_published", "display_order",
            ),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    ordering = ("display_order", "-created_at")
    list_per_page = 25


# =========================================================
# GALLERY VIDEO ADMIN
# =========================================================

@admin.register(GalleryVideo)
class GalleryVideoAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "title", "title_fa", "project", "category",
        "is_featured", "is_published",
        "translation_status_display",
    )

    list_filter = ("category", "is_featured", "is_published")

    search_fields = (
        "title", "title_fa", "description", "description_fa",
        "project__title", "project__title_fa",
    )

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("English Content", {"fields": ("title", "description")}),
        ("Persian Content", {"fields": ("title_fa", "description_fa")}),
        ("Video and Project", {"fields": ("video", "project")}),
        ("Shared Information", {
            "fields": (
                "category", "is_featured",
                "is_published", "display_order",
            ),
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    ordering = ("display_order", "-created_at")
    list_per_page = 25


# =========================================================
# CERTIFICATION ADMIN
# =========================================================

@admin.register(Certification)
class CertificationAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "title", "title_fa", "organization", "organization_fa",
        "platform", "issued_date", "is_published",
        "translation_status_display",
    )

    list_filter = ("is_published", "issued_date", "platform")

    search_fields = (
        "title", "title_fa", "organization", "organization_fa",
        "platform", "platform_fa", "description", "description_fa",
    )

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("English Content", {
            "fields": ("title", "organization", "platform", "description"),
        }),
        ("Persian Content", {
            "fields": (
                "title_fa", "organization_fa",
                "platform_fa", "description_fa",
            ),
        }),
        ("Certificate Files and Verification", {
            "fields": (
                "issued_date", "gallery_image", "pdf", "verification_url",
            ),
        }),
        ("Publishing", {"fields": ("is_published", "display_order")}),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )

    ordering = ("display_order", "-issued_date")
    list_per_page = 25


# =========================================================
# HOMEPAGE CONTENT ADMIN
# =========================================================

@admin.register(HomePageContent)
class HomePageContentAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = ("__str__", "translation_status_display")

    fieldsets = (
        ("English SEO", {
            "fields": ("seo_title", "seo_description", "og_title", "og_description"),
        }),
        ("Persian SEO", {
            "fields": (
                "seo_title_fa", "seo_description_fa",
                "og_title_fa", "og_description_fa",
            ),
        }),
        ("English Skills Section", {
            "fields": ("skills_heading", "skills_subheading"),
        }),
        ("Persian Skills Section", {
            "fields": ("skills_heading_fa", "skills_subheading_fa"),
        }),
        ("English Featured Projects Section", {
            "fields": ("projects_heading", "projects_subheading"),
        }),
        ("Persian Featured Projects Section", {
            "fields": ("projects_heading_fa", "projects_subheading_fa"),
        }),
        ("English Call to Action", {
            "fields": (
                "cta_heading", "cta_description",
                "cta_button_text", "cta_secondary_button_text",
            ),
        }),
        ("Persian Call to Action", {
            "fields": (
                "cta_heading_fa", "cta_description_fa",
                "cta_button_text_fa", "cta_secondary_button_text_fa",
            ),
        }),
        ("Button Links", {
            "fields": (
                "cta_button_url", "cta_secondary_button_url",
            ),
        }),
        ("Timestamps", {
            "fields": ("updated_at",),
            "classes": ("collapse",),
        }),
    )

    readonly_fields = ("updated_at",)

    def has_add_permission(self, request):
        return not HomePageContent.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


# =========================================================
# HOMEPAGE SLIDES ADMIN
# =========================================================

@admin.register(HomeSlide)
class HomeSlideAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "title", "title_fa", "display_order",
        "is_published", "translation_status_display",
    )

    list_filter = ("is_published",)
    search_fields = ("title", "title_fa", "description", "description_fa")

    fieldsets = (
        ("English Content", {
            "fields": (
                "eyebrow", "title", "subtitle", "description",
                "button_primary_text", "button_secondary_text",
            ),
        }),
        ("Persian Content", {
            "fields": (
                "eyebrow_fa", "title_fa", "subtitle_fa", "description_fa",
                "button_primary_text_fa", "button_secondary_text_fa",
            ),
        }),
        ("Image and Links", {
            "fields": (
                "image", "button_primary_url", "button_secondary_url",
            ),
        }),
        ("Publishing and Order", {
            "fields": ("display_order", "is_published"),
        }),
    )

    ordering = ("display_order", "id")
    list_editable = ("display_order", "is_published")
    list_per_page = 25


# =========================================================
# HOMEPAGE SKILLS ADMIN
# =========================================================

@admin.register(HomeSkill)
class HomeSkillAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "title", "title_fa", "icon",
        "display_order", "is_published",
        "translation_status_display",
    )

    list_filter = ("is_published",)
    search_fields = ("title", "title_fa", "description", "description_fa")

    fieldsets = (
        ("English Content", {
            "fields": ("title", "description", "technologies"),
        }),
        ("Persian Content", {
            "fields": ("title_fa", "description_fa", "technologies_fa"),
        }),
        ("Design and Publishing", {
            "fields": ("icon", "display_order", "is_published"),
        }),
    )

    ordering = ("display_order", "id")
    list_editable = ("display_order", "is_published")
    list_per_page = 25


# =========================================================
# HOMEPAGE FEATURED PROJECTS ADMIN
# =========================================================

@admin.register(HomeFeaturedProject)
class HomeFeaturedProjectAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "title", "title_fa", "category", "display_order",
        "is_published", "translation_status_display",
    )

    list_filter = ("is_published",)
    search_fields = (
        "title", "title_fa", "category", "category_fa",
        "description", "description_fa",
    )

    fieldsets = (
        ("English Content", {
            "fields": ("category", "title", "description", "technologies", "button_text"),
        }),
        ("Persian Content", {
            "fields": (
                "category_fa", "title_fa", "description_fa",
                "technologies_fa", "button_text_fa",
            ),
        }),
        ("Image and Link", {
            "fields": ("image", "project_url"),
        }),
        ("Publishing and Order", {
            "fields": ("display_order", "is_published"),
        }),
    )

    ordering = ("display_order", "id")
    list_editable = ("display_order", "is_published")
    list_per_page = 25



# =========================================================
# RESUME PROFILE ADMIN
# =========================================================

@admin.register(ResumeProfile)
class ResumeProfileAdmin(AboutSingletonAdmin):

    fieldsets = (
        ("English Content", {
            "fields": (
                "professional_title",
                "professional_subtitle",
                "professional_summary",
            ),
        }),
        ("Persian Content", {
            "fields": (
                "professional_title_fa",
                "professional_subtitle_fa",
                "professional_summary_fa",
            ),
        }),
        ("Resume PDF Files", {
            "fields": (
                "resume_pdf",
                "resume_pdf_fa",
            ),
        }),
    )


# =========================================================
# EDUCATION ADMIN
# =========================================================

@admin.register(Education)
class EducationAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "degree",
        "degree_fa",
        "institution",
        "display_order",
        "is_published",
        "translation_status_display",
    )

    list_filter = ("is_published",)
    search_fields = (
        "degree",
        "degree_fa",
        "institution",
        "institution_fa",
        "field_of_study",
        "field_of_study_fa",
    )

    fieldsets = (
        ("English Content", {
            "fields": (
                "degree",
                "field_of_study",
                "institution",
                "location",
                "description",
            ),
        }),
        ("Persian Content", {
            "fields": (
                "degree_fa",
                "field_of_study_fa",
                "institution_fa",
                "location_fa",
                "description_fa",
            ),
        }),
        ("Education Period", {
            "fields": ("start_date", "end_date"),
        }),
        ("Publishing and Order", {
            "fields": ("is_published", "display_order"),
        }),
    )

    ordering = ("display_order", "-end_date", "-start_date")
    list_editable = ("display_order", "is_published")
    list_per_page = 25


# =========================================================
# WORK EXPERIENCE ADMIN
# =========================================================

@admin.register(WorkExperience)
class WorkExperienceAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "job_title",
        "job_title_fa",
        "organization",
        "employment_type",
        "start_date",
        "is_current",
        "is_published",
        "translation_status_display",
    )

    list_filter = (
        "employment_type",
        "is_current",
        "is_published",
    )

    search_fields = (
        "job_title",
        "job_title_fa",
        "organization",
        "organization_fa",
        "description",
        "description_fa",
    )

    fieldsets = (
        ("English Content", {
            "fields": (
                "job_title",
                "organization",
                "location",
                "description",
            ),
        }),
        ("Persian Content", {
            "fields": (
                "job_title_fa",
                "organization_fa",
                "location_fa",
                "description_fa",
            ),
        }),
        ("Employment Information", {
            "fields": (
                "employment_type",
                "start_date",
                "end_date",
                "is_current",
            ),
        }),
        ("Publishing and Order", {
            "fields": ("is_published", "display_order"),
        }),
    )

    ordering = ("display_order", "-start_date")
    list_editable = ("is_current", "is_published")
    list_per_page = 25


# =========================================================
# SKILL INLINE
# =========================================================

class SkillInline(admin.TabularInline):

    model = Skill
    extra = 1
    fields = (
        "name",
        "name_fa",
        "proficiency",
        "icon",
        "display_order",
        "is_published",
    )


# =========================================================
# SKILL CATEGORY ADMIN
# =========================================================

@admin.register(SkillCategory)
class SkillCategoryAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "name",
        "name_fa",
        "icon",
        "display_order",
        "is_published",
        "translation_status_display",
    )

    list_filter = ("is_published",)

    search_fields = (
        "name",
        "name_fa",
        "description",
        "description_fa",
    )

    fieldsets = (
        ("English Content", {
            "fields": ("name", "description"),
        }),
        ("Persian Content", {
            "fields": ("name_fa", "description_fa"),
        }),
        ("Design and Publishing", {
            "fields": ("icon", "display_order", "is_published"),
        }),
    )

    inlines = (SkillInline,)

    ordering = ("display_order", "id")
    list_editable = ("display_order", "is_published")
    list_per_page = 25


# =========================================================
# SKILL ADMIN
# =========================================================

@admin.register(Skill)
class SkillAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "name",
        "name_fa",
        "category",
        "proficiency",
        "display_order",
        "is_published",
        "translation_status_display",
    )

    list_filter = ("category", "is_published")

    search_fields = (
        "name",
        "name_fa",
        "category__name",
        "category__name_fa",
    )

    autocomplete_fields = ("category",)

    fieldsets = (
        ("Category", {
            "fields": ("category",),
        }),
        ("English Content", {
            "fields": ("name", "description"),
        }),
        ("Persian Content", {
            "fields": ("name_fa", "description_fa"),
        }),
        ("Skill Information", {
            "fields": ("proficiency", "icon"),
        }),
        ("Publishing and Order", {
            "fields": ("is_published", "display_order"),
        }),
    )

    ordering = ("category__display_order", "display_order", "id")
    list_per_page = 25


# =========================================================
# ACHIEVEMENT ADMIN
# =========================================================

@admin.register(Achievement)
class AchievementAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "title",
        "title_fa",
        "value",
        "display_order",
        "is_published",
        "translation_status_display",
    )

    list_filter = ("is_published",)

    search_fields = (
        "title",
        "title_fa",
        "description",
        "description_fa",
        "value",
    )

    fieldsets = (
        ("English Content", {
            "fields": ("title", "description"),
        }),
        ("Persian Content", {
            "fields": ("title_fa", "description_fa"),
        }),
        ("Achievement Information", {
            "fields": ("value", "icon"),
        }),
        ("Publishing and Order", {
            "fields": ("is_published", "display_order"),
        }),
    )

    ordering = ("display_order", "id")
    list_editable = ("display_order", "is_published")
    list_per_page = 25


# =========================================================
# LANGUAGE PROFICIENCY ADMIN
# =========================================================

@admin.register(LanguageProficiency)
class LanguageProficiencyAdmin(BilingualAdminMixin, admin.ModelAdmin):

    list_display = (
        "language",
        "language_fa",
        "level",
        "level_fa",
        "display_order",
        "is_published",
        "translation_status_display",
    )

    list_filter = ("is_published",)

    search_fields = (
        "language",
        "language_fa",
        "level",
        "level_fa",
    )

    fieldsets = (
        ("English Content", {
            "fields": ("language", "level", "description"),
        }),
        ("Persian Content", {
            "fields": ("language_fa", "level_fa", "description_fa"),
        }),
        ("Publishing and Order", {
            "fields": ("is_published", "display_order"),
        }),
    )

    ordering = ("display_order", "id")
    list_editable = ("display_order", "is_published")
    list_per_page = 25



# =========================================================
# CONTACT PAGE ADMIN
# =========================================================

@admin.register(ContactProfile)
class ContactProfileAdmin(BilingualAdminMixin, admin.ModelAdmin):
    list_display = (
        "id",
        "hero_title",
        "contact_email",
        "translation_status_display",
    )
    search_fields = (
        "hero_title",
        "hero_title_fa",
        "contact_email",
    )


@admin.register(SocialLink)
class SocialLinkAdmin(BilingualAdminMixin, admin.ModelAdmin):
    list_display = (
        "platform",
        "platform_fa",
        "url",
        "display_order",
        "is_published",
        "translation_status_display",
    )
    list_filter = ("is_published",)
    search_fields = (
        "platform",
        "platform_fa",
        "description",
        "description_fa",
    )
    list_editable = ("display_order", "is_published")
    ordering = ("display_order",)


@admin.register(ContactProcess)
class ContactProcessAdmin(BilingualAdminMixin, admin.ModelAdmin):
    list_display = (
        "step_number",
        "title",
        "title_fa",
        "display_order",
        "is_published",
        "translation_status_display",
    )
    list_filter = ("is_published",)
    search_fields = (
        "title",
        "title_fa",
        "description",
        "description_fa",
    )
    list_editable = ("display_order", "is_published")
    ordering = ("display_order",)


@admin.register(ContactAvailability)
class ContactAvailabilityAdmin(BilingualAdminMixin, admin.ModelAdmin):
    list_display = (
        "title",
        "title_fa",
        "is_available",
        "display_order",
        "is_published",
        "translation_status_display",
    )
    list_filter = ("is_available", "is_published")
    search_fields = (
        "title",
        "title_fa",
        "description",
        "description_fa",
    )
    list_editable = ("is_available", "display_order", "is_published")
    ordering = ("display_order",)


@admin.register(ContactFAQ)
class ContactFAQAdmin(BilingualAdminMixin, admin.ModelAdmin):
    list_display = (
        "question",
        "question_fa",
        "display_order",
        "is_published",
        "translation_status_display",
    )
    list_filter = ("is_published",)
    search_fields = (
        "question",
        "question_fa",
        "answer",
        "answer_fa",
    )
    list_editable = ("display_order", "is_published")
    ordering = ("display_order",)
