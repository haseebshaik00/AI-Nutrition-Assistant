import { useLayoutEffect, useRef, useState } from "react";
import type { FormEvent, KeyboardEvent, PointerEvent } from "react";
import type { CalorieRequest, CalorieResponse } from "../schemas/calorie";
import type { DietPlanResponse, Target } from "../schemas/diet";
import { adjustDietPlan, generateDietPlan } from "../services/diet";
import { errorMessage } from "../services/api";
import type { Notify } from "../App";
import ModuleIcon from "./ModuleIcon";

type Props = {
    calculation: { demographics: CalorieRequest; result: CalorieResponse } | null;
    notify: Notify;
};
const targets: { key: Target; title: string }[] = [
    { key: "maintenance", title: "Maintenance" },
    { key: "mild_weight_loss", title: "Mild loss" },
    { key: "gradual_weight_loss", title: "Gradual loss" },
    { key: "aggressive_weight_loss", title: "Aggressive loss" },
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

function moveMealTab(event: KeyboardEvent<HTMLButtonElement>, index: number, count: number, select: (index: number) => void) {
    const next = event.key === "ArrowRight" ? (index + 1) % count
        : event.key === "ArrowLeft" ? (index - 1 + count) % count
        : event.key === "Home" ? 0
        : event.key === "End" ? count - 1 : null;
    if (next === null) return;
    event.preventDefault();
    select(next);
    event.currentTarget.parentElement?.querySelectorAll<HTMLButtonElement>('[role="tab"]')[next]?.focus();
}

export default function DietPlan({ calculation, notify }: Props) {
    const [preferences, setPreferences] = useState("");
    const [plan, setPlan] = useState<DietPlanResponse | null>(null);
    const [generating, setGenerating] = useState(false);
    const [adjusting, setAdjusting] = useState(false);
    const [activeMealIndex, setActiveMealIndex] = useState(0);
    const mealResultsRef = useRef<HTMLDivElement>(null);
    const [scrollThumb, setScrollThumb] = useState({ visible: false, height: 0, top: 0 });

    const meals = plan?.meal_plan.meals ?? [];
    const selectedMealIndex = Math.min(activeMealIndex, Math.max(0, meals.length - 1));
    const selectedMeal = meals[selectedMealIndex];
    const selectedMealTotals = selectedMeal?.foods.reduce((sum, food) => ({
        calories: sum.calories + food.calories,
        protein: sum.protein + food.protein,
        carbohydrates: sum.carbohydrates + food.carbohydrates,
        fat: sum.fat + food.fat,
        fiber: sum.fiber + food.fiber,
    }), { calories: 0, protein: 0, carbohydrates: 0, fat: 0, fiber: 0 });

    useLayoutEffect(() => {
        const results = mealResultsRef.current;
        if (!results) return;
        const update = () => {
            const viewport = results.clientHeight;
            const overflow = results.scrollHeight - viewport;
            const visible = overflow > 1;
            const height = visible ? Math.max(30, viewport * viewport / results.scrollHeight) : 0;
            const top = visible ? results.scrollTop / overflow * (viewport - height) : 0;
            setScrollThumb((current) => current.visible === visible && current.height === height && current.top === top
                ? current : { visible, height, top });
        };
        const observer = new ResizeObserver(update);
        observer.observe(results);
        if (results.firstElementChild) observer.observe(results.firstElementChild);
        results.addEventListener("scroll", update);
        window.addEventListener("resize", update);
        update();
        return () => {
            observer.disconnect();
            results.removeEventListener("scroll", update);
            window.removeEventListener("resize", update);
        };
    }, [plan, selectedMealIndex]);

    function moveMealScroll(event: PointerEvent<HTMLDivElement>) {
        const results = mealResultsRef.current;
        if (!results || !scrollThumb.visible) return;
        const track = event.currentTarget;
        const bounds = track.getBoundingClientRect();
        const thumbRange = bounds.height - scrollThumb.height;
        if (thumbRange <= 0) return;
        const position = Math.min(thumbRange, Math.max(0, event.clientY - bounds.top - scrollThumb.height / 2));
        results.scrollTop = position / thumbRange * (results.scrollHeight - results.clientHeight);
    }

    async function generate(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        if (!calculation || generating || adjusting) return;
        setGenerating(true);
        try {
            const response = await generateDietPlan(calculation.demographics, preferences);
            setPlan(response);
            setActiveMealIndex(0);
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
            <div className="section-icon diet-icon"><ModuleIcon name="diet" /></div>
            <div><p className="eyebrow">MADE FOR YOU</p><h2 id="diet-heading">AI-Agent Driven Diet Plan</h2></div>
        </div>
        <p className="module-intro">Describe how you like to eat. Your plan uses your calculated profile.</p>
        <form onSubmit={generate} className="diet-form">
            <label className="field" htmlFor="preferences">Dietary Preferences <span>optional</span></label>
            <textarea id="preferences" value={preferences} onChange={(e) => setPreferences(e.target.value)}
                placeholder="e.g. Mediterranean meals, vegetarian, no peanuts, 3 meals a day…"
                rows={2} disabled={!calculation || generating || adjusting} />
            <p className="field-help">Include cuisines, restrictions, allergies, or meal patterns. Allergy-specific plans may be unavailable.</p>
            <button type="submit" className="primary-button" disabled={!calculation || generating || adjusting}>
                {generating ? "Creating your plan…" : "Generate diet plan"}<span aria-hidden="true">→</span>
            </button>
        </form>
        {!calculation && <div className="locked-state" role="status"><div className="lock-icon" aria-hidden="true">◎</div><strong>Your plan starts with your numbers...</strong><p>Complete the calorie calculator to unlock this space!</p></div>}
        {generating && <div className="plan-loading" role="status" aria-label="Generating diet plan"><div className="loading-top"><span className="spinner" /> Building your personalized plan…</div><p>Plan generation includes:</p><ul className="generation-steps">{generationSteps.map((step) => <li key={step}>{step}</li>)}</ul></div>}
        {calculation && !plan && !generating && <div className="ready-state"><span aria-hidden="true">✧</span><strong>Ready when you are</strong><p>Your calorie estimate is set. Add your preferences or generate a balanced plan.</p></div>}
        {plan && <div className="plan-output" aria-live="polite">
            <div className="plan-divider" />
            <div className="plan-title-row"><p className="eyebrow">YOUR DAILY PLAN</p><span className="draft-pill">Informational draft</span></div>
            <div className="target-control"><label htmlFor="calorie-target">Calorie target</label><select id="calorie-target" value={plan.selected_target}
                onChange={(event) => { void selectTarget(event.target.value as Target); }} disabled={generating || adjusting}>
                {targets.map(({ key, title }) => {
                    const value = plan.available_targets[key];
                    const available = value !== undefined;
                    const estimate = plan.calorie_result[key === "maintenance" ? "maintenance_calories" : key];
                    const displayedCalories = available ? value : estimate;
                    return <option key={key} value={key} disabled={!available}>
                        {title} · {typeof displayedCalories === "number" && Number.isFinite(displayedCalories) ? `${number(displayedCalories)} kcal` : "—"}{available ? "" : " (unavailable)"}
                    </option>;
                })}
            </select></div>
            {adjusting && <p className="adjusting-status" role="status"><span className="spinner"/> Adjusting portions…</p>}
            <div className="day-summary"><div><p className="eyebrow">DAILY TOTAL</p><strong>{number(plan.meal_plan.totals.calories)} <small>kcal</small></strong><span>Target {number(plan.meal_plan.target_calories)} kcal</span></div><div className="summary-macros"><span>Protein <b>{number(plan.meal_plan.totals.protein)} g</b></span><span>Carbs <b>{number(plan.meal_plan.totals.carbohydrates)} g</b></span><span>Fat <b>{number(plan.meal_plan.totals.fat)} g</b></span><span>Fiber <b>{number(plan.meal_plan.totals.fiber)} g</b></span></div></div>
            <div className="macro-section"><h4>Macro distribution</h4><div className="macro-distribution-row"><div className="macro-bar" role="img" aria-label={`Protein ${number(plan.meal_plan.macro_percentages.protein ?? 0)}%, carbohydrates ${number(plan.meal_plan.macro_percentages.carbohydrates ?? 0)}%, fat ${number(plan.meal_plan.macro_percentages.fat ?? 0)}%`}><span style={{ width: `${plan.meal_plan.macro_percentages.protein ?? 0}%` }} /><span style={{ width: `${plan.meal_plan.macro_percentages.carbohydrates ?? 0}%` }} /><span style={{ width: `${plan.meal_plan.macro_percentages.fat ?? 0}%` }} /></div><div className="macro-legend"><span>● Protein {number(plan.meal_plan.macro_percentages.protein ?? 0)}%</span><span>● Carbs {number(plan.meal_plan.macro_percentages.carbohydrates ?? 0)}%</span><span>● Fat {number(plan.meal_plan.macro_percentages.fat ?? 0)}%</span></div></div></div>
            <h4 className="meal-list-title">Your meals</h4>
            <div className="meal-tabs" role="tablist" aria-label="Meals">
                {meals.map((meal, index) => <button key={`${meal.meal_name}-${index}`} id={`meal-tab-${index}`} type="button" role="tab"
                    aria-selected={selectedMealIndex === index} aria-controls="meal-panel" tabIndex={selectedMealIndex === index ? 0 : -1}
                    onClick={() => setActiveMealIndex(index)} onKeyDown={(event) => moveMealTab(event, index, meals.length, setActiveMealIndex)}>
                    <span className="meal-tab-number">{String(index + 1).padStart(2, "0")}</span>{meal.meal_name}
                </button>)}
            </div>
            {selectedMeal && selectedMealTotals && <div className="meal-scroll-shell">
                <div ref={mealResultsRef} key={`${plan.plan_id}-${plan.selected_target}-${selectedMealIndex}`} id="meal-panel"
                    className="meal-results" role="tabpanel" aria-labelledby={`meal-tab-${selectedMealIndex}`} tabIndex={0}>
                    <div className="meal-scroll-content">
                        <article className="meal-card"><div className="meal-heading"><div><span className="meal-number">{String(selectedMealIndex + 1).padStart(2, "0")}</span><h5>{selectedMeal.meal_name}</h5></div><strong>{number(selectedMealTotals.calories)} kcal</strong></div><div className="food-list">{selectedMeal.foods.map((food) => <div className="food-row" key={food.food_index}><div><strong title={food.food_name}>{displayFoodName(food.food_name)}</strong><span>{number(food.weight_grams)} g serving</span></div><div><b>{number(food.calories)} kcal</b><small>P {number(food.protein)} · C {number(food.carbohydrates)} · F {number(food.fat)} g</small></div></div>)}</div><div className="meal-footer">Meal total <strong>P {number(selectedMealTotals.protein)} g · C {number(selectedMealTotals.carbohydrates)} g · F {number(selectedMealTotals.fat)} g · Fiber {number(selectedMealTotals.fiber)} g</strong></div></article>
                        <p className="plan-disclaimer">This is an unvalidated informational draft. Review allergies and individual needs with a qualified professional.</p>
                    </div>
                </div>
                {scrollThumb.visible && <div className="meal-scroll-track" aria-hidden="true"
                    onPointerDown={(event) => { event.currentTarget.setPointerCapture(event.pointerId); moveMealScroll(event); }}
                    onPointerMove={(event) => { if (event.currentTarget.hasPointerCapture(event.pointerId)) moveMealScroll(event); }}
                    onPointerUp={(event) => event.currentTarget.releasePointerCapture(event.pointerId)}>
                    <span className="meal-scroll-thumb" style={{ height: scrollThumb.height, transform: `translateY(${scrollThumb.top}px)` }} />
                </div>}
            </div>}
        </div>}
    </section>;
}
