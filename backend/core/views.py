
from base64 import b64encode

import resend

from django.conf import settings

from django.contrib import messages
from django.db.models import Q, Prefetch, Exists, OuterRef
from django.shortcuts import render, get_object_or_404
from django.utils.translation import gettext as _
from django.http import FileResponse, Http404
from django.utils.translation import get_language

from accounts.models import SavedItem

from .models import (
    Project,
    ProjectDetail,
    AboutProfile,
    Book,
    Article,
    GalleryImage,
    GalleryVideo,
    Certification,
    HomePageContent,
    HomeSlide,
    HomeSkill,
    HomeFeaturedProject,
    AboutFact,
    AboutJourney,
    AboutFuture,
    AboutCTA,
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

from .forms import ContactForm
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import FileResponse
import traceback

import logging

logger = logging.getLogger(__name__)


# =========================================================
# LANGUAGE HELPERS
# =========================================================

def get_current_language(request):
    """
    Return the active language code.
    """
    language = getattr(request, "LANGUAGE_CODE", None) or "en"
    return language.split("-")[0].lower()


def get_localized_value(instance, field_name, language):
    """
    Return localized content.

    Persian:
        Use field_name_fa when available.
        Otherwise, fall back to the English field.

    English:
        Always use the original English field.
    """

    if instance is None:
        return ""

    english_value = getattr(instance, field_name, "") or ""

    language = (language or "en").split("-")[0].lower()

    if language == "fa":
        persian_value = getattr(
            instance,
            f"{field_name}_fa",
            ""
        ) or ""

        return persian_value or english_value

    return english_value


def prepare_localized(instance, language, fields):
    """
    Attach localized values using display_<field> attributes.
    """

    if instance is None:
        return None

    for field_name in fields:
        value = get_localized_value(
            instance,
            field_name,
            language
        )

        setattr(
            instance,
            f"display_{field_name}",
            value
        )

    return instance


def prepare_localized_many(queryset, language, fields):
    """
    Attach localized values to every object in a queryset.
    """

    for instance in queryset:
        prepare_localized(
            instance,
            language,
            fields
        )

    return queryset


# =========================================================
# HOME
# =========================================================

# =========================================================
# HOME
# =========================================================

def home(request):

    language = get_current_language(request)

    # Homepage general content
    homepage_content = HomePageContent.objects.first()

    if homepage_content:
        prepare_localized(
            homepage_content,
            language,
            [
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
            ]
        )

    # Hero slides
    home_slides = HomeSlide.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "id"
    )

    prepare_localized_many(
        home_slides,
        language,
        [
            "eyebrow",
            "title",
            "subtitle",
            "description",
            "button_primary_text",
            "button_secondary_text",
        ]
    )

    # Homepage skills
    home_skills = HomeSkill.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "id"
    )

    prepare_localized_many(
        home_skills,
        language,
        [
            "title",
            "description",
            "technologies",
        ]
    )

    for skill in home_skills:
        skill.display_technology_list = [
            item.strip()
            for item in (skill.display_technologies or "").split(",")
            if item.strip()
        ]

    # Homepage featured projects
    home_featured_projects = HomeFeaturedProject.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "id"
    )

    prepare_localized_many(
        home_featured_projects,
        language,
        [
            "category",
            "title",
            "description",
            "technologies",
            "button_text",
        ]
    )

    for project in home_featured_projects:
        project.display_technology_list = [
            item.strip()
            for item in (project.display_technologies or "").split(",")
            if item.strip()
        ]

    context = {
        "homepage_content": homepage_content,
        "home_slides": home_slides,
        "home_skills": home_skills,
        "home_featured_projects": home_featured_projects,
    }

    return render(
        request,
        "site/index.html",
        context
    )


# =========================================================
# ABOUT
# =========================================================

