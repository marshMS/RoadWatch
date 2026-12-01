from rest_framework import serializers
from .models import Message


class MessageListSerializer(serializers.ModelSerializer):
    """A message in a room: who sent it and what they wrote"""

    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = Message
        fields = ["email", "text"]


class MessageCreateSerializer(serializers.ModelSerializer):
    """What the app sends to post a message"""

    class Meta:
        model = Message
        fields = ["room", "text"]
