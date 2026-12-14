"""Пространство имён страниц инцидентов."""

from django.urls import path
from . import views

app_name = "web_incidents"
urlpatterns = [
    path("new/", views.IncidentCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", views.IncidentUpdateView.as_view(), name="edit"),
    path("<int:pk>/cancel/", views.cancel, name="cancel"),
    path("json/<int:incident_id>/", views.json_detail, name="json_detail"),
    path("executors/", views.executors, name="executors"),
    path("executors/<slug:slug>/", views.executor_detail, name="executor"),
    path("", views.incident_list, name="incident_list"),
    path("sql/", views.IncidentListView.as_view(), name="sql_list"),
    path(
        "search/",
        views.IncidentListView.as_view(
            template_name="web_incidents/sql_search.html",
            title_page="Поиск инцидентов",
        ),
        name="sql_search",
    ),
    path(
        "<int:incident_id>/",
        views.IncidentDetailView.as_view(),
        name="incident_detail",
    ),
]
