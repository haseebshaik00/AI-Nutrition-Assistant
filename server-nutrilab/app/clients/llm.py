import os
from typing import TypeVar

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel
import instructor


load_dotenv()

# Initialize the LLM client.
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
FUNCTION_CALLING_OPTIONS = (
    {"reasoning_effort": "none"} if MODEL == "gpt-6-luna" else {}
)

instructor_client = instructor.from_provider(
    f"openai/{MODEL}",
    mode=instructor.Mode.TOOLS
)

# Generic type restricted to Pydantic models.
T = TypeVar("T", bound=BaseModel)

# Reusable function for native structured outputs.
def generate_structured_output(
    system_prompt: str,
    user_prompt: str,
    response_model: type[T]
) -> T:

    # Strict JSON Schema requires closed objects and every property to be
    # required, even when the Pydantic model supplies Python defaults.
    schema = response_model.model_json_schema()
    schema["additionalProperties"] = False
    schema["required"] = list(schema["properties"])

    # Make the LLM API call.
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": response_model.__name__,
                "strict": True,
                "schema": schema
            }
        }
    )

    # Extract the JSON response.
    raw_output = response.choices[0].message.content

    if not raw_output:
        raise RuntimeError("Empty LLM response")

    # Validate the JSON and return a Pydantic object.
    return response_model.model_validate_json(raw_output)




if __name__ == "__main__":
    import json
    from app.prompts.nutrition import FOOD_QUERY_SYSTEM_PROMPT
    from app.schemas.nutrition import FoodQuery
    result = generate_structured_output(
        system_prompt=FOOD_QUERY_SYSTEM_PROMPT,
        user_prompt=json.dumps({
            "food_name": "Tender Chicken Fingers"
        }),
        response_model=FoodQuery
    )
    print(result.model_dump_json(indent=2))
