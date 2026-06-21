"""factory_boy factories for the accounts app."""
from typing import Any

import factory
from django.contrib.auth import get_user_model

User = get_user_model()

#: Password assigned to every factory-built user. Centralising it here keeps
#: literal credentials out of individual tests while letting them authenticate.
TEST_PASSWORD = "ChessPass123!"


class UserFactory(factory.django.DjangoModelFactory):
    """Create a persisted, email-based user with a known usable password."""

    class Meta:
        model = User
        skip_postgeneration_save = True

    username = factory.Sequence(lambda n: f"user{n}")
    email = factory.LazyAttribute(lambda obj: f"{obj.username}@example.com")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")

    @factory.post_generation
    def password(obj: User, create: bool, extracted: "str | None", **kwargs: Any) -> None:
        """Hash and store the password (``extracted`` overrides the default)."""
        obj.set_password(extracted or TEST_PASSWORD)
        if create:
            obj.save()
