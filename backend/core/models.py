from django.conf import settings
from django.db import models
from django.utils import timezone

class Category(models.Model):
    slug = models.SlugField(max_length=100, unique=True, help_text="Unique short text identifier.")
    name = models.CharField(max_length=100, help_text="Display name for the category")

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name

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


    place_name = models.CharField(max_length=200, blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="incidents")
    severity = models.IntegerField(choices=Severity.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNCONFIRMED)
    latitude = models.FloatField()
    longitude = models.FloatField()
    first_seen = models.DateTimeField()
    last_seen = models.DateTimeField()
    report_count = models.PositiveIntegerField(default=1)


    class Meta:
        ordering = ["-last_seen"]

    def __str__(self):
        return (
        f"Category: {self.category.name}, "
        f"Incident: {self.place_name or 'unknown place'}, "
        f"Status: {self.get_status_display()}, "
        f"Severity: {self.get_severity_display()}"
    )


class StatusHistory(models.Model):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="status_history")
    from_status = models.CharField(max_length=20, choices=Incident.Status.choices, blank=True)
    to_status = models.CharField(max_length=20, choices=Incident.Status.choices)
    # Empty when the system made the change (e.g. expiry)
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created_at"]
        verbose_name_plural = "Status history"

    def __str__(self):
        if not self.from_status:
            return self.get_to_status_display()
        return f"{self.get_from_status_display()} → {self.get_to_status_display()}"


class RepairRecord(models.Model):
    class Stage(models.TextChoices):
        PLANNED = "planned", "Planned"
        IN_PROGRESS = "in_progress", "In progress"
        DONE = "done", "Done"

    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="repairs")
    stage = models.CharField(max_length=20, choices=Stage.choices, default=Stage.PLANNED)
    note = models.TextField(blank=True)
    after_photo = models.ImageField(upload_to="repairs/%Y/%m/", blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return self.get_stage_display()