def _about_page(request):
    language = get_current_language(request)

    # About Profile
    about_profile = AboutProfile.objects.first()

    if about_profile:
        prepare_localized(
            about_profile,
            language,
            [
                "name",
                "professional_title",
                "introduction",
                "mission",
                "vision",
                "values",
            ]
        )

    # About Quick Facts
    about_facts = AboutFact.objects.filter(
        is_published=True
    ).order_by("display_order")

    prepare_localized_many(
        about_facts,
        language,
        ["label", "value"]
    )

    # About Journey / Timeline
    about_journeys = AboutJourney.objects.filter(
        is_published=True
    ).order_by("display_order")

    prepare_localized_many(
        about_journeys,
        language,
        ["label", "title", "description"]
    )

    # About Future Vision
    about_future = AboutFuture.objects.first()

    if about_future:
        prepare_localized(
            about_future,
            language,
            [
                "eyebrow",
                "heading",
                "heading_highlight",
                "description",
                "signature",
            ]
        )

    # About Call To Action
    about_cta = AboutCTA.objects.first()

    if about_cta:
        prepare_localized(
            about_cta,
            language,
            [
                "eyebrow",
                "heading",
                "heading_highlight",
                "description",
                "primary_button_text",
                "secondary_button_text",
            ]
        )

    return render(
        request,
        "site/about.html",
        {
            "about_profile": about_profile,
            "about_facts": about_facts,
            "about_journeys": about_journeys,
            "about_future": about_future,
            "about_cta": about_cta,
        }
    )



def about(request):
    try:
        return _about_page(request)

    except Exception:
        logger.exception(
            "ABOUT_PAGE_ERROR | path=%s | language=%s",
            request.path,
            get_current_language(request)
        )
        raise
# =========================================================
# BOOKS
# =========================================================

def books(request):

    language = get_current_language(request)

    published_books = Book.objects.filter(
        is_published=True,
        status="published"
    ).order_by(
        "display_order",
        "-created_at"
    )

    reading_books = Book.objects.filter(
        is_published=True,
        status="reading"
    ).order_by(
        "display_order",
        "-created_at"
    )

    planned_books = Book.objects.filter(
        is_published=True,
        status="planned"
    ).order_by(
        "display_order",
        "-created_at"
    )

    coming_soon_books = Book.objects.filter(
        is_published=True,
        status="coming_soon"
    ).order_by(
        "display_order",
        "-created_at"
    )

    favorite_books = Book.objects.filter(
        is_published=True,
        is_favorite=True
    ).order_by(
        "display_order",
        "-created_at"
    )
    
    if request.user.is_authenticated:

        published_books = published_books.annotate(
            is_saved=Exists(
                SavedItem.objects.filter(
                    user=request.user,
                    book_id=OuterRef("pk"),
                )
            )
        )

        reading_books = reading_books.annotate(
            is_saved=Exists(
                SavedItem.objects.filter(
                    user=request.user,
                    book_id=OuterRef("pk"),
                )
            )
        )

        favorite_books = favorite_books.annotate(
            is_saved=Exists(
                SavedItem.objects.filter(
                    user=request.user,
                    book_id=OuterRef("pk"),
                )
            )
        )

    book_fields = [
        "title",
        "author",
        "description",
    ]

    book_collections = [
        published_books,
        reading_books,
        planned_books,
        coming_soon_books,
        favorite_books,
    ]

    for collection in book_collections:

        prepare_localized_many(
            collection,
            language,
            book_fields
        )

        # Use the Persian PDF when available.
        # Otherwise, use the English PDF.
        for book in collection:

            if language == "fa" and book.pdf_file_fa:
                book.display_pdf_file = book.pdf_file_fa
            else:
                book.display_pdf_file = book.pdf_file

    context = {
        "published_books": published_books,
        "reading_books": reading_books,
        "planned_books": planned_books,
        "coming_soon_books": coming_soon_books,
        "favorite_books": favorite_books,

        "published_count": published_books.count(),
        "reading_count": reading_books.count(),
        "planned_count": planned_books.count(),
        "coming_soon_count": coming_soon_books.count(),
        "favorite_count": favorite_books.count(),
    }

    return render(
        request,
        "site/books.html",
        context
    )



# =========================================================
# BOOK READER
# =========================================================

