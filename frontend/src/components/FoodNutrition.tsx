import { useState } from "react";
import type { FormEvent } from "react";

import { analyzeNutrition } from "../services/nutrition";

import type {
    NutritionRequestInput,
    NutritionResponse
} from "../schemas/nutrition";

import "./FoodNutrition.css";


// Display missing nutrients as unavailable rather than zero.
function formatAmount(value: number | null, unit: string): string {
    return value !== null
        ? `${value.toLocaleString()} ${unit}`
        : "Not available";
}


export default function FoodNutrition() {

    // Form state
    const [foodName, setFoodName] = useState("");
    const [weight, setWeight] = useState("");

    // API state
    const [result, setResult] =
        useState<NutritionResponse | null>(null);

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    // Handle form submission
    async function handleSubmit(e: FormEvent<HTMLFormElement>) {

        e.preventDefault();

        setLoading(true);
        setError("");
        setResult(null);

        try {
            const request: NutritionRequestInput = {
                food_name: foodName,
                weight_grams: weight.trim()
                    ? Number(weight)
                    : undefined
            };

            const response = await analyzeNutrition(request);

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
        <main className="nutrition-page">

            <h2>Food Nutrition Analyzer</h2>

            <form
                className="nutrition-form"
                onSubmit={handleSubmit}
            >

                <label htmlFor="food-name">Food Name</label>

                <input
                    id="food-name"
                    type="text"
                    placeholder="e.g. Grilled chicken breast"
                    value={foodName}
                    onChange={e => setFoodName(e.target.value)}
                    maxLength={200}
                    required
                />

                <label htmlFor="food-weight">Weight (grams)</label>

                <input
                    id="food-weight"
                    type="number"
                    placeholder="100 g by default"
                    value={weight}
                    onChange={e => setWeight(e.target.value)}
                    min={0.01}
                    step="any"
                />

                <button type="submit" disabled={loading}>
                    {loading ? "Analyzing..." : "Analyze Nutrition"}
                </button>

            </form>

            {loading && (
                <p role="status">Searching and analyzing food data...</p>
            )}

            {error && (
                <p className="nutrition-error" role="alert">
                    {error}
                </p>
            )}

            {result && (
                <section className="nutrition-results">

                    {/* Food identification */}
                    <div className="nutrition-header">

                        <h3>{result.matched_food}</h3>

                        <p>Quantity: {result.weight_grams} g</p>

                        <small>Requested: {result.requested_food}</small>

                    </div>

                    {/* Fallback information */}
                    {result.fallback_used && (
                        <p className="nutrition-warning">
                            An exact match was unavailable.
                            Showing the closest matching food record.
                        </p>
                    )}

                    {/* Calories */}
                    <div className="nutrition-energy">

                        <span>Calories</span>

                        <strong>
                            {formatAmount(result.calories, "kcal")}
                        </strong>

                    </div>

                    {/* Macronutrients */}
                    <div className="nutrition-macros">

                        <div className="nutrient-card">
                            <span>Protein</span>
                            <strong>
                                {formatAmount(result.protein, "g")}
                            </strong>
                        </div>

                        <div className="nutrient-card">
                            <span>Carbohydrates</span>
                            <strong>
                                {formatAmount(result.carbohydrates, "g")}
                            </strong>
                        </div>

                        <div className="nutrient-card">
                            <span>Fat</span>
                            <strong>
                                {formatAmount(result.fat, "g")}
                            </strong>
                        </div>

                    </div>

                    {/* Dietary fiber */}
                    <div className="nutrition-fiber">
                        <span>Dietary Fiber</span>
                        <strong>
                            {formatAmount(result.fiber, "g")}
                        </strong>
                    </div>

                    {/* Top micronutrients */}
                    <h3>Noteworthy Micronutrients</h3>

                    {result.top_nutrients.length === 0 && (
                        <p>Micronutrient data unavailable.</p>
                    )}

                    {result.top_nutrients.map((nutrient) => (

                        <div
                            className="micronutrient"
                            key={nutrient.name}
                        >

                            <div className="micronutrient-heading">

                                <strong>{nutrient.name}</strong>

                                <span>
                                    {nutrient.amount} {nutrient.unit}
                                </span>

                            </div>

                            {nutrient.percent_daily_value !== null && (
                                <>
                                    <progress
                                        max={100}
                                        value={Math.min(
                                            100,
                                            nutrient.percent_daily_value
                                        )}
                                        aria-label={`${nutrient.name} Daily Value`}
                                    />

                                    <small>
                                        {nutrient.percent_daily_value}%
                                        {" "}Daily Value
                                    </small>
                                </>
                            )}

                        </div>

                    ))}

                    {/* AI-generated benefits */}
                    <div className="nutrition-insights">

                        <h3>Nutritional Benefits</h3>

                        <ul>
                            <li>{result.analysis.benefit_1}</li>
                            <li>{result.analysis.benefit_2}</li>
                        </ul>

                    </div>

                    {/* AI-generated context */}
                    <div className="nutrition-recommendation">

                        <h3>Recommendation</h3>

                        <p>
                            {result.analysis.weight_management_note}
                        </p>

                    </div>

                    {/* Data attribution */}
                    <footer className="nutrition-source">

                        <p>
                            Source: USDA FoodData Central
                            {" "}(FDC ID: {result.fdc_id})
                        </p>

                        <small>
                            Nutritional explanations are AI-generated.
                            Food composition values are estimates,
                            not personalized dietary prescriptions.
                        </small>

                    </footer>

                </section>
            )}

        </main>
    );
}