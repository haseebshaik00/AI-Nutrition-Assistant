import { useState } from "react";
import type { FormEvent } from "react";
import type { CalorieRequest, CalorieResponse } from "../schemas/calorie";
import type { DietPlanResponse, Target } from "../schemas/diet";
import { adjustDietPlan, generateDietPlan } from "../services/diet";
import { errorMessage } from "../services/api";
import type { Notify } from "../App";

type Props = {
    calculation: { demographics: CalorieRequest; result: CalorieResponse } | null;
    notify: Notify;
};
const targets: { key: Target; title: string; hint: string }[] = [
    { key: "maintenance", title: "Maintenance", hint: "Stay balanced" },
    { key: "mild_weight_loss", title: "Mild loss", hint: "Gentle pace" },
    { key: "gradual_weight_loss", title: "Gradual loss", hint: "Steady progress" },
    { key: "aggressive_weight_loss", title: "Aggressive loss", hint: "Only when eligible" },
];
const number = (value: number) => value.toFixed(2);
const generationSteps = [
    "Analyzing dietary preferences",
    "Calculating energy requirements",
    "Retrieving food nutrition",
    "Structuring meal plans",
    "Optimizing food portions",
];

function displayFoodName(name: string): string {
    const parts = name.split(",").map((part) => part.trim()).filter(Boolean);
    if (parts.length < 3) return name;
    const shortened = parts.slice(0, 2).filter((part) => !/^(?:raw|cooked|whole|meat only)$/i.test(part));
    const preparation = parts.slice(2).find((part) => /^(?:raw|roasted|baked|boiled|steamed|grilled|fried|hard-boiled)$/i.test(part));
    if (preparation) shortened.push(preparation);
    return shortened.join(", ") || parts[0];
}

