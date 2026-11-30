from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from .models import Message
from .serializers import MessageCreateSerializer, MessageListSerializer

# How many messages a room shows
LATEST = 100


class MessageViewSet(ModelViewSet):
    """
    GET  /api/community/messages/?room=mirpur   the room's latest messages, newest first
    POST /api/community/messages/               {"room": "mirpur", "text": "..."}
    """

    permission_classes = [IsAuthenticated]
    # read and send only; nobody can edit or delete messages
    http_method_names = ["get", "post"]

    def get_queryset(self):
        # select_related loads each sender with its message, instead of one query per message
        messages = Message.objects.select_related("user")

        # The list shows one room at a time
        if self.action == "list":
            room = self.request.query_params.get("room")
            if room not in Message.Room.values:
                raise ValidationError({"room": f"Choose one of: {', '.join(Message.Room.values)}."})
            return messages.filter(room=room)[:LATEST]

        return messages

    def get_serializer_class(self):
        if self.action == "create":
            return MessageCreateSerializer
        return MessageListSerializer

    def perform_create(self, serializer):
        # the sender is the logged-in user, never sent by the app
        serializer.save(user=self.request.user)
