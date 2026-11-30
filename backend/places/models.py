from django.core.exceptions import ValidationError
from django.db import models


class Area(models.Model):
    class Kind(models.TextChoices):
        AREA = "area", "Area"
        ROAD = "road", "Road"

    # name shown in the search bar
    name = models.CharField(max_length=100,unique=True)
    # other spelling (can include Bengali text)
    aliases = models.TextField(blank=True,default="")
    kind = models.CharField(max_length=20,choices=Kind.choices,default=Kind.AREA)
    min_lat = models.FloatField()
    max_lat = models.FloatField()
    min_lng = models.FloatField()
    max_lng = models.FloatField()

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def clean(self):
        box = (self.min_lat, self.max_lat, self.min_lng, self.max_lng)
        if None in box:
            return 
        if self.min_lat >= self.max_lat or self.min_lng >= self.max_lng:
            raise ValidationError("The minimum coordinates must be smaller than the maximums.")