from django.db import models
from cloudinary_storage.storage import VideoMediaCloudinaryStorage


class Track(models.Model):
    title = models.CharField(max_length=200)
    genre = models.CharField(max_length=100)
    bpm = models.PositiveIntegerField()
    key = models.CharField(max_length=50)
    description = models.TextField(blank=True)

    audio = models.FileField(
        upload_to="tracks/",
        storage=VideoMediaCloudinaryStorage(),
    )

    artwork = models.ImageField(
        upload_to="artwork/",
        blank=True,
        null=True,
    )

    published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title