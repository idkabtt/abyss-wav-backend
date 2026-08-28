from django.urls import path

from .views import (
    csrf_view,
    login_view,
    logout_view,
    me_view,
    upload_track,
    tracks_view,
    track_detail_view,
)


urlpatterns = [
    path("csrf/", csrf_view),
    path("login/", login_view),
    path("logout/", logout_view),
    path("me/", me_view),

    path("tracks/", tracks_view),
    path("tracks/upload/", upload_track),
    path(
        "tracks/<int:track_id>/",
        track_detail_view,
    ),
]