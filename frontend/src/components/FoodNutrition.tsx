import { useEffect, useRef, useState } from "react";
import type { FormEvent } from "react";
import { analyzeNutrition } from "../services/nutrition";
import { errorMessage } from "../services/api";
import type { NutritionResponse } from "../schemas/nutrition";
import type { Notify } from "../App";
import ModuleIcon from "./ModuleIcon";

const amount = (value: number | null, unit: string) => value === null ? "Not available" : `${value.toFixed(2)} ${unit}`;
let initialAppleRequest: Promise<NutritionResponse> | null = null;

function analyzeInitialApple() {
    if (!initialAppleRequest) {
        initialAppleRequest = analyzeNutrition({ food_name: "Apple", weight_grams: 100 }).catch((error: unknown) => {
            initialAppleRequest = null;
            throw error;
        });
    }
    return initialAppleRequest;
}

export default function FoodNutrition({ notify }: { notify: Notify }) {
    const [foodName, setFoodName] = useState("Apple");
    const [weight, setWeight] = useState("100");
    const [result, setResult] = useState<NutritionResponse | null>(null);
    const [loading, setLoading] = useState(true);
    const requestId = useRef(0);

    useEffect(() => {
        let active = true;
        const currentRequest = ++requestId.current;
        analyzeInitialApple().then((response) => {
            if (active && currentRequest === requestId.current) setResult(response);
        }).catch((error: unknown) => {
            if (active && currentRequest === requestId.current) notify(errorMessage(error));
        }).finally(() => {
            if (active && currentRequest === requestId.current) setLoading(false);
        });
        return () => { active = false; };
    }, [notify]);

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        const currentRequest = ++requestId.current;
        setLoading(true);
        setResult(null);
        try {
            const response = await analyzeNutrition({ food_name: foodName, weight_grams: weight.trim() ? Number(weight) : undefined });
            if (currentRequest === requestId.current) setResult(response);
        } catch (error) {
            if (currentRequest === requestId.current) notify(errorMessage(error));
        } finally {
            if (currentRequest === requestId.current) setLoading(false);
        }
    }

    return <section className="module-card nutrition-card" aria-labelledby="nutrition-heading">
        <div className="section-heading"><div className="section-icon nutrition-icon"><ModuleIcon name="nutrition" /></div><div><p className="eyebrow">EXPLORE FOOD</p><h2 id="nutrition-heading">Food Nutrition Analyzer</h2></div></div>
        <p className="module-intro">Look up a food to see its nutrients and a quick explanation. Works independently of your plan.</p>
        <form className="nutrition-form" onSubmit={handleSubmit}>
            <label className="field" htmlFor="food-name">Food Name<input id="food-name" type="text" maxLength={200} required placeholder="e.g. Apple, raw" value={foodName} onChange={(e) => setFoodName(e.target.value)} /></label>
            <label className="field" htmlFor="food-weight">Weight <span>grams · optional</span><input id="food-weight" type="number" min="0.01" step="any" inputMode="decimal" placeholder="100 g default" value={weight} onChange={(e) => setWeight(e.target.value)} /></label>
            <button className="secondary-button" type="submit" disabled={loading}>{loading ? "Analyzing…" : "Analyze food"}<span aria-hidden="true">↗</span></button>
        </form>
        {loading && <div className="nutrition-loading" role="status"><span className="spinner"/> Looking up food data and insights…</div>}
        {result && <div className="nutrition-result" aria-live="polite">
            <div className="nutrition-result-head"><div><p className="eyebrow">ANALYSIS FOR {amount(result.weight_grams, "g").toUpperCase()}</p><h3>{result.matched_food}</h3><small>Requested: {result.requested_food}</small></div><div className="nutrition-calories"><strong>{amount(result.calories, "")}</strong><span>kcal</span></div></div>
            {result.fallback_used && <p className="fallback-note">Closest matching food record shown.</p>}
            <div className="nutrient-grid"><div><span>Protein</span><strong>{amount(result.protein, "g")}</strong></div><div><span>Carbs</span><strong>{amount(result.carbohydrates, "g")}</strong></div><div><span>Fat</span><strong>{amount(result.fat, "g")}</strong></div><div><span>Fiber</span><strong>{amount(result.fiber, "g")}</strong></div></div>
            <div className="nutrition-details"><h4>Top Nutrients</h4>{result.top_nutrients.length === 0 ? <p>Not available for this food.</p> : <ul>{result.top_nutrients.map((item) => <li key={item.name}><span>{item.name}</span><strong>{amount(item.amount, item.unit)}{item.percent_daily_value !== null && <small> · {amount(item.percent_daily_value, "%")} DV</small>}</strong></li>)}</ul>}</div>
            <div className="insight-box"><h4>Nutrition insights</h4><ul><li>{result.analysis.benefit_1}</li><li>{result.analysis.benefit_2}</li></ul><p>{result.analysis.weight_management_note}</p></div>
            <p className="source-note">Source: USDA FoodData Central · {result.data_source === "usda_local" ? "local dataset" : "live data"} · FDC ID {result.fdc_id}. Insights are AI-generated.</p>
        </div>}
    </section>;
}