def book_reader(request, book_id):

    language = get_current_language(request)

    book = get_object_or_404(
        Book,
        id=book_id,
        is_published=True
    )

    prepare_localized(
        book,
        language,
        [
            "title",
            "author",
            "description",
        ]
    )

    # Persian PDF with English fallback.
    if language == "fa" and book.pdf_file_fa:
        book.display_pdf_file = book.pdf_file_fa
    else:
        book.display_pdf_file = book.pdf_file

    # Get additional book details.
    try:
        book_detail = book.detail
    except BookDetail.DoesNotExist:
        book_detail = None

    # Prepare bilingual detail fields.
    if book_detail:
        prepare_localized(
            book_detail,
            language,
            [
                "introduction",
                "table_of_contents",
                "key_lessons",
                "about_author",
            ]
        )

    return render(
        request,
        "site/book_reader.html",
        {
            "book": book,
            "book_detail": book_detail,
        }
    )


# =========================================================
# BOOK DOWNLOAD
# =========================================================

def download_book(request, book_id):

    book = get_object_or_404(
        Book,
        id=book_id,
        is_published=True,
    )

    # Check download availability
    if not book.download_enabled:
        messages.warning(
            request,
            _("Downloading this book is currently disabled.")
        )
        return redirect("book_reader", book_id=book.id)

    # Check user authentication
    if not request.user.is_authenticated:
        messages.warning(
            request,
            _("Please log in or create an account to download this book.")
        )
        return redirect("book_reader", book_id=book.id)

    # Check paid access
    if book.access_type == "paid":
        messages.warning(
            request,
            _("This book requires payment before downloading.")
        )
        return redirect("book_reader", book_id=book.id)

    # Check download limit
    if book.max_downloads > 0:

        download_count = BookDownload.objects.filter(
            user=request.user,
            book=book,
        ).count()

        if download_count >= book.max_downloads:
            messages.warning(
                request,
                _("You have reached the download limit for this book.")
            )
            return redirect("book_reader", book_id=book.id)

    # Select PDF according to language
    language = get_current_language(request)

    if language == "fa" and book.pdf_file_fa:
        pdf_file = book.pdf_file_fa
    else:
        pdf_file = book.pdf_file

    if not pdf_file:
        messages.error(
            request,
            _("PDF file is not available.")
        )
        return redirect("book_reader", book_id=book.id)

    # Record download
    BookDownload.objects.create(
        user=request.user,
        book=book,
    )

    return FileResponse(
        pdf_file.open("rb"),
        as_attachment=True,
        filename=pdf_file.name.split("/")[-1],
    )
#
# =========================================================
# ARTICLES
# =========================================================

def articles(request):

    language = get_current_language(request)

    article_queryset = Article.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "-published_at",
        "-created_at"
    )

    if request.user.is_authenticated:
        article_queryset = article_queryset.annotate(
            is_saved=Exists(
                SavedItem.objects.filter(
                    user=request.user,
                    article_id=OuterRef("pk"),
                )
            )
        )


    article_fields = [
        "title",
        "author",
        "excerpt",
        "content",
    ]

    prepare_localized_many(
        article_queryset,
        language,
        article_fields
    )

    featured_articles = [
        article
        for article in article_queryset
        if article.is_featured
    ]

    for article in article_queryset:

        if language == "fa" and article.slug_fa:
            article.display_slug = article.slug_fa
        else:
            article.display_slug = article.slug

    return render(
        request,
        "site/articles.html",
        {
            "articles": article_queryset,
            "featured_articles": featured_articles,
            "LANGUAGE_CODE": language,
        }
    )


# =========================================================
# ARTICLE DETAILS
# =========================================================

def article_details(request, slug):

    language = get_current_language(request)

    if language == "fa":

        article = get_object_or_404(
            Article.objects.filter(
                Q(slug_fa=slug) | Q(slug=slug)
            ),
            is_published=True
        )

    else:

        article = get_object_or_404(
            Article,
            slug=slug,
            is_published=True
        )

    prepare_localized(
        article,
        language,
        [
            "title",
            "author",
            "excerpt",
            "content",
        ]
    )

    article.display_slug = (
        article.slug_fa
        if language == "fa" and article.slug_fa
        else article.slug
    )

    return render(
        request,
        "site/article_details.html",
        {
            "article": article,
            "LANGUAGE_CODE": language,
        }
    )

