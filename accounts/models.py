from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # Сохраняем первичные ключи и связи старой auth_user.
    id = models.AutoField(primary_key=True)

    display_name = models.CharField(
        "Отображаемое имя", max_length=100, blank=True
    )

    def __str__(self):
        return self.display_name or self.username

    class Meta(AbstractUser.Meta):
        db_table = "auth_user"
        swappable = "AUTH_USER_MODEL"
