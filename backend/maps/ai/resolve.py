from maps.ai.openrouter import encode_image, parse_ai_response, request_ai_verification
from maps.models import ResolveAttempt


def build_resolve_prompt(incident):
    return f"""
You are an image verification system for RoadWatch.

You get two photos:
1. The FIRST photo is the original report of a road problem.
2. The SECOND photo was taken later by someone who says the problem is fixed.

Reported problem: {incident.get_category_display()}

Rules:
1. Check that both photos show the same place (road, buildings, walls, signs, landmarks).
2. Check that the reported problem is gone or repaired in the second photo.
3. Return RESOLVED if it is the same place and the problem is clearly fixed.
4. Return NOT_RESOLVED if it is the same place but the problem is still there.
5. Return DIFFERENT_PLACE if the photos do not show the same place.
6. Return UNCERTAIN if the photos are unclear or insufficient.
7. Do not guess.

The reason is shown to the user in the app, so:
- Write ONE short sentence, at most 12 words.
- Name only the one thing that decided it.
- Do not describe the photos one by one.

Good reasons:
- RESOLVED: "The pothole has been filled with new asphalt."
- NOT_RESOLVED: "The road is still under water."
- DIFFERENT_PLACE: "The buildings and road layout do not match."
- UNCERTAIN: "The new photo is too dark to see the road."

Return ONLY valid JSON in this exact format:

{{
    "status": "RESOLVED",
    "reason": "The pothole has been filled with new asphalt."
}}

The status must be exactly one of:
RESOLVED, NOT_RESOLVED, DIFFERENT_PLACE, UNCERTAIN.
"""


def check_resolved(incident, new_photo):
    """Asks the AI if new_photo shows the incident's place with the problem fixed.

    Returns {"status": "RESOLVED" (or another ResolveAttempt.Status), "reason": "..."}.
    """
    # The report's photo first, then the new one, as the prompt says
    image_urls = [encode_image(incident.photo), encode_image(new_photo)]

    prompt = build_resolve_prompt(incident)

    response_data = request_ai_verification(image_urls, prompt)

    return parse_ai_response(response_data, allowed_statuses=set(ResolveAttempt.Status.values))
