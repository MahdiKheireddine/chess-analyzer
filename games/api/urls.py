"""Games API routes, plugged into the v1 namespace under /api/v1/.

Route names live under the ``v1`` namespace (e.g. ``v1:chess-account-list``,
``v1:chess-account-detail``).
"""
from rest_framework.routers import SimpleRouter

from games.api.views import ChessAccountViewSet

router = SimpleRouter()
router.register("accounts", ChessAccountViewSet, basename="chess-account")

urlpatterns = router.urls