# =========================================================
# GALLERY
# =========================================================

def gallery(request):

    language = get_current_language(request)

    gallery_images = GalleryImage.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "-created_at"
    )

    gallery_videos = GalleryVideo.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "-created_at"
    )

    prepare_localized_many(
        gallery_images,
        language,
        [
            "title",
            "description",
        ]
    )

    prepare_localized_many(
        gallery_videos,
        language,
        [
            "title",
            "description",
        ]
    )

    return render(
        request,
        "site/gallery.html",
        {
            "gallery_images": gallery_images,
            "gallery_videos": gallery_videos,
            "LANGUAGE_CODE": language,
        }
    )


# =========================================================
# RESUME / CERTIFICATIONS
# =========================================================

def resume(request):

    language = get_current_language(request)

    # -----------------------------------------------------
    # Resume Profile
    # -----------------------------------------------------

    resume_profile = ResumeProfile.objects.filter(
        pk=1
    ).first()

    prepare_localized(
        resume_profile,
        language,
        [
            "professional_title",
            "professional_subtitle",
            "professional_summary",
        ]
    )

    # -----------------------------------------------------
    # Education
    # -----------------------------------------------------

    education_list = Education.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "-end_date",
        "-start_date",
    )

    prepare_localized_many(
        education_list,
        language,
        [
            "degree",
            "field_of_study",
            "institution",
            "location",
            "description",
        ]
    )

    # -----------------------------------------------------
    # Work Experience
    # -----------------------------------------------------

    work_experiences = WorkExperience.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "-start_date",
    )

    prepare_localized_many(
        work_experiences,
        language,
        [
            "job_title",
            "organization",
            "location",
            "description",
        ]
    )

    # -----------------------------------------------------
    # Skills and Categories
    # -----------------------------------------------------

    skill_categories = SkillCategory.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "id",
    ).prefetch_related(
        Prefetch(
            "skills",
            queryset=Skill.objects.filter(
                is_published=True
            ).order_by(
                "display_order",
                "id",
            ),
        )
    )

    for category in skill_categories:

        prepare_localized(
            category,
            language,
            [
                "name",
                "description",
            ]
        )

        prepare_localized_many(
            category.skills.all(),
            language,
            [
                "name",
                "description",
            ]
        )

    # -----------------------------------------------------
    # Achievements
    # -----------------------------------------------------

    achievements = Achievement.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "id",
    )

    prepare_localized_many(
        achievements,
        language,
        [
            "title",
            "description",
        ]
    )

    # -----------------------------------------------------
    # Language Proficiency
    # -----------------------------------------------------

    languages = LanguageProficiency.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "id",
    )

    prepare_localized_many(
        languages,
        language,
        [
            "language",
            "level",
            "description",
        ]
    )

    # -----------------------------------------------------
    # Certifications
    # -----------------------------------------------------

    certifications = Certification.objects.filter(
        is_published=True
    ).order_by(
        "display_order",
        "-issued_date",
    )

    prepare_localized_many(
        certifications,
        language,
        [
            "title",
            "organization",
            "platform",
            "description",
        ]
    )
    
    
    # Resume Books
    resume_books = Book.objects.filter(
        is_published=True,
        is_favorite=True,
    ).order_by(
        "display_order",
        "id",
    )

    prepare_localized_many(
        resume_books,
        language,
        [
            "title",
            "author",
        ]
    )


    # -----------------------------------------------------
    # Render Resume
    # -----------------------------------------------------

    return render(
        request,
        "site/resume.html",
        {
            "resume_profile": resume_profile,
            "education_list": education_list,
            "work_experiences": work_experiences,
            "skill_categories": skill_categories,
            "achievements": achievements,
            "languages": languages,
            "certifications": certifications,
            "resume_books": resume_books,
        }
    )
