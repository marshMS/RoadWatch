from django.conf import settings
from django.db import models

class Incident(models.Model):
    class Severity(models.IntegerChoices):
        LOW = 1, "Low"
        MEDIUM = 2, "Medium"
        HIGH = 3, "High"


    class Status(models.TextChoices):
        UNCONFIRMED = "unconfirmed", "Unconfirmed"
        CONFIRMED = "confirmed", "Confirmed"
        RESOLVED = "resolved", "Resolved"
        EXPIRED = "expired", "Expired"

    
    class Category(models.TextChoices):
        POTHOLE = "pothole", "Pothole"
        WATERLOGGING = "waterlogging", "Waterlogging"
        ROAD_DIGGING = "road_digging", "Road digging"
        BLOCKED_ROAD = "blocked_road", "Blocked road"
        BROKEN_DRAINAGE = "broken_drainage", "Broken drainage"
        CONSTRUCTION_DEBRIS = "construction_debris", "Construction debris"
        DAMAGED_SURFACE = "damaged_surface", "Damaged surface"
        ACCIDENT_OBSTRUCTION = "accident_obstruction", "Accident obstruction"


    # place_name = models.CharField(max_length=200, blank=True)
    # who reported it; the incident stays if the account is deleted
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="incidents"
    )
    title = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=30, choices=Category.choices)
    # blank because incidents made before this field have no photo
    photo = models.ImageField(upload_to="incidents/%Y/%m/", blank=True)
    # severity = models.IntegerField(choices=Severity.choices)
    # status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNCONFIRMED)
    latitude = models.FloatField()
    longitude = models.FloatField()
    # first_seen = models.DateTimeField()
    # last_seen = models.DateTimeField()
    # report_count = models.PositiveIntegerField(default=1)


    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"{self.get_category_display()}: {self.title}"
