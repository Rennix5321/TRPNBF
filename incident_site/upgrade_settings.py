"""Только для однократного перехода с auth.User в базе ПР13."""

from .settings import *  # noqa: F403

AUTH_USER_MODEL = "auth.User"
