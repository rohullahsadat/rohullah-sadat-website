
from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils.translation import override

from .models import Project, Book, Article


SUPPORTED_LANGUAGES = ("fa", "en")


class BilingualSitemapMixin:
    """
    Generate URLs for both supported languages.
    """

    languages = SUPPORTED_LANGUAGES

    def get_language_url(self, language, view_name, kwargs=None):

        with override(language):
            return reverse(
                view_name,
                kwargs=kwargs or {},
            )


# =========================================================
# STATIC PAGES
# =========================================================

class StaticViewSitemap(BilingualSitemapMixin, Sitemap):

    priority = 0.8
    changefreq = "monthly"

    def items(self):
        return [
            "home",
            "about",
            "projects",
            "books",
            "articles",
            "gallery",
            "resume",
            "contact",
        ]

    def location(self, item):
        return self.get_language_url(
            self.current_language,
            item,
        )

    def get_urls(
        self,
        page=1,
        site=None,
        protocol=None,
        domain=None,
        **kwargs,
    ):
        urls = []

        for language in self.languages:

            self.current_language = language

            urls.extend(
                super().get_urls(
                    page=page,
                    site=site,
                    protocol=protocol,
                    domain=domain,
                    **kwargs,
                )
            )

        return urls


# =========================================================
# PROJECTS
# =========================================================

class ProjectSitemap(BilingualSitemapMixin, Sitemap):

    priority = 0.8
    changefreq = "monthly"

    def items(self):
        return Project.objects.filter(
            is_published=True
        ).order_by("id")

    def location(self, obj):
        return self.get_language_url(
            self.current_language,
            "project_details",
            {
                "project_id": obj.id,
            },
        )

    def get_urls(
        self,
        page=1,
        site=None,
        protocol=None,
        domain=None,
        **kwargs,
    ):
        urls = []

        for language in self.languages:

            self.current_language = language

            urls.extend(
                super().get_urls(
                    page=page,
                    site=site,
                    protocol=protocol,
                    domain=domain,
                    **kwargs,
                )
            )

        return urls


# =========================================================
# BOOKS
# =========================================================

class BookSitemap(BilingualSitemapMixin, Sitemap):

    priority = 0.7
    changefreq = "monthly"

    def items(self):
        return Book.objects.filter(
            is_published=True
        ).order_by("id")

    def location(self, obj):
        return self.get_language_url(
            self.current_language,
            "book_reader",
            {
                "book_id": obj.id,
            },
        )

    def get_urls(
        self,
        page=1,
        site=None,
        protocol=None,
        domain=None,
        **kwargs,
    ):
        urls = []

        for language in self.languages:

            self.current_language = language

            urls.extend(
                super().get_urls(
                    page=page,
                    site=site,
                    protocol=protocol,
                    domain=domain,
                    **kwargs,
                )
            )

        return urls


# =========================================================
# ARTICLES
# =========================================================

class ArticleSitemap(BilingualSitemapMixin, Sitemap):

    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return Article.objects.filter(
            is_published=True
        ).order_by("id")

    def location(self, obj):

        if self.current_language == "fa":

            slug = obj.slug_fa

            if not slug:
                return None

        else:

            slug = obj.slug

            if not slug:
                return None

        return self.get_language_url(
            self.current_language,
            "article_details",
            {
                "slug": slug,
            },
        )

    def get_urls(
        self,
        page=1,
        site=None,
        protocol=None,
        domain=None,
        **kwargs,
    ):
        urls = []

        for language in self.languages:

            self.current_language = language

            urls.extend(
                super().get_urls(
                    page=page,
                    site=site,
                    protocol=protocol,
                    domain=domain,
                    **kwargs,
                )
            )

        return urls
