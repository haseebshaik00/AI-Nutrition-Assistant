from app.schemas.calorie import CalorieRequest, CalorieResponse

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "very_active": 1.725,
    "extra_active": 1.9
}

def calculate_calories(data: CalorieRequest,) -> CalorieResponse:

    # Calculate BMR
    bmr = 10 * data.weight_kg + 6.25 * data.height_cm - 5 * data.age
    bmr += 5 if data.sex == "male" else -161

    # Calculate maintenance calories
    multiplier = ACTIVITY_MULTIPLIERS[data.activity_level]
    maintenance = round(bmr * multiplier)

    mild_weight_loss = maintenance - 250
    gradual_weight_loss = maintenance - 500
    aggressive_weight_loss = maintenance - 800

    # Return structured response
    return CalorieResponse(
        bmr=round(bmr),
        activity_multiplier=multiplier,
        maintenance_calories=maintenance,
        mild_weight_loss=mild_weight_loss,
        gradual_weight_loss=gradual_weight_loss,
        aggressive_weight_loss=aggressive_weight_loss
    )