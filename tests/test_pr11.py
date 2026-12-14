import pytest
from django.utils import timezone
from web_incidents.forms import IncidentForm
from web_incidents.models import (
    Executor,
    IncidentUser,
    Status,
    available_executors,
)


@pytest.mark.django_db
def test_visit():
    worker = Executor.objects.create(name="Иван")
    day = timezone.localdate()
    data = dict(
        title="Сеть",
        description="Нет связи",
        priority=2,
        executor=worker.pk,
        scheduled_for=day,
        user=IncidentUser.objects.create(name="Анна").pk,
    )
    form = IncidentForm(data)
    item = form.save(commit=False)
    item.user_id = data["user"]
    item.save()
    assert not available_executors(day).exists()
    assert IncidentForm(data, instance=item).is_valid()
    assert not IncidentForm(data).is_valid()
    item.status = Status.CANCELLED
    item.save()
    assert available_executors(day).exists()
    assert IncidentForm(data).is_valid()