# =========================================================
# DOWNLOAD RESUME
# =========================================================

def download_resume(request):

    language = get_current_language(request)

    resume_profile = ResumeProfile.objects.filter(
        pk=1
    ).first()

    if not resume_profile:
        raise Http404("Resume profile not found.")

    # Select the requested language first.
    if language == "fa":
        resume_file = resume_profile.resume_pdf_fa
        filename = "Rohullah-Sadat-Resume-FA.pdf"

        # Fallback to English if Persian PDF is unavailable.
        if not resume_file:
            resume_file = resume_profile.resume_pdf
            filename = "Rohullah-Sadat-Resume-EN.pdf"

    else:
        resume_file = resume_profile.resume_pdf
        filename = "Rohullah-Sadat-Resume-EN.pdf"

        # Fallback to Persian if English PDF is unavailable.
        if not resume_file:
            resume_file = resume_profile.resume_pdf_fa
            filename = "Rohullah-Sadat-Resume-FA.pdf"

    # No PDF available in either language.
    if not resume_file:
        raise Http404("No resume PDF is available.")

    try:
        resume_file.open("rb")
    except (FileNotFoundError, OSError, ValueError):
        raise Http404("Resume PDF file not found.")

    return FileResponse(
        resume_file,
        as_attachment=True,
        filename=filename,
        content_type="application/pdf",
    )
# 
# =========================================================
# CONTACT
# =========================================================

def contact(request):

    # -----------------------------------------------------
    # LANGUAGE
    # -----------------------------------------------------

    language = (get_language() or "en").split("-")[0].lower()

    
# 
# =====================================================
# CONTACT
# =====================================================

# =====================================================
# CONTACT
# =====================================================

def contact(request):

    # -----------------------------------------------------
    # LANGUAGE
    # -----------------------------------------------------

    language = (get_language() or "en").split("-")[0].lower()

    # -----------------------------------------------------
    # CONTACT FORM
    # -----------------------------------------------------

    if request.method == "POST":

        form = ContactForm(request.POST, request.FILES)

        if form.is_valid():

            name = form.cleaned_data["name"]
            email = form.cleaned_data["email"]
            subject = form.cleaned_data["subject"]
            message = form.cleaned_data["message"]
            attachment = form.cleaned_data.get("attachment")

            email_body = f"""
Name: {name}

Email: {email}

Subject: {subject}

Message:
{message}
"""

            # -----------------------------------------------------
            # SEND CONTACT EMAIL
            # -----------------------------------------------------

            try:

                resend.api_key = settings.RESEND_API_KEY

                email_data = {
                    "from": "Rohullah Sadat <contact@rohullahsadat.com>",
                    "to": [settings.CONTACT_EMAIL],
                    "subject": f"Portfolio Contact: {subject}",
                    "text": email_body,
                    "reply_to": email,
                }

                # Optional attachment

                if attachment:

                    file_content = b64encode(
                        attachment.read()
                    ).decode("utf-8")

                    email_data["attachments"] = [
                        {
                            "filename": attachment.name,
                            "content": file_content,
                        }
                    ]

                # Send email

                response = resend.Emails.send(email_data)

            except Exception:

                messages.error(
                    request,
                    _("Failed to send message. Please try again.")
                )

            else:

                messages.success(
                    request,
                    _("Your message has been sent successfully!")
                )

                form = ContactForm()

    else:

        form = ContactForm()

    # -----------------------------------------------------
    # CONTACT PROFILE
    # -----------------------------------------------------

    contact_content = ContactProfile.objects.first()

    if contact_content:

        for field_name in contact_content.TRANSLATION_FIELDS:

            setattr(
                contact_content,
                field_name,
                contact_content.get_localized(
                    field_name,
                    language
                )
            )

        contact_email = (
            contact_content.contact_email
            or settings.CONTACT_EMAIL
        )

    else:

        contact_email = settings.CONTACT_EMAIL

    # -----------------------------------------------------
    # SOCIAL LINKS
    # -----------------------------------------------------

    social_links = SocialLink.objects.filter(
        is_published=True
    )

    for social in social_links:

        for field_name in social.TRANSLATION_FIELDS:

            setattr(
                social,
                field_name,
                social.get_localized(
                    field_name,
                    language
                )
            )

    # -----------------------------------------------------
    # CONTACT PROCESS
    # -----------------------------------------------------

    contact_processes = ContactProcess.objects.filter(
        is_published=True
    )

    for process in contact_processes:

        for field_name in process.TRANSLATION_FIELDS:

            setattr(
                process,
                field_name,
                process.get_localized(
                    field_name,
                    language
                )
            )

    # -----------------------------------------------------
    # CONTACT AVAILABILITY
    # -----------------------------------------------------

    contact_availability = ContactAvailability.objects.filter(
        is_published=True
    )

    for item in contact_availability:

        for field_name in item.TRANSLATION_FIELDS:

            setattr(
                item,
                field_name,
                item.get_localized(
                    field_name,
                    language
                )
            )

    # -----------------------------------------------------
    # CONTACT FAQ
    # -----------------------------------------------------

    contact_faqs = ContactFAQ.objects.filter(
        is_published=True
    )

    for faq in contact_faqs:

        for field_name in faq.TRANSLATION_FIELDS:

            setattr(
                faq,
                field_name,
                faq.get_localized(
                    field_name,
                    language
                )
            )

    # -----------------------------------------------------
    # CONTEXT
    # -----------------------------------------------------

    context = {
        "form": form,
        "contact_content": contact_content,
        "contact_email": contact_email,
        "social_links": social_links,
        "contact_processes": contact_processes,
        "contact_availability": contact_availability,
        "contact_faqs": contact_faqs,
    }

    # -----------------------------------------------------
    # RENDER
    # -----------------------------------------------------

    return render(
        request,
        "site/contact.html",
        context
    )

