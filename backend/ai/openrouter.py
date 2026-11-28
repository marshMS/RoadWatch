import base64
import json
import mimetypes

import requests

from django.conf import settings


def encode_image(image):
    mime_type, _ = mimetypes.guess_type(image.name)

    if not mime_type or not mime_type.startswith("image/"):
        raise ValueError("Unsupported image format")

    encoded = base64.b64encode(image.read()).decode("utf-8")

    image.seek(0)

    return f"data:{mime_type};base64,{encoded}"


def build_verification_prompt(category):
    return f"""
You are an image verification system for RoadWatch.

Your task is to determine whether the selected road incident
category is visibly present in the provided image.

Selected category: {category}

Rules:
1. Examine the image carefully.
2. Verify only the selected category.
3. Ignore the report title and description.
4. Return MATCH if the selected category is clearly visible.
5. Return MISMATCH if the image clearly does not show the selected category.
6. Return UNCERTAIN if the image is unclear or insufficient.
7. Do not guess.

Return ONLY valid JSON in this exact format:

{{
    "status": "MATCH",
    "reason": "A pothole is clearly visible in the image."
}}

The status must be exactly one of:
MATCH, MISMATCH, UNCERTAIN.
"""


def request_ai_verification(image_url, prompt):
    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt,
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_url,
                        },
                    },
                ],
            }
        ],
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60,
    )

    response.raise_for_status()

    return response.json()



def parse_ai_response(response_data):
    content = response_data["choices"][0]["message"]["content"]
    #print("RAW AI RESPONSE:", repr(content))

    # Remove Markdown code fences if present
    content = content.strip()

    if content.startswith("```"):
        content = content.split("\n", 1)[1]
        content = content.rsplit("```", 1)[0].strip()

    result = json.loads(content)

    status = result.get("status")
    reason = result.get("reason")

    allowed_statuses = {"MATCH", "MISMATCH", "UNCERTAIN"}

    if status not in allowed_statuses:
        raise ValueError("Invalid AI verification status")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Invalid AI verification reason")

    return {
        "status": status,
        "reason": reason,
    }


def verify_incident_category(image, category):
    image_url = encode_image(image)

    prompt = build_verification_prompt(category)

    response_data = request_ai_verification(
        image_url,
        prompt,
    )

    return parse_ai_response(response_data)