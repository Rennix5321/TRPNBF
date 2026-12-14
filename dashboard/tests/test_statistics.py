from django.core.management import call_command
from django.urls import reverse


def test_statistics(client, visit, django_user_model):
    url = reverse("dashboard:sql_statistics")
    response = client.get(url)
    assert response.context["active"] == 1
    assert response.context["by_author"] == []
    call_command("setup_roles")
    analyst = django_user_model.objects.get(username="demo_analyst")
    assert analyst.has_perm("web_incidents.view_authors")
    client.force_login(analyst)
    assert client.get(url).context["by_author"] == [
        {"author_name": "Анна", "total": 1}
    ]
    assert client.get(visit.get_absolute_url()).status_code == 404
