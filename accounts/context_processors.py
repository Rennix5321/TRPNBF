def navigation(request):
    return {
        "can_view_authors": request.user.has_perm("web_incidents.view_authors")
    }
