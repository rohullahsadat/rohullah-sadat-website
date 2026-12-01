
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from accounts.models import ApplicationAccess


def user_has_application_access(user, application):
    if not user.is_authenticated or not user.is_active:
        return False

    now = timezone.now()

    return ApplicationAccess.objects.filter(
        user=user,
        application=application,
        is_active=True,
        starts_at__lte=now,
    ).filter(
        Q(expires_at__isnull=True) |
        Q(expires_at__gt=now)
    ).exists()


def application_access_required(application):
    def decorator(view_func):

        @wraps(view_func)
        def wrapper(request, *args, **kwargs):

            if not request.user.is_authenticated:
                return redirect_to_login(
                    request.get_full_path()
                )

            if not request.user.is_active:
                return HttpResponseForbidden(
                    _("Your account is inactive.")
                )

            if not user_has_application_access(
                request.user,
                application,
            ):
                return HttpResponseForbidden(
                    _("You do not have active access to this application.")
                )

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
