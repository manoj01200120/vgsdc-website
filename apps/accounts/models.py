from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """CMS staff account. A project-owned model keeps future changes easy to migrate."""
