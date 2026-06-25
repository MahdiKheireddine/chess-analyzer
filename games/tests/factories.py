"""factory_boy factories for the games app."""
import factory

from accounts.tests.factories import UserFactory
from games.models import ChessAccount, Platform


class ChessAccountFactory(factory.django.DjangoModelFactory):
    """Create a linked chess account (defaults to a Chess.com link)."""

    class Meta:
        model = ChessAccount

    user = factory.SubFactory(UserFactory)
    platform = Platform.CHESS_COM
    username = factory.Sequence(lambda n: f"player{n}")
    is_active = True
