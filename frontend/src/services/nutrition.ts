import {
    NutritionRequestSchema,
    NutritionResponseSchema
} from "../schemas/nutrition";

import type {
    NutritionRequestInput,
    NutritionResponse
} from "../schemas/nutrition";


const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;


// Call the nutrition analysis API
export async function analyzeNutrition(
    data: NutritionRequestInput
): Promise<NutritionResponse> {

    // Validate and apply default weight
    const validatedData = NutritionRequestSchema.parse(data);

    // Verify environment configuration
    if (!API_BASE_URL) {
        throw new Error("Backend API URL is not configured");
    }

    // Send request to FastAPI
    const response = await fetch(
        `${API_BASE_URL.replace(/\/+$/, "")}/api/nutrition/analyze`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(validatedData)
        }
    );

    // Parse the HTTP response
    const result = await response.json();

    // Handle unsuccessful API responses
    if (!response.ok) {
        throw new Error(
            typeof result.detail === "string"
                ? result.detail
                : `API request failed: ${response.status}`
        );
    }

    // Validate the backend response
    return NutritionResponseSchema.parse(result);
}