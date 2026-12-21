import logging
import os
import httpx
from dotenv import load_dotenv
from pathlib import Path

# Resolve the absolute path to backend/.env.
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"

# Load environment variables and override existing values.
load_dotenv(ENV_PATH, override=True)

# Retrieve USDA API credentials and configuration.
USDA_API_KEY = os.environ["USDA_API_KEY"].strip()

USDA_BASE_URL = os.getenv("USDA_BASE_URL", "https://api.nal.usda.gov/fdc/v1")

logger = logging.getLogger(__name__)

def usda_get(endpoint: str, params: dict) -> dict:
    safe_params = {name: value for name, value in params.items() if name != "api_key"}
    if USDA_API_KEY:
        safe_params = {
            name: value.replace(USDA_API_KEY, "[REDACTED]")
            if isinstance(value, str) else value
            for name, value in safe_params.items()
        }
    logger.debug("USDA GET %s params=%s", endpoint, safe_params)
    try:
        response = httpx.get(
            f"{USDA_BASE_URL}{endpoint}",
            params={**params, "api_key": USDA_API_KEY},
            timeout=15.0
        )
        logger.debug(
            "USDA GET %s status=%s remaining=%s",
            endpoint, response.status_code,
            response.headers.get("X-RateLimit-Remaining", "Unknown")
        )
        if response.is_error:
            error_body = response.text
            if USDA_API_KEY:
                error_body = error_body.replace(USDA_API_KEY, "[REDACTED]")
            logger.warning(
                "USDA GET %s params=%s status=%s request_id=%s body=%s",
                endpoint, safe_params, response.status_code,
                response.headers.get("X-Api-Umbrella-Request-Id", "Unknown"),
                error_body[:1000]
            )
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as exc:
        try:
            message = exc.response.json().get("message")
        except (ValueError, AttributeError):
            message = None
        if isinstance(message, str) and USDA_API_KEY:
            message = message.replace(USDA_API_KEY, "[REDACTED]")
        raise RuntimeError(
            f"USDA API error: {exc.response.status_code}"
            + (f" - {message}" if message else "")
        ) from None
    except httpx.RequestError:
        raise RuntimeError(
            "Unable to connect to USDA API"
        ) from None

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

# if __name__ == "__main__":
#     # Search for food records.
#     foods = search_foods("grilled chicken breast", page_size=5)
#     # Display returned food candidates.
#     for food in foods:
#         print(
#             food["fdcId"],
#             food["description"],
#             food.get("dataType")
#         )
#     # Retrieve details for the first result for testing.
#     if foods:
#         fdc_id = foods[0]["fdcId"]
#         details = get_food_details(fdc_id)
#         print("\nSelected food:", details.get("description"))
#         # Display nutrient names, amounts and units.
#         for item in details.get("foodNutrients", []):
#             nutrient = item.get("nutrient", {})
#             print(
#                 nutrient.get("name"),
#                 item.get("amount"),
#                 nutrient.get("unitName")
#             )

if __name__ == "__main__":
    foods = search_foods("apple", page_size=1)
    print("Test successful")
    print("Food records:", len(foods))
