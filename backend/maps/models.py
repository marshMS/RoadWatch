from django.conf import settings
from django.db import models

class Incident(models.Model):
    class Severity(models.IntegerChoices):
        LOW = 1, "Low"
        MEDIUM = 2, "Medium"
        HIGH = 3, "High"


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
    latitude = models.FloatField()
    longitude = models.FloatField()
    # new reports start as not resolved
    resolved = models.BooleanField(default=False)
    # first_seen = models.DateTimeField()
    # last_seen = models.DateTimeField()
    # report_count = models.PositiveIntegerField(default=1)

    def save(self, *args, **kwargs):
        self.title = self.get_category_display()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return self.title


class ResolveAttempt(models.Model):
    """Someone sent a new photo to say an incident is fixed, and what the AI answered.

    Every attempt is kept, even when the AI says no, so there is a record of who tried and with which photo.
    """

    # What the AI can answer; only RESOLVED marks the incident as resolved
    class Status(models.TextChoices):
        RESOLVED = "RESOLVED", "Resolved"
        NOT_RESOLVED = "NOT_RESOLVED", "Not resolved yet"
        DIFFERENT_PLACE = "DIFFERENT_PLACE", "Different place"
        UNCERTAIN = "UNCERTAIN", "Uncertain"

    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="resolve_attempts")
    # who sent the photo; the attempt stays if the account is deleted
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="resolve_attempts"
    )
    # An admin can overrule the AI from the admin panel
    class Decision(models.TextChoices):
        ACCEPTED = "accepted", "Accepted (incident resolved)"
        REJECTED = "rejected", "Rejected (incident reopened)"

    photo = models.ImageField(upload_to="resolve_attempts/%Y/%m/")
    status = models.CharField("AI answer", max_length=20, choices=Status.choices)
    reason = models.TextField("AI reason")  # the AI's explanation
    created_at = models.DateTimeField(auto_now_add=True)

    # Empty until an admin checks the attempt
    admin_decision = models.CharField(max_length=10, choices=Decision.choices, blank=True, default="")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"#{self.incident_id} {self.get_status_display()}"
