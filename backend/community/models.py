from django.conf import settings
from django.db import models

# Create your models here.
class Message(models.Model):

    class Room(models.TextChoices):
        DHAKA = "dhaka", "All Dhaka"
        MIRPUR = "mirpur", "Mirpur"
        DHANMONDI = "dhanmondi", "Dhanmondi"
        FARMGATE = "farmgate", "Farmgate"
        UTTARA = "uttara", "Uttara"


    room = models.CharField(max_length=20, choices=Room.choices, default=Room.DHAKA, db_index=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]  # newest first

    def __str__(self):
        return f"{self.get_room_display()}: {self.text[:30]}"
