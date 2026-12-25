import { z } from "zod";

export const WorkoutInputSchema = z.object({
    gender: z.enum(["male", "female"]),
    age: z.number().int().min(18).max(80),
    height_cm: z.number().min(140).max(200),
    weight_kg: z.number().min(40).max(120),
    duration_min: z.number().min(5).max(120),
    heart_rate_bpm: z.number().min(60).max(200),
    body_temp_c: z.number().min(35).max(41),
});

export const WorkoutPredictionSchema = z.object({
    estimate_kcal: z.number().nonnegative(),
    lower_kcal: z.number().nonnegative(),
    upper_kcal: z.number().nonnegative(),
    nominal_coverage: z.number().min(0).max(1),
    holdout_coverage: z.number().min(0).max(1),
    model: z.string(),
    training_samples: z.number().int().nonnegative(),
    calibration_samples: z.number().int().nonnegative(),
    holdout_samples: z.number().int().nonnegative(),
});

export type WorkoutInput = z.infer<typeof WorkoutInputSchema>;
export type WorkoutPrediction = z.infer<typeof WorkoutPredictionSchema>;
