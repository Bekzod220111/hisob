from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """The whole family shares one of these accounts."""

    # blank=True so that an admin (superuser) does not need a family name.
    family_name = models.CharField(max_length=100, blank=True)

    class Meta(AbstractUser.Meta):
        constraints = [
            # The database itself allows only one non-superuser row.
            models.UniqueConstraint(
                fields=["is_superuser"],
                condition=models.Q(is_superuser=False),
                name="only_one_family_account",
            ),
        ]

    @classmethod
    def family_account_exists(cls):
        return cls.objects.filter(is_superuser=False).exists()
