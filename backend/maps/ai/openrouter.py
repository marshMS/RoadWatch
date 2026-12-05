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


def request_ai_verification(image_urls, prompt):
    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    # The prompt first, then every image
    content = [{"type": "text", "text": prompt}]
    for image_url in image_urls:
        content.append({"type": "image_url", "image_url": {"url": image_url}})

    payload = {
        "model": settings.OPENROUTER_MODEL,
        "messages": [
            {
                "role": "user",
                "content": content,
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


def parse_ai_response(response_data, allowed_statuses):
    content = response_data["choices"][0]["message"]["content"]

    # Remove Markdown code fences if present
    content = content.strip()

    if content.startswith("```"):
        content = content.split("\n", 1)[1]
        content = content.rsplit("```", 1)[0].strip()

    result = json.loads(content)

    status = result.get("status")
    reason = result.get("reason")

    if status not in allowed_statuses:
        raise ValueError("Invalid AI verification status")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Invalid AI verification reason")

    return {
        "status": status,
        "reason": reason,
    }
