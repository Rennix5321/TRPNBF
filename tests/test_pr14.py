import pytest
from django.urls import reverse
from django.utils import timezone
from web_incidents.models import Executor, Incident, Status


@pytest.mark.django_db
def test_private_visit(client, django_user_model):
    owner, other = [
        django_user_model.objects.create_user(username=n)
        for n in ("one", "two")
    ]
    url = reverse("web_incidents:create")
    assert client.get(url).status_code == 302
    client.force_login(owner)
    data = dict(
        title="Принтер",
        description="Нет связи",
        priority=1,
        executor=Executor.objects.create(name="Иван").pk,
        scheduled_for=timezone.localdate(),
        user=other.pk,
    )
    assert client.post(url, data).status_code == 302
    item = Incident.objects.get()
    assert item.user.account == owner
    client.force_login(other)
    assert client.get(item.get_absolute_url()).status_code == 404
    assert (
        client.post(
            reverse("web_incidents:cancel", args=[item.pk])
        ).status_code
        == 404
    )
    item.refresh_from_db()
    assert item.status == Status.NEW


@pytest.mark.django_db
def test_registration_and_login(client, django_user_model):
    password = "Example_123456!"
    data = dict(
        username="student",
        display_name="Иван",
        email="student@example.org",
        password1=password,
        password2=password,
    )
    response = client.post(reverse("signup"), data, follow=True)
    assert "Регистрация завершена" in response.content.decode()
    assert (
        client.post(
            reverse("login"), dict(username="student", password=password)
        ).status_code
        == 302
    )
    assert client.get(reverse("profile")).status_code == 200
    assert client.post(reverse("logout")).status_code == 302
    assert client.get(reverse("profile")).status_code == 302
