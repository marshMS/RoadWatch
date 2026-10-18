from django.db import models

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
