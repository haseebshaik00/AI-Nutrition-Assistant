import { z } from "zod";

export const ActivityLevelSchema = z.enum([
    "sedentary",
    "light",
    "moderate",
    "very_active",
    "extra_active"
]);

export const CalorieRequestSchema = z.object({
    age: z.number().int().min(18).max(80),
    sex: z.enum(["male", "female"]),
    height_cm: z.number().min(120).max(220),
    weight_kg: z.number().min(50).max(200),
    activity_level: ActivityLevelSchema
});

export const CalorieResponseSchema = z.object({
    bmr: z.number().int(),
    activity_multiplier: z.number(),
    maintenance_calories: z.number().int(),
    mild_weight_loss: z.number().int().nullable(),
    gradual_weight_loss: z.number().int().nullable(),
    aggressive_weight_loss: z.number().int().nullable()
});

// Generate TypeScript types from Zod schemas
export type CalorieRequest = z.infer<typeof CalorieRequestSchema>;
export type CalorieResponse = z.infer<typeof CalorieResponseSchema>;
export type ActivityLevel = z.infer<typeof ActivityLevelSchema>;