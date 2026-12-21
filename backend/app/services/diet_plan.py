import json
from app.schemas.diet_plan import DietPlanRequest
from app.services.diet_preferences import extract_preferences
from app.services.diet import run_diet_agent


def generate_diet_plan(data: DietPlanRequest):

    # Extract structured dietary preferences
    preferences = extract_preferences(
        data.preferences_text
    )

    # Construct the agent's user message
    agent_input = json.dumps({
        "demographics": data.demographics.model_dump(
            mode="json"
        ),
        "dietary_preferences": preferences.model_dump(
            mode="json"
        )
    })

    # Invoke the existing AI agent
    return run_diet_agent(
        agent_input,
        calorie_request=data.demographics,
        return_tool_results=True
    )