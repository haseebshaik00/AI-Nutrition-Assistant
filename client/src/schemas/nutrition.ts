import { z } from "zod";

// User request schema
export const NutritionRequestSchema = z.object({
    food_name: z.string().trim().min(1).max(200),
    weight_grams: z.number().positive().default(100)
});

// Individual micronutrient schema
export const NutrientAmountSchema = z.object({
    name: z.string(),
    amount: z.number(),
    unit: z.string(),
    percent_daily_value: z.number().nullable()
});

// AI-generated nutritional analysis
export const FoodAnalysisSchema = z.object({
    benefit_1: z.string(),
    benefit_2: z.string(),
    weight_management_note: z.string()
});

// Complete API response schema
export const NutritionResponseSchema = z.object({
    requested_food: z.string(),
    matched_food: z.string(),
    fdc_id: z.number().int(),
    weight_grams: z.number(),
    fallback_used: z.boolean(),
    data_source: z.enum(["usda_api", "usda_local"]),

    calories: z.number().nullable(),
    protein: z.number().nullable(),
    carbohydrates: z.number().nullable(),
    fat: z.number().nullable(),
    fiber: z.number().nullable(),

    top_nutrients: z.array(NutrientAmountSchema),
    analysis: FoodAnalysisSchema
});

// Generate TypeScript types from Zod schemas
export type NutritionRequestInput =
    z.input<typeof NutritionRequestSchema>;

export type NutritionRequest =
    z.infer<typeof NutritionRequestSchema>;

export type NutritionResponse =
    z.infer<typeof NutritionResponseSchema>;

export type NutrientAmount =
    z.infer<typeof NutrientAmountSchema>;

export type FoodAnalysis =
    z.infer<typeof FoodAnalysisSchema>;
