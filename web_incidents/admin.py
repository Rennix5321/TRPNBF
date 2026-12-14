from django.contrib import admin

from .models import Executor, Incident, IncidentUser


class IncidentInline(admin.TabularInline):
    model = Incident
    fields = ("title", "priority", "status", "scheduled_for")
    extra = 0
    show_change_link = True

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(IncidentUser, Executor)
class PersonAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    ordering = ("name",)
    search_fields = ("name",)
    list_filter = ("incidents__status",)
    inlines = [IncidentInline]


@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "title",
        "status",
        "priority",
        "urgent",
        "user",
        "executor",
        "scheduled_for",
    )
    list_filter = ("status", "priority", "scheduled_for")
    search_fields = ("title", "description", "user__name", "executor__name")
    list_select_related = ("user", "executor")
    ordering = ("-created_at", "-pk")
    autocomplete_fields = ("user", "executor")
    readonly_fields = ("urgent",)
