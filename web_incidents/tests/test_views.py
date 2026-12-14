import pytest
from django.test import Client
from django.urls import reverse
from web_incidents.models import Incident, IncidentUser, Status


def route(name, *args):
    return reverse("web_incidents:" + name, args=args)


def test_list(authenticated_client, visit, other):
    second = Incident.objects.create(
        title="Сканер", priority=2, user=visit.user
    )
    Incident.objects.create(
        title="Чужой ПК",
        priority=3,
        user=IncidentUser.objects.create(account=other, name="Игорь"),
    )
    response = authenticated_client.get(
        route("sql_search"), {"sort": "priority", "author": "Игорь"}
    )
    assert [r["id"] for r in response.context["incidents"]] == [
        visit.pk,
        second.pk,
    ]
    assert "Чужой ПК" not in response.content.decode()
    assert "author" not in response.context["form"].fields


def test_detail(authenticated_client, visit):
    response = authenticated_client.get(visit.get_absolute_url())
    assert response.context["incident"] == visit
    assert visit.title in response.content.decode()
    assert (
        authenticated_client.get(route("incident_detail", 999)).status_code
        == 404
    )


@pytest.mark.parametrize(
    "name,args",
    [
        ("sql_list", []),
        ("sql_search", []),
        ("create", []),
        ("incident_detail", [1]),
        ("edit", [1]),
        ("cancel", [1]),
    ],
)
def test_guest(client, name, args):
    url = route(name, *args)
    response = client.get(url)
    assert response.status_code == 302
    assert response.url == reverse("login") + "?next=" + url


def test_not_owner(client, other, visit, visit_data):
    client.force_login(other)
    assert client.get(visit.get_absolute_url()).status_code == 404
    assert client.get(route("edit", visit.pk)).status_code == 404
    assert (
        client.post(
            route("edit", visit.pk), {**visit_data, "title": "Правка"}
        ).status_code
        == 404
    )
    assert client.post(route("cancel", visit.pk)).status_code == 404
    visit.refresh_from_db()
    assert (visit.title, visit.status) == ("Сеть", Status.NEW)


def test_edit(authenticated_client, visit, visit_data, other, owner):
    response = authenticated_client.post(
        route("edit", visit.pk),
        {**visit_data, "title": "Коммутатор", "user": other.pk},
    )
    assert response.url == visit.get_absolute_url()
    visit.refresh_from_db()
    assert visit.title == "Коммутатор"
    assert visit.user.account == owner
    assert Incident.objects.count() == 1


@pytest.mark.parametrize(
    "initial,expected",
    [
        (Status.NEW, Status.CANCELLED),
        (Status.CANCELLED, Status.CANCELLED),
        (Status.CLOSED, Status.CLOSED),
        (Status.RESOLVED, Status.RESOLVED),
    ],
)
def test_cancel(authenticated_client, visit, initial, expected):
    visit.status = initial
    visit.save()
    url = route("cancel", visit.pk)
    assert authenticated_client.get(url).status_code == 405
    visit.refresh_from_db()
    assert visit.status == initial
    assert authenticated_client.post(url).status_code == 302
    visit.refresh_from_db()
    assert visit.status == expected


def test_csrf(visit, owner):
    client = Client(enforce_csrf_checks=True)
    client.force_login(owner)
    assert client.post(route("cancel", visit.pk)).status_code == 403
    visit.refresh_from_db()
    assert visit.status == Status.NEW
