import type { NutritionResponse } from "../schemas/nutrition";

// Saved example shown on page load; live analysis begins only after form submission.
export const exampleAppleNutrition: NutritionResponse = {
    requested_food: "Apple",
    matched_food: "Apple, raw",
    fdc_id: 2709215,
    weight_grams: 100,
    fallback_used: false,
    data_source: "usda_api",
    calories: 61,
    protein: 0.17,
    carbohydrates: 14.8,
    fat: 0.15,
    fiber: 2.1,
    top_nutrients: [
        { name: "Vitamin C", amount: 4.6, unit: "mg", percent_daily_value: 5.11 },
        { name: "Potassium", amount: 104, unit: "mg", percent_daily_value: 2.21 },
        { name: "Magnesium", amount: 5, unit: "mg", percent_daily_value: 1.19 }
    ],
    analysis: {
        benefit_1: "A 100 g serving provides 2.1 g of fiber, contributing to dietary fiber intake.",
        benefit_2: "A 100 g serving provides 4.6 mg of vitamin C, listed as 5.11% of the daily value.",
        weight_management_note: "At 61 calories per 100 g, raw apple can fit as a fruit choice in a balanced eating pattern. Its fiber may contribute to a filling snack; pairing it with a protein-containing food is one option, since this serving contains 0.17 g of protein. These figures alone cannot determine its effect on weight management. The supplied data do not include all nutrients or the rest of the diet."
    }
};
