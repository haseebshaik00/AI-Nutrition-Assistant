import {
    CalorieRequestSchema,
    CalorieResponseSchema
} from "../schemas/calorie";

import type {
    CalorieRequest,
    CalorieResponse
} from "../schemas/calorie";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

export async function calculateCalories(
    data: CalorieRequest
): Promise<CalorieResponse> {

    // Validate request using Zod
    const validatedData = CalorieRequestSchema.parse(data);

    // Send request to FastAPI
    const response = await fetch(
        `${API_BASE_URL}/api/calories/calculate`,
        {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(validatedData)
        }
    );

    // Handle unsuccessful HTTP responses
    if (!response.ok) {
        throw new Error(`API request failed: ${response.status}`);
    }

    // Convert response to JSON
    const result = await response.json();

    // Validate backend response using Zod
    return CalorieResponseSchema.parse(result);
}