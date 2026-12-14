from datetime import timedelta

import pytest
from django.utils import timezone
from web_incidents.models import Executor, Incident, IncidentUser


@pytest.fixture
def owner(db, django_user_model):
    return django_user_model.objects.create_user(
        username="anna", email="anna@example.org", password="City-1729-river"
    )


@pytest.fixture
def other(db, django_user_model):
    return django_user_model.objects.create_user(username="igor")


@pytest.fixture
def authenticated_client(client, owner):
    client.force_login(owner)
    return client


@pytest.fixture
def worker(db):
    return Executor.objects.create(name="Сергей")


@pytest.fixture
def day():
    return timezone.localdate() + timedelta(days=1)


@pytest.fixture
def visit_data(worker, day):
    return dict(
        title="Сеть",
        description="Нет связи",
        priority=3,
        executor=worker.pk,
        scheduled_for=day,
    )


@pytest.fixture
def visit(owner, visit_data):
    author = IncidentUser.objects.create(account=owner, name="Анна")
    data = visit_data.copy()
    return Incident.objects.create(
        user=author, executor_id=data.pop("executor"), **data
    )