# =========================================================
# PROJECTS
# =========================================================

def projects(request):

    language = get_current_language(request)

    projects_queryset = Project.objects.filter(
        is_published=True
    ).order_by(
        "-created_at"
    )


    if request.user.is_authenticated:
        projects_queryset = projects_queryset.annotate(
            is_saved=Exists(
                SavedItem.objects.filter(
                    user=request.user,
                    project_id=OuterRef("pk"),
                )
            )
        )

    prepare_localized_many(
        projects_queryset,
        language,
        [
            "title",
            "description",
            "duration",
        ]
    )

    return render(
        request,
        "site/projects.html",
        {
            "projects": projects_queryset,
        }
    )


# =========================================================
# PROJECT DETAILS
# =========================================================

def project_details(request, project_id):

    language = get_current_language(request)

    project = get_object_or_404(
        Project,
        id=project_id,
        is_published=True
    )

    prepare_localized(
        project,
        language,
        [
            "title",
            "description",
            "duration",
        ]
    )

    # Project detail content.
    try:
        project_detail = project.detail
    except ProjectDetail.DoesNotExist:
        project_detail = None

    detail_fields = [
        "overview",
        "role",
        "features",
        "challenges",
        "what_i_learned",
        "future_improvements",
    ]

    if project_detail:

        prepare_localized(
            project_detail,
            language,
            detail_fields
        )

    # Prepare challenges as a list.
    challenges_text = ""

    if project_detail:
        challenges_text = (
            project_detail.display_challenges or ""
        )

    challenges = [
        challenge.strip()
        for challenge in challenges_text.splitlines()
        if challenge.strip()
    ]

    # Related project videos.
    project_videos = project.gallery_videos.filter(
        is_published=True
    ).order_by(
        "display_order",
        "-created_at"
    )

    prepare_localized_many(
        project_videos,
        language,
        [
            "title",
            "description",
        ]
    )

    return render(
        request,
        "site/project_details.html",
        {
            "project": project,
            "project_detail": project_detail,
            "challenges": challenges,
            "project_videos": project_videos,
        }
    )
