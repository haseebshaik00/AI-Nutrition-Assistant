import { useState } from "react";
import type { FormEvent } from "react";

import { calculateCalories } from "../services/calorie";

import type {
    CalorieRequest,
    CalorieResponse,
    ActivityLevel
} from "../schemas/calorie";

import "./CalorieCalculator.css";


export default function CalorieCalculator() {

    // Form state
    const [age, setAge] = useState("");
    const [sex, setSex] = useState<"male" | "female">("male");
    const [height, setHeight] = useState("");
    const [weight, setWeight] = useState("");

    const [activity, setActivity] =
        useState<ActivityLevel>("moderate");

    // API state
    const [result, setResult] =
        useState<CalorieResponse | null>(null);

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    // Handle form submission
    async function handleSubmit(e: FormEvent<HTMLFormElement>) {

        e.preventDefault();

        setLoading(true);
        setError("");
        setResult(null);

        try {
            const request: CalorieRequest = {
                age: Number(age),
                sex: sex,
                height_cm: Number(height),
                weight_kg: Number(weight),
                activity_level: activity
            };

            const response = await calculateCalories(request);

            setResult(response);

        } catch (err) {
            setError(
                err instanceof Error
                    ? err.message
                    : "Something went wrong"
            );

        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="calorie-calculator">

            <h2>Calorie Calculator</h2>

            <form onSubmit={handleSubmit}>

                <label>Age</label>
                <input
                    type="number"
                    value={age}
                    onChange={e => setAge(e.target.value)}
                    min={18}
                    max={80}
                    required
                />

                <label>Sex</label>
                <select
                    value={sex}
                    onChange={e => setSex(
                        e.target.value as "male" | "female"
                    )}
                >
                    <option value="male">Male</option>
                    <option value="female">Female</option>
                </select>

                <label>Height (cm)</label>
                <input
                    type="number"
                    value={height}
                    onChange={e => setHeight(e.target.value)}
                    step="any"
                    required
                />

                <label>Weight (kg)</label>
                <input
                    type="number"
                    value={weight}
                    onChange={e => setWeight(e.target.value)}
                    step="any"
                    required
                />

                <label>Activity Level</label>
                <select
                    value={activity}
                    onChange={e => setActivity(
                        e.target.value as ActivityLevel
                    )}
                >
                    <option value="sedentary">Sedentary</option>
                    <option value="light">Lightly Active</option>
                    <option value="moderate">Moderately Active</option>
                    <option value="very_active">Very Active</option>
                    <option value="extra_active">Extra Active</option>
                </select>

                <button type="submit" disabled={loading}>
                    {loading ? "Calculating..." : "Calculate"}
                </button>

            </form>

            {error && <p className="error">{error}</p>}

            {result && (
                <div className="calorie-results">

                    <h3>Your Results</h3>

                    <p>Estimated BMR: {result.bmr} kcal/day</p>

                    <p>
                        Activity Multiplier:
                        {" "}{result.activity_multiplier}
                    </p>

                    <p>
                        Maintenance Calories:
                        {" "}{result.maintenance_calories} kcal/day
                    </p>

                    <small>
                        Estimated energy requirements for adults.
                        Not a prescribed dietary target.
                    </small>

                </div>
            )}

        </div>
    );
}