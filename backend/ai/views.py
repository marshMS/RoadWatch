import requests

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .chat_service import (
    interpret_message,
    build_database_context,
    generate_chat_response,
)


class ChatView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        message = request.data.get("message", "")

        # Validate user input.
        if not isinstance(message, str) or not message.strip():
            return Response(
                {"error": "Please provide a valid message."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        message = message.strip()

        if len(message) > 2000:
            return Response(
                {"error": "Message cannot exceed 2000 characters."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            # user er question interpet kora
            interpretation = interpret_message(message)

            # database theke information ber kora
            database_context = build_database_context(interpretation)

            # ai response 
            answer = generate_chat_response(
                message,
                interpretation,
                database_context,
            )

            return Response(
                {
                    "answer": answer,
                    "intent": interpretation["intent"],
                },
                status=status.HTTP_200_OK,
            )

        except requests.RequestException:
            return Response(
                {
                    "error": "The AI service is temporarily unavailable. Please try again."
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except (ValueError, KeyError, TypeError):
            return Response(
                {
                    "error": "Unable to process your message. Please try again."
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )