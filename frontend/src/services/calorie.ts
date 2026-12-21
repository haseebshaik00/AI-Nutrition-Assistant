import {
    CalorieRequestSchema,
    CalorieResponseSchema
} from "../schemas/calorie";

import type {
    CalorieRequest,
    CalorieResponse
} from "../schemas/calorie";
import { postJson } from "./api";

export async function calculateCalories(
    data: CalorieRequest
): Promise<CalorieResponse> {

    // Validate request using Zod
    const validatedData = CalorieRequestSchema.parse(data);

    const result = await postJson("/api/calories/calculate", validatedData);
    return CalorieResponseSchema.parse(result);
}
