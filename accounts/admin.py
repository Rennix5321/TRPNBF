from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model

from .models import User


class AccountAdmin(UserAdmin):
    extra = (("Профиль", {"fields": ("display_name",)}),)
    fieldsets = UserAdmin.fieldsets + extra
    add_fieldsets = UserAdmin.add_fieldsets + extra
    list_display = (
        "username",
        "display_name",
        "email",
        "is_staff",
        "is_active",
    )
    search_fields = ("username", "display_name", "email")


if get_user_model() is User:
    admin.site.register(User, AccountAdmin)
