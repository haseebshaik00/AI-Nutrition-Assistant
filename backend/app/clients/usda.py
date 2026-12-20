import os
import httpx
from dotenv import load_dotenv

# Load environment variables.
load_dotenv()

USDA_API_KEY = os.getenv("USDA_API_KEY", "DEMO_KEY")
USDA_BASE_URL = os.getenv(
    "USDA_BASE_URL",
    "https://api.nal.usda.gov/fdc/v1"
)


# Make a GET request to the USDA API.
def usda_get(endpoint: str, params: dict) -> dict:

    # Include the API key in the query parameters.
    params = {
        **params,
        "api_key": USDA_API_KEY
    }

    try:
        response = httpx.get(
            f"{USDA_BASE_URL}{endpoint}",
            params=params,
            timeout=15.0
        )

        # Raise an exception for unsuccessful HTTP responses.
        response.raise_for_status()

        # Deserialize the JSON response into a Python dictionary.
        return response.json()

    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"USDA API error: {exc.response.status_code}"
        ) from None

    except httpx.RequestError:
        raise RuntimeError("Unable to connect to USDA API") from None


# Search for food records matching a query.
def search_foods(query: str, page_size: int = 10) -> list[dict]:

    response = usda_get(
        endpoint="/foods/search",
        params={
            "query": query,
            "pageSize": page_size
        }
    )

    return response.get("foods", [])


# Retrieve detailed nutritional information for a food record.
def get_food_details(fdc_id: int) -> dict:

    return usda_get(
        endpoint=f"/food/{fdc_id}",
        params={}
    )


if __name__ == "__main__":

    # Search for food records.
    foods = search_foods("grilled chicken breast", page_size=5)

    # Display returned food candidates.
    for food in foods:
        print(
            food["fdcId"],
            food["description"],
            food.get("dataType")
        )

    # Retrieve details for the first result for testing.
    if foods:
        fdc_id = foods[0]["fdcId"]

        details = get_food_details(fdc_id)

        print("\nSelected food:", details.get("description"))

        # Display nutrient names, amounts and units.
        for item in details.get("foodNutrients", []):
            nutrient = item.get("nutrient", {})

            print(
                nutrient.get("name"),
                item.get("amount"),
                nutrient.get("unitName")
            )