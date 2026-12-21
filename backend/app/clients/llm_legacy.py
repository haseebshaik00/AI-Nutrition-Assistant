import os
from dotenv import load_dotenv
from openai import OpenAI

from app.schemas.nutrition import FoodQuery

# Load environment variables from the .env file.
load_dotenv()

# Initialize the OpenAI LLM client and configure the model.
client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")


# Execute this test only when the module is run directly,
# not when imported into another Python file.
if __name__ == "__main__":

    from pydantic import BaseModel, ConfigDict

    # # Define the expected structured output from the LLM.
    # class FoodQuery(BaseModel):

    #     # Reject fields that are not explicitly defined in the schema.
    #     model_config = ConfigDict(extra="forbid")

    #     search_query: str
    #     fallback_query: str

    # Send an LLM request with prompts and a structured output schema.
    response = client.chat.completions.create(
        model=MODEL,

        # Define the task instructions and actual user input.
        messages=[
            {
                "role": "system",
                "content": (
                    "Generate suitable USDA food search queries. "
                    "Preserve any preparation method in the search_query. "
                    "Remove the preparation method in the fallback_query "
                    "while preserving the food identity. "
                    "Do not invent preparation details."
                )
            },
            {
                "role": "user",
                "content": "Tender Chicken Fingers"
            }
        ],

        # Native Structured Outputs: specify the required LLM
        # response structure using JSON Schema and strict mode.
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "food_query",
                "strict": True,
                # Convert the Pydantic class into a JSON Schema dictionary.
                "schema": FoodQuery.model_json_schema()
            }
        }
    )

    # Extract the generated JSON string from the first completion choice.
    raw_output = response.choices[0].message.content

    # Deserialize and validate the JSON string into a Pydantic object.
    result = FoodQuery.model_validate_json(raw_output)

    # Serialize the validated Pydantic object into formatted JSON.
    print(result.model_dump_json(indent=2))


# Pydantic Methods:
# model_json_schema()   : Pydantic class -> JSON Schema dictionary
# model_validate_json() : JSON string -> Validated Pydantic object
# model_dump()          : Pydantic object -> Python dictionary
# model_dump_json()     : Pydantic object -> JSON string

# Instructor abstracts schema preparation, response parsing,
# validation and validation retries.
