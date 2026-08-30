import json

from cloudinary.utils import cloudinary_url

from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.http import require_GET, require_POST

from .models import Track


# ============================================================
# CLOUDINARY AUDIO URL HELPER
# ============================================================

def get_audio_url(track):
    """
    Build a proper Cloudinary delivery URL for an audio file.

    Cloudinary stores audio as the 'video' resource type.
    """

    if not track.audio:
        return None

    public_id = track.audio.name

    # Remove a file extension if it exists in the stored name.
    for extension in (".mp3", ".wav", ".ogg", ".m4a", ".flac"):
        if public_id.lower().endswith(extension):
            public_id = public_id[:-len(extension)]
            break

    url, _ = cloudinary_url(
        public_id,
        resource_type="video",
        secure=True,
        format="mp3",
    )

    return url


# ============================================================
# CSRF
# ============================================================

@require_GET
def csrf_view(request):
    return JsonResponse({
        "csrfToken": get_token(request),
    })


# ============================================================
# LOGIN
# ============================================================

@require_POST
def login_view(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse(
            {"detail": "Invalid JSON."},
            status=400,
        )

    username = data.get("username", "").strip()
    password = data.get("password", "")

    user = authenticate(
        request,
        username=username,
        password=password,
    )

    if user is None:
        return JsonResponse(
            {"detail": "Invalid username or password."},
            status=401,
        )

    login(request, user)

    return JsonResponse({
        "authenticated": True,
        "username": user.username,
    })


# ============================================================
# LOGOUT
# ============================================================

@require_POST
def logout_view(request):
    logout(request)

    return JsonResponse({
        "authenticated": False,
    })


# ============================================================
# CURRENT USER
# ============================================================

@require_GET
def me_view(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"authenticated": False},
            status=401,
        )

    return JsonResponse({
        "authenticated": True,
        "username": request.user.username,
    })


# ============================================================
# UPLOAD TRACK
# ============================================================

@require_POST
def upload_track(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"detail": "Authentication required."},
            status=401,
        )

    title = request.POST.get("title", "").strip()
    genre = request.POST.get("genre", "").strip()
    bpm = request.POST.get("bpm", "").strip()
    key = request.POST.get("key", "").strip()
    description = request.POST.get("description", "").strip()

    audio = request.FILES.get("audio")
    artwork = request.FILES.get("artwork")

    if not title:
        return JsonResponse(
            {"detail": "Track title is required."},
            status=400,
        )

    if not genre:
        return JsonResponse(
            {"detail": "Genre is required."},
            status=400,
        )

    if not bpm:
        return JsonResponse(
            {"detail": "BPM is required."},
            status=400,
        )

    if not key:
        return JsonResponse(
            {"detail": "Key is required."},
            status=400,
        )

    if not audio:
        return JsonResponse(
            {"detail": "Audio file is required."},
            status=400,
        )

    try:
        bpm_value = int(bpm)
    except ValueError:
        return JsonResponse(
            {"detail": "BPM must be a number."},
            status=400,
        )

    try:
        track = Track.objects.create(
            title=title,
            genre=genre,
            bpm=bpm_value,
            key=key,
            description=description,
            audio=audio,
            artwork=artwork,
            published=True,
        )
    except Exception as error:
        print("Track upload error:", error)

        return JsonResponse(
            {"detail": "Track upload failed."},
            status=500,
        )

    return JsonResponse({
        "success": True,
        "track": {
            "id": track.id,
            "title": track.title,
            "genre": track.genre,
            "bpm": track.bpm,
            "keyName": track.key,
            "description": track.description,
            "audio": get_audio_url(track),
            "artwork": (
                track.artwork.url
                if track.artwork
                else None
            ),
            "published": track.published,
        },
    }, status=201)


# ============================================================
# PUBLIC TRACK LIST
# ============================================================

@require_GET
def tracks_view(request):
    tracks = Track.objects.filter(published=True)

    track_data = []

    for index, track in enumerate(tracks, start=1):
        track_data.append({
            "number": str(index).zfill(2),
            "id": track.id,
            "title": track.title,
            "genre": track.genre,
            "bpm": track.bpm,
            "keyName": track.key,
            "description": track.description,
            "audio": get_audio_url(track),
            "artwork": (
                track.artwork.url
                if track.artwork
                else None
            ),
        })

    return JsonResponse({
        "tracks": track_data,
    })


# ============================================================
# TRACK DETAIL
# ============================================================

@require_GET
def track_detail_view(request, track_id):
    try:
        track = Track.objects.get(
            id=track_id,
            published=True,
        )
    except Track.DoesNotExist:
        return JsonResponse(
            {"detail": "Track not found."},
            status=404,
        )

    return JsonResponse({
        "track": {
            "id": track.id,
            "title": track.title,
            "genre": track.genre,
            "bpm": track.bpm,
            "keyName": track.key,
            "description": track.description,
            "audio": get_audio_url(track),
            "artwork": (
                track.artwork.url
                if track.artwork
                else None
            ),
        }
    })