import { ApiError } from "./api";
import { WorkoutInputSchema, WorkoutPredictionSchema } from "../schemas/calfit";
import type { WorkoutInput, WorkoutPrediction } from "../schemas/calfit";

const baseUrl = import.meta.env.VITE_CALFIT_API_BASE_URL?.replace(/\/+$/, "") ?? "";

export async function predictWorkout(input: WorkoutInput): Promise<WorkoutPrediction> {
    const validated = WorkoutInputSchema.parse(input);
    let response: Response;
    try {
        response = await fetch(`${baseUrl}/api/calfit/predict`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(validated),
        });
    } catch {
        throw new ApiError("Could not connect to the CalFit service. Start the server on port 8001.", 0);
    }
    if (!response.ok) {
        const body = await response.json().catch(() => null);
        const detail = body && typeof body.detail === "string" ? body.detail : null;
        throw new ApiError(detail ?? "CalFit could not calculate this workout. Please try again.", response.status);
    }
    return WorkoutPredictionSchema.parse(await response.json());
}
