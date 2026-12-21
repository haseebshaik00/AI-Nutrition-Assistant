import { z } from "zod";
import { CalorieRequestSchema } from "./calorie";

export const TargetSchema = z.enum([
    "maintenance", "mild_weight_loss", "gradual_weight_loss", "aggressive_weight_loss",
]);
const NutrientTotalsSchema = z.object({
    calories: z.number(), protein: z.number(), carbohydrates: z.number(),
    fat: z.number(), fiber: z.number(),
});
const FoodSchema = NutrientTotalsSchema.extend({
    food_index: z.number().int(), food_name: z.string(), fdc_id: z.number().int(),
    data_source: z.string(), weight_grams: z.number(),
});
const MealSchema = z.object({ meal_name: z.string(), foods: z.array(FoodSchema) });

export const DietPlanRequestSchema = z.object({
    demographics: CalorieRequestSchema,
    preferences_text: z.string(),
});
export const DietPlanResponseSchema = z.object({
    plan_id: z.string(),
    selected_target: TargetSchema,
    available_targets: z.partialRecord(TargetSchema, z.number()),
    meal_plan: z.object({
        target_calories: z.number(), meals: z.array(MealSchema),
        totals: NutrientTotalsSchema,
        macro_percentages: z.record(z.string(), z.number()),
    }),
    calorie_result: z.record(z.string(), z.number().nullable()),
    status: z.literal("unvalidated_draft"),
});

export type Target = z.infer<typeof TargetSchema>;
export type DietPlanResponse = z.infer<typeof DietPlanResponseSchema>;
