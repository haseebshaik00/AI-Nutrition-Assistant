import json, re
from pathlib import Path
from functools import lru_cache
from rapidfuzz import fuzz, process

# Resolve the absolute dataset path relative to the backend directory
DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "usda_optimized.json"

# In-memory caching: load and parse the JSON only once per process
@lru_cache(maxsize=1)
def load_dataset() -> dict:
    with open(DATA_PATH, encoding="utf-8") as file:
        return json.load(file)


# Hash map indexing: O(n) construction, O(1) average lookup
@lru_cache(maxsize=1)
def get_food_index() -> dict:
    dataset = load_dataset()
    return {food["fdcId"]: food for food in dataset["foods"]}


def get_food_details(fdc_id: int) -> dict:
    dataset = load_dataset()
    food_index = get_food_index()

    # Retrieve the food using its unique FDC ID
    food = food_index.get(fdc_id)
    if food is None:
        raise LookupError(f"Food with FDC ID {fdc_id} not found locally")

    # Data normalization: combine nutrient values with shared metadata
    food_nutrients = []
    for nutrient_id, amount in food["nutrients"].items():
        metadata = dataset["nutrients"][nutrient_id]
        food_nutrients.append({
            "nutrient": {
                "id": int(nutrient_id),
                "name": metadata["name"],
                "unitName": metadata["unitName"],
            },
            "amount": amount,
        })

    # Adapter Design Pattern: reconstruct the live USDA API response format
    # Maintains compatibility with the existing nutrient extraction logic
    return {
        "fdcId": food["fdcId"],
        "description": food["description"],
        "dataType": food["dataType"],
        "foodNutrients": food_nutrients,
    }


# Text normalization: standardize case, punctuation and whitespace
def normalize_text(text: str) -> str:
    return re.sub(r"\W+", " ", text.casefold()).strip()


# Cache normalized food descriptions to avoid repeated preprocessing
@lru_cache(maxsize=1)
def get_search_index() -> dict:
    return {
        food["fdcId"]: normalize_text(food["description"])
        for food in load_dataset()["foods"]
    }


def search_foods(query: str, page_size: int = 10) -> list[dict]:
    query = normalize_text(query)
    if not query or page_size <= 0:
        return []

    food_index = get_food_index()
    search_index = get_search_index()

    # Fuzzy matching: retrieve candidates with a similarity score of at least 65
    matches = process.extract(query, search_index, scorer=fuzz.WRatio, score_cutoff=65, limit=None)

    query_words = query.split()

    # Keyword coverage with basic singular/plural matching
    def matched_words(words):
        return sum(
            any(token == word or token == word + "s" or word == token + "s" for token in words)
            for word in query_words
        )

    def rank(match):
        description, score, _ = match
        words = description.split()

        exact_match = int(description == query)
        coverage = matched_words(words)
        prefix_coverage = matched_words(words[:len(query_words)])
        similarity = fuzz.token_sort_ratio(query, description)

        # Multi-criteria ranking: prioritize direct food matches over mixed dishes
        return exact_match, coverage, prefix_coverage, similarity, score

    # Hybrid ranking: combine keyword coverage and fuzzy similarity
    matches.sort(key=rank, reverse=True)

    # Adapter Pattern: return API-compatible food search candidates
    return [
        {
            "fdcId": fdc_id,
            "description": food_index[fdc_id]["description"],
            "dataType": food_index[fdc_id]["dataType"],
        }
        for _, _, fdc_id in matches[:page_size]
    ]