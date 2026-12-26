import json
from app.clients.llm import generate_structured_output
from app.schemas.diet_preferences import DietaryPreferences
from app.prompts.diet_preferences import DIET_PREFERENCES_SYSTEM_PROMPT


def extract_preferences(text: str) -> DietaryPreferences:

    text = text.strip()

    if not text:
        return DietaryPreferences()

    if len(text) > 1000:
        raise ValueError("Dietary preferences are too long.")

    preferences = generate_structured_output(
        system_prompt=DIET_PREFERENCES_SYSTEM_PROMPT,
        user_prompt=json.dumps({"preferences": text}),
        response_model=DietaryPreferences
    )

    return preferences