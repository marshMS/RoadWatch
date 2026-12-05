from django.conf import settings
from django.db import models
from django.utils import timezone

from maps.models import Incident


class Status(models.TextChoices):
    UNCONFIRMED = "unconfirmed", "Unconfirmed"
    CONFIRMED = "confirmed", "Confirmed"
    REJECTED = "rejected", "Rejected"
    RESOLVED = "resolved", "Resolved"
    EXPIRED = "expired", "Expired"


class Severity(models.IntegerChoices):
    LOW = 1, "Low"
    MEDIUM = 2, "Medium"
    HIGH = 3, "High"


class Review(models.Model):
    """Where an incident stands with the moderators. Every incident gets one when it is created."""

    incident = models.OneToOneField(Incident, on_delete=models.CASCADE, primary_key=True, related_name="review")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.UNCONFIRMED)
    severity = models.IntegerField(choices=Severity.choices, null=True, blank=True)
    # Incident has no timestamp of its own, so this records when it reached the queue
    received_at = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [models.Index(fields=["status", "received_at"])]

    def __str__(self):
        return self.get_status_display()


class StatusHistory(models.Model):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name="status_history")
    from_status = models.CharField(max_length=20, choices=Status.choices)
    to_status = models.CharField(max_length=20, choices=Status.choices)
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


class AIAnalysis(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        DONE = "done", "Done"
        FAILED = "failed", "Failed"

    incident = models.OneToOneField(Incident, on_delete=models.CASCADE, related_name="ai_analysis")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    suggested_category = models.CharField(max_length=30, choices=Incident.Category.choices, blank=True)
    suggested_severity = models.IntegerField(choices=Severity.choices, null=True, blank=True)
    confidence = models.FloatField(null=True, blank=True, help_text="0 to 1")
    raw_response = models.JSONField(default=dict, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "AI analysis"
        verbose_name_plural = "AI analyses"

    def __str__(self):
        return f"AI analysis for incident #{self.incident_id}"
