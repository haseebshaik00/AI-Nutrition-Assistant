export class ApiError extends Error {
    readonly status: number;
    constructor(message: string, status: number) {
        super(message);
        this.name = "ApiError";
        this.status = status;
    }
}

const baseUrl = import.meta.env.VITE_API_BASE_URL?.replace(/\/+$/, "") ?? "";

export async function postJson(path: string, body: unknown): Promise<unknown> {
    let response: Response;
    try {
        response = await fetch(`${baseUrl}${path}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
        });
    } catch {
        throw new ApiError("Could not connect to the nutrition service. Please try again.", 0);
    }

    let payload: unknown;
    try {
        payload = await response.json();
    } catch {
        throw new ApiError("The nutrition service returned an unreadable response.", response.status);
    }

    if (!response.ok) {
        const detail = typeof payload === "object" && payload !== null && "detail" in payload
            ? payload.detail : undefined;
        const message = typeof detail === "string" ? detail
            : response.status === 429 ? "Too many requests. Please try again shortly."
            : response.status === 422 ? "Please check your inputs and try again."
            : response.status === 404 ? "This plan is no longer available. Generate a new plan."
            : "The nutrition service is temporarily unavailable. Please try again.";
        throw new ApiError(message, response.status);
    }
    return payload;
}

export function errorMessage(error: unknown): string {
    if (error instanceof ApiError) return error.message;
    if (error instanceof Error && error.name === "ZodError") return "Please check your inputs and try again.";
    return "Something went wrong. Please try again.";
}
