from django.conf import settings
from django.db import models
from django.utils import timezone

from core.models import Category, Incident


class Report(models.Model):
    class ReviewStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    # Keep reports on the map even if the reporter deletes their account
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reports"
    )
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="reports")
    incident = models.ForeignKey(
        Incident, on_delete=models.SET_NULL, null=True, blank=True, related_name="reports"
    )
    photo = models.ImageField(upload_to="reports/%Y/%m/")
    description = models.TextField(max_length=280, blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    gps_accuracy_m = models.FloatField(null=True, blank=True, help_text="GPS accuracy radius in metres.")

    review_status = models.CharField(max_length=20, choices=ReviewStatus.choices, default=ReviewStatus.PENDING)
    moderator_note = models.TextField(blank=True, help_text="Shown to the reporter when a report is rejected.")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_reports",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["review_status", "created_at"])]

    def __str__(self):
        return f"R-{self.pk} · {self.category.name}"


class AIAnalysis(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        DONE = "done", "Done"
        FAILED = "failed", "Failed"

    report = models.OneToOneField(Report, on_delete=models.CASCADE, related_name="ai_analysis")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    suggested_category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="+"
    )
    suggested_severity = models.IntegerField(choices=Incident.Severity.choices, null=True, blank=True)
    confidence = models.FloatField(null=True, blank=True, help_text="0 to 1")
    raw_response = models.JSONField(default=dict, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "AI analysis"
        verbose_name_plural = "AI analyses"

    def __str__(self):
        return f"AI analysis for {self.report}"
