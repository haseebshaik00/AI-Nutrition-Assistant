import logging
import os
import httpx
from dotenv import load_dotenv
from pathlib import Path
from app.utils.circuit_breaker import CircuitBreaker

# Resolve the absolute path to server-nutrilab/.env and load environment variables
ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_PATH, override=True)

# API configuration
USDA_API_KEY = os.getenv("USDA_API_KEY", "").strip()
USDA_BASE_URL = os.getenv("USDA_BASE_URL", "https://api.nal.usda.gov/fdc/v1")
logger = logging.getLogger(__name__)


# Custom exception: distinguish USDA API failures from unrelated application errors
class USDAAPIError(RuntimeError):
    pass

usda_breaker = CircuitBreaker(
    errors=(USDAAPIError,),
    threshold=3,
    cooldown=60
)


# Reusable HTTP client function for USDA API requests
@usda_breaker.protect
def usda_get(endpoint: str, params: dict) -> dict:
    if not USDA_API_KEY:
        raise USDAAPIError("USDA API key is missing")

    # Security: redact API credentials before logging request parameters
    safe_params = {
        name: value.replace(USDA_API_KEY, "[REDACTED]") if isinstance(value, str) else value
        for name, value in params.items() if name != "api_key"
    }

    logger.debug("USDA GET %s params=%s", endpoint, safe_params)

    try:
        response = httpx.get(
            f"{USDA_BASE_URL}{endpoint}",
            params={**params, "api_key": USDA_API_KEY},
            timeout=15.0
        )

        # Observability: monitor HTTP status and remaining API quota
        logger.debug(
            "USDA GET %s status=%s remaining=%s",
            endpoint, response.status_code,
            response.headers.get("X-RateLimit-Remaining", "Unknown")
        )

        # Log server errors without exposing API credentials
        if response.is_error:
            error_body = response.text.replace(USDA_API_KEY, "[REDACTED]")
            logger.warning(
                "USDA GET %s params=%s status=%s request_id=%s body=%s",
                endpoint, safe_params, response.status_code,
                response.headers.get("X-Api-Umbrella-Request-Id", "Unknown"),
                error_body[:1000]
            )

        response.raise_for_status()
        return response.json()

    # Exception specialization: enable controlled provider fallback
    except httpx.HTTPStatusError as exc:
        try:
            message = exc.response.json().get("message")
        except (ValueError, AttributeError):
            message = None

        message = message.replace(USDA_API_KEY, "[REDACTED]") if isinstance(message, str) else None
        raise USDAAPIError(
            f"USDA API error: {exc.response.status_code}" +
            (f" - {message}" if message else "")
        ) from None

    # Handle network failures and timeouts
    except httpx.RequestError:
        raise USDAAPIError("Unable to connect to USDA API") from None

    # Handle malformed JSON responses
    except ValueError:
        raise USDAAPIError("USDA returned an invalid JSON response") from None


# Search for food records matching a query
def search_foods(query: str, page_size: int = 10) -> list[dict]:
    response = usda_get(endpoint="/foods/search", params={"query": query, "pageSize": page_size})

    # Response validation: ensure USDA returned a valid list of candidates
    if not isinstance(response, dict) or not isinstance(response.get("foods"), list):
        raise USDAAPIError("USDA returned invalid search results")

    return response["foods"]


# Retrieve detailed nutritional information using the FDC ID
def get_food_details(fdc_id: int) -> dict:
    details = usda_get(endpoint=f"/food/{fdc_id}", params={})

    # Validate the identity of the retrieved food record
    if not isinstance(details, dict) or details.get("fdcId") != fdc_id:
        raise USDAAPIError("USDA returned invalid food details")

    # Validate the presence of nutritional information
    if not details.get("description") or not isinstance(details.get("foodNutrients"), list) or not details["foodNutrients"]:
        raise USDAAPIError("USDA returned incomplete food details")

    return details


# Standalone live API test
if __name__ == "__main__":
    foods = search_foods("apple", page_size=1)
    print("Test successful")
    print("Food records:", len(foods))