export default function DietPlan({ calculation, notify }: Props) {
    const [preferences, setPreferences] = useState("");
    const [plan, setPlan] = useState<DietPlanResponse | null>(null);
    const [generating, setGenerating] = useState(false);
    const [adjusting, setAdjusting] = useState(false);

    async function generate(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        if (!calculation || generating || adjusting) return;
        setGenerating(true);
        try {
            const response = await generateDietPlan(calculation.demographics, preferences);
            setPlan(response);
        } catch (error) {
            notify(errorMessage(error));
        } finally {
            setGenerating(false);
        }
    }

    async function selectTarget(target: Target) {
        if (!plan || adjusting || generating || target === plan.selected_target || plan.available_targets[target] === undefined) return;
        setAdjusting(true);
        try {
            const response = await adjustDietPlan(plan.plan_id, target);
            setPlan(response);
        } catch (error) {
            // Keep the last successful plan and selection visible.
            notify(errorMessage(error));
        } finally {
            setAdjusting(false);
        }
    }

    return <section className="module-card diet-card" aria-labelledby="diet-heading">
        <div className="section-heading">
            <div className="section-icon amber-icon" aria-hidden="true">✦</div>
            <div><p className="eyebrow">MADE FOR YOU</p><h2 id="diet-heading">AI-powered diet plan</h2></div>
        </div>
        <p className="module-intro">Describe how you like to eat. Your plan uses your calculated profile.</p>
        <form onSubmit={generate} className="diet-form">
            <label className="field" htmlFor="preferences">Dietary preferences <span>optional</span></label>
            <textarea id="preferences" value={preferences} onChange={(e) => setPreferences(e.target.value)}
                placeholder="e.g. Mediterranean meals, vegetarian, no peanuts, 3 meals a day…"
                rows={3} disabled={!calculation || generating || adjusting} />
            <p className="field-help">Include cuisines, restrictions, allergies, or meal patterns. Allergy-specific plans may be unavailable.</p>
            <button type="submit" className="primary-button" disabled={!calculation || generating || adjusting}>
                {generating ? "Creating your plan…" : "Generate diet plan"}<span aria-hidden="true">→</span>
            </button>
        </form>
        {!calculation && <div className="locked-state" role="status"><div className="lock-icon" aria-hidden="true">◎</div><strong>Your plan starts with your numbers</strong><p>Complete the calorie calculator to unlock this space.</p></div>}
        {generating && <div className="plan-loading" role="status" aria-label="Generating diet plan"><div className="loading-top"><span className="spinner" /> Building your personalized plan…</div><p>Plan generation includes:</p><ul className="generation-steps">{generationSteps.map((step) => <li key={step}>{step}</li>)}</ul></div>}
        {calculation && !plan && !generating && <div className="ready-state"><span aria-hidden="true">✧</span><strong>Ready when you are</strong><p>Your calorie estimate is set. Add your preferences or generate a balanced plan.</p></div>}
        {plan && <div className="plan-output" aria-live="polite">
            <div className="plan-divider" />
            <div className="plan-title-row"><div><p className="eyebrow">YOUR DAILY PLAN</p><h3>Choose a calorie target</h3></div><span className="draft-pill">Informational draft</span></div>
            <p className="target-help">Available options are checked against your profile and this plan.</p>
            <div className="target-grid" role="group" aria-label="Calorie target">
                {targets.map(({ key, title, hint }) => {
                    const value = plan.available_targets[key];
                    const available = value !== undefined;
                    return <button key={key} type="button" className={`target-card ${plan.selected_target === key ? "selected" : ""}`}
                        disabled={!available || generating || adjusting} aria-pressed={plan.selected_target === key}
                        onClick={() => selectTarget(key)} title={!available ? "Unavailable for this plan" : undefined}>
                        <span className="target-radio" aria-hidden="true"/><strong>{title}</strong><small>{available ? hint : "Unavailable"}</small><b>{available ? `${number(value)} kcal` : "—"}</b>
                    </button>;
                })}
            </div>
            {adjusting && <p className="adjusting-status" role="status"><span className="spinner"/> Adjusting portions…</p>}
            <div className="day-summary"><div><p className="eyebrow">DAILY TOTAL</p><strong>{number(plan.meal_plan.totals.calories)} <small>kcal</small></strong><span>Target {number(plan.meal_plan.target_calories)} kcal</span></div><div className="summary-macros"><span>Protein <b>{number(plan.meal_plan.totals.protein)} g</b></span><span>Carbs <b>{number(plan.meal_plan.totals.carbohydrates)} g</b></span><span>Fat <b>{number(plan.meal_plan.totals.fat)} g</b></span><span>Fiber <b>{number(plan.meal_plan.totals.fiber)} g</b></span></div></div>
            <div className="macro-section"><h4>Macro distribution</h4><div className="macro-distribution-row"><div className="macro-bar" role="img" aria-label={`Protein ${number(plan.meal_plan.macro_percentages.protein ?? 0)}%, carbohydrates ${number(plan.meal_plan.macro_percentages.carbohydrates ?? 0)}%, fat ${number(plan.meal_plan.macro_percentages.fat ?? 0)}%`}><span style={{ width: `${plan.meal_plan.macro_percentages.protein ?? 0}%` }} /><span style={{ width: `${plan.meal_plan.macro_percentages.carbohydrates ?? 0}%` }} /><span style={{ width: `${plan.meal_plan.macro_percentages.fat ?? 0}%` }} /></div><div className="macro-legend"><span>● Protein {number(plan.meal_plan.macro_percentages.protein ?? 0)}%</span><span>● Carbs {number(plan.meal_plan.macro_percentages.carbohydrates ?? 0)}%</span><span>● Fat {number(plan.meal_plan.macro_percentages.fat ?? 0)}%</span></div></div></div>
            <h4 className="meal-list-title">Your meals</h4>
            <div className="meal-results"><div className="meal-list">{plan.meal_plan.meals.map((meal, index) => {
                const totals = meal.foods.reduce((sum, food) => ({ calories: sum.calories + food.calories, protein: sum.protein + food.protein, carbohydrates: sum.carbohydrates + food.carbohydrates, fat: sum.fat + food.fat, fiber: sum.fiber + food.fiber }), { calories: 0, protein: 0, carbohydrates: 0, fat: 0, fiber: 0 });
                return <article className="meal-card" key={`${meal.meal_name}-${index}`}><div className="meal-heading"><div><span className="meal-number">{String(index + 1).padStart(2, "0")}</span><h5>{meal.meal_name}</h5></div><strong>{number(totals.calories)} kcal</strong></div><div className="food-list">{meal.foods.map((food) => <div className="food-row" key={food.food_index}><div><strong title={food.food_name}>{displayFoodName(food.food_name)}</strong><span>{number(food.weight_grams)} g serving</span></div><div><b>{number(food.calories)} kcal</b><small>P {number(food.protein)} · C {number(food.carbohydrates)} · F {number(food.fat)} g</small></div></div>)}</div><div className="meal-footer">Meal total <strong>P {number(totals.protein)} g · C {number(totals.carbohydrates)} g · F {number(totals.fat)} g · Fiber {number(totals.fiber)} g</strong></div></article>;
            })}</div><p className="plan-disclaimer">This is an unvalidated informational draft. Review allergies and individual needs with a qualified professional.</p></div>
        </div>}
    </section>;
}
