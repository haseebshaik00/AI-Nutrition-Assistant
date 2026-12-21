import { useState } from "react";
import type { FormEvent } from "react";
import { calculateCalories } from "../services/calorie";
import { errorMessage } from "../services/api";
import type { CalorieRequest, CalorieResponse, ActivityLevel } from "../schemas/calorie";
import type { Notify } from "../App";

type Props = {
    onCalculated: (demographics: CalorieRequest, result: CalorieResponse) => void;
    onInvalidated: () => void;
    notify: Notify;
};

export default function CalorieCalculator({ onCalculated, onInvalidated, notify }: Props) {
    const [age, setAge] = useState("");
    const [sex, setSex] = useState<"male" | "female">("female");
    const [height, setHeight] = useState("");
    const [weight, setWeight] = useState("");
    const [activity, setActivity] = useState<ActivityLevel>("moderate");
    const [result, setResult] = useState<CalorieResponse | null>(null);
    const [loading, setLoading] = useState(false);

    function changed(setter: (value: string) => void, value: string) {
        setter(value);
        setResult(null);
        onInvalidated();
    }

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        setLoading(true);
        setResult(null);
        onInvalidated();
        const demographics: CalorieRequest = {
            age: Number(age), sex, height_cm: Number(height),
            weight_kg: Number(weight), activity_level: activity,
        };
        try {
            const response = await calculateCalories(demographics);
            setResult(response);
            onCalculated(demographics, response);
        } catch (error) {
            notify(errorMessage(error));
        } finally {
            setLoading(false);
        }
    }

    return (
        <section className="module-card calorie-card" aria-labelledby="calorie-heading">
            <div className="section-heading">
                <div className="section-icon green-icon" aria-hidden="true">◉</div>
                <div><p className="eyebrow">START HERE</p><h2 id="calorie-heading">Calorie calculator</h2></div>
            </div>
            <p className="module-intro">Get a daily energy estimate to unlock your personalized plan.</p>
            <form onSubmit={handleSubmit} className="form-grid">
                <label className="field">Age <span>years</span>
                    <input type="number" inputMode="numeric" min="18" max="80" required value={age} onChange={(e) => changed(setAge, e.target.value)} placeholder="e.g. 28" />
                </label>
                <label className="field">Sex
                    <select value={sex} onChange={(e) => changed((value) => setSex(value as "male" | "female"), e.target.value)}><option value="female">Female</option><option value="male">Male</option></select>
                </label>
                <label className="field">Height <span>cm</span>
                    <input type="number" inputMode="decimal" min="120" max="220" step="any" required value={height} onChange={(e) => changed(setHeight, e.target.value)} placeholder="e.g. 165" />
                </label>
                <label className="field">Weight <span>kg</span>
                    <input type="number" inputMode="decimal" min="50" max="200" step="any" required value={weight} onChange={(e) => changed(setWeight, e.target.value)} placeholder="e.g. 68" />
                </label>
                <label className="field activity-field">Activity level
                    <select value={activity} onChange={(e) => changed((value) => setActivity(value as ActivityLevel), e.target.value)}>
                        <option value="sedentary">Sedentary · little exercise</option>
                        <option value="light">Lightly active · 1–3 days / week</option>
                        <option value="moderate">Moderately active · 3–5 days / week</option>
                        <option value="very_active">Very active · 6–7 days / week</option>
                        <option value="extra_active">Extra active · intense activity</option>
                    </select>
                </label>
                <button className="primary-button calorie-submit" type="submit" disabled={loading}>{loading ? "Calculating…" : "Calculate my calories"}<span aria-hidden="true">→</span></button>
            </form>
            {result && <div className="calorie-result" aria-live="polite">
                <div className="calorie-result-grid">
                    {([
                        ["Estimated maintenance", result.maintenance_calories],
                        ["Mild weight loss", result.mild_weight_loss],
                        ["Gradual weight loss", result.gradual_weight_loss],
                        ["Aggressive weight loss", result.aggressive_weight_loss],
                    ] as const).map(([label, calories]) => <div className="calorie-estimate-card" key={label}>
                        <p className="result-label">{label}</p>
                        <div className="calorie-estimate-value">
                            <strong>{calories === null ? "Unavailable" : calories.toLocaleString()}</strong>
                            {calories !== null && <span>kcal / day</span>}
                        </div>
                    </div>)}
                </div>
                <small>Estimates only. Plan target availability is checked after generation.</small>
            </div>}
        </section>
    );
}
