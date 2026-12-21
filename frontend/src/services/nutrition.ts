import {
    NutritionRequestSchema,
    NutritionResponseSchema
} from "../schemas/nutrition";

import type {
    NutritionRequestInput,
    NutritionResponse
} from "../schemas/nutrition";
import { postJson } from "./api";


// Call the nutrition analysis API
export async function analyzeNutrition(
    data: NutritionRequestInput
): Promise<NutritionResponse> {

    // Validate and apply default weight
    const validatedData = NutritionRequestSchema.parse(data);

    const result = await postJson("/api/nutrition/analyze", validatedData);
    return NutritionResponseSchema.parse(result);
}
