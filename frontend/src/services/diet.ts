import type { CalorieRequest } from "../schemas/calorie";
import { DietPlanRequestSchema, DietPlanResponseSchema } from "../schemas/diet";
import type { DietPlanResponse, Target } from "../schemas/diet";
import { postJson } from "./api";

export async function generateDietPlan(
    demographics: CalorieRequest, preferencesText: string,
): Promise<DietPlanResponse> {
    const request = DietPlanRequestSchema.parse({ demographics, preferences_text: preferencesText });
    return DietPlanResponseSchema.parse(await postJson("/api/diet/generate", request));
}

export async function adjustDietPlan(planId: string, selectedTarget: Target): Promise<DietPlanResponse> {
    return DietPlanResponseSchema.parse(await postJson("/api/diet/adjust", {
        plan_id: planId, selected_target: selectedTarget,
    }));
}
