from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

# Identify the source of the retrieved nutritional data
NutritionSource = Literal["usda_api", "usda_local"]

# User input received from the frontend.
class NutritionRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    food_name: str = Field(min_length=1, max_length=200)
    weight_grams: float = Field(default=100, gt=0)

# LLM structured output for food search queries.
class FoodQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    search_query: str
    fallback_query: str

# LLM structured output for selecting a USDA food record.
class FoodSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    fdc_id: int | None
    reason: str

# Structure for individual micronutrients.
class NutrientAmount(BaseModel):
    name: str
    amount: float
    unit: str
    percent_daily_value: float | None = None

# LLM structured output for nutritional explanations.
class FoodAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid")
    benefit_1: str
    benefit_2: str
    weight_management_note: str

class NutritionValues(BaseModel):
    calories: float | None
    protein: float | None
    carbohydrates: float | None
    fat: float | None
    fiber: float | None
    top_nutrients: list[NutrientAmount]

class NutritionResponse(NutritionValues):
    requested_food: str
    matched_food: str
    fdc_id: int
    weight_grams: float
    fallback_used: bool
    data_source: NutritionSource
    analysis: FoodAnalysis
