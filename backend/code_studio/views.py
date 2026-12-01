from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from accounts.access import (
    CODE_STUDIO,
    application_access_required,
)


@application_access_required(CODE_STUDIO)
def studio_view(request):
    return render(
        request,
        "code_studio/studio.html",
    )