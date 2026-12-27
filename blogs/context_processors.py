from .site_profile import SITE_PROFILE


def site_profile(request):
    """Expose the editable author introduction to every template."""
    return {"site_profile": SITE_PROFILE}
