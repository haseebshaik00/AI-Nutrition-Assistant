import { useRef, useState } from "react";
import type { FormEvent } from "react";
import { calculateCalories } from "../services/calorie";
import { errorMessage } from "../services/api";
import type { CalorieRequest, CalorieResponse, ActivityLevel } from "../schemas/calorie";
import type { Notify } from "../App";
import ModuleIcon from "./ModuleIcon";

type Props = {
    onCalculated: (demographics: CalorieRequest, result: CalorieResponse) => void;
    onInvalidated: () => void;
    notify: Notify;
};

const CM_PER_INCH = 2.54;
const KG_PER_POUND = 0.45359237;
const roundedInput = (value: number) => String(Math.round(value * 10) / 10);

function UnitSwitch({ label, metric, imperial, checked, onClick }: {
    label: string; metric: string; imperial: string; checked: boolean; onClick: () => void;
}) {
    return <button type="button" className="unit-switch" role="switch" aria-label={`${label} in US units`}
        aria-checked={checked} onClick={onClick}>
        <span className={!checked ? "active-unit" : ""}>{metric}</span>
        <span className="unit-switch-track" aria-hidden="true"><span /></span>
        <span className={checked ? "active-unit" : ""}>{imperial}</span>
    </button>;
}

export default function CalorieCalculator({ onCalculated, onInvalidated, notify }: Props) {
    const [age, setAge] = useState("");
    const [sex, setSex] = useState<"male" | "female">("male");
    const [height, setHeight] = useState("");
    const [heightFeet, setHeightFeet] = useState("");
    const [heightInches, setHeightInches] = useState("");
    const [heightInUS, setHeightInUS] = useState(false);
    const [weight, setWeight] = useState("");
    const [weightPounds, setWeightPounds] = useState("");
    const [weightInUS, setWeightInUS] = useState(false);
    const [activity, setActivity] = useState<ActivityLevel>("moderate");
    const [result, setResult] = useState<CalorieResponse | null>(null);
    const [loading, setLoading] = useState(false);
    const requestId = useRef(0);

    function invalidate() {
        requestId.current++;
        setLoading(false);
        setResult(null);
        onInvalidated();
    }

    function changed(setter: (value: string) => void, value: string) {
        setter(value);
        invalidate();
    }

    function toggleHeightUnit() {
        if (heightInUS) {
            const feet = Number(heightFeet);
            const inches = Number(heightInches);
            setHeight(heightFeet !== "" && heightInches !== "" && Number.isFinite(feet + inches)
                ? roundedInput((feet * 12 + inches) * CM_PER_INCH) : "");
        } else if (height !== "") {
            const totalTenths = Math.round(Number(height) / CM_PER_INCH * 10);
            const feet = Math.floor(totalTenths / 120);
            setHeightFeet(String(feet));
            setHeightInches(String((totalTenths - feet * 120) / 10));
        } else {
            setHeightFeet("");
            setHeightInches("");
        }
        setHeightInUS(!heightInUS);
        invalidate();
    }

    function toggleWeightUnit() {
        if (weightInUS) {
            setWeight(weightPounds !== "" ? roundedInput(Number(weightPounds) * KG_PER_POUND) : "");
        } else {
            setWeightPounds(weight !== "" ? roundedInput(Number(weight) / KG_PER_POUND) : "");
        }
        setWeightInUS(!weightInUS);
        invalidate();
    }

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        const currentRequest = ++requestId.current;
        setResult(null);
        onInvalidated();
        const convertedHeightCm = heightInUS
            ? (Number(heightFeet) * 12 + Number(heightInches)) * CM_PER_INCH
            : Number(height);
        const convertedWeightKg = weightInUS ? Number(weightPounds) * KG_PER_POUND : Number(weight);
        // A one-decimal US display can round a metric boundary slightly outward.
        if (!Number.isFinite(convertedHeightCm) || convertedHeightCm < (heightInUS ? 119.8 : 120) || convertedHeightCm > (heightInUS ? 220.2 : 220)) {
            notify("Height must be between 120 and 220 cm (about 3 ft 11 in to 7 ft 3 in).");
            return;
        }
        if (!Number.isFinite(convertedWeightKg) || convertedWeightKg < (weightInUS ? 49.95 : 50) || convertedWeightKg > (weightInUS ? 200.05 : 200)) {
            notify("Weight must be between 50 and 200 kg (about 110 to 441 lb).");
            return;
        }
        const heightCm = Math.min(220, Math.max(120, convertedHeightCm));
        const weightKg = Math.min(200, Math.max(50, convertedWeightKg));
        const demographics: CalorieRequest = {
            age: Number(age), sex, height_cm: heightCm,
            weight_kg: weightKg, activity_level: activity,
        };
        setLoading(true);
        try {
            const response = await calculateCalories(demographics);
            if (currentRequest === requestId.current) {
                setResult(response);
                onCalculated(demographics, response);
            }
        } catch (error) {
            if (currentRequest === requestId.current) notify(errorMessage(error));
        } finally {
            if (currentRequest === requestId.current) setLoading(false);
        }
    }

    return (
        <section className="module-card calorie-card" aria-labelledby="calorie-heading">
            <div className="section-heading">
                <div className="section-icon green-icon"><ModuleIcon name="calorie" /></div>
                <div><p className="eyebrow">START HERE</p><h2 id="calorie-heading">Calorie Calculator</h2></div>
            </div>
            <p className="module-intro">Get a daily energy estimate to unlock your personalized plan.</p>
            <form onSubmit={handleSubmit} className="form-grid">
                <label className="field">Age <span>years</span>
                    <input type="number" inputMode="numeric" min="18" max="80" required value={age} onChange={(e) => changed(setAge, e.target.value)} placeholder="e.g. 28" />
                </label>
                <label className="field">Sex
                    <select value={sex} onChange={(e) => changed((value) => setSex(value as "male" | "female"), e.target.value)}><option value="female">Female</option><option value="male">Male</option></select>
                </label>
                <div className="field measurement-field height-field">
                    <div className="measurement-heading"><span>Height</span></div>
                    <div className="measurement-input-row">
                        {heightInUS ? <div className="imperial-height-fields">
                            <label className="subfield">Feet<input type="number" inputMode="numeric" min="3" max="7" step="1" required value={heightFeet} onChange={(e) => changed(setHeightFeet, e.target.value)} placeholder="e.g. 5" /></label>
                            <label className="subfield">Inches<input type="number" inputMode="decimal" min="0" max="11.99" step="any" required value={heightInches} onChange={(e) => changed(setHeightInches, e.target.value)} placeholder="e.g. 5" /></label>
                        </div> : <input type="number" aria-label="Height in centimeters" inputMode="decimal" min="120" max="220" step="any" required value={height} onChange={(e) => changed(setHeight, e.target.value)} placeholder="e.g. 165" />}
                        <UnitSwitch label="Height" metric="cm" imperial="ft + in" checked={heightInUS} onClick={toggleHeightUnit} />
                    </div>
                </div>
                <div className="field measurement-field weight-field">
                    <div className="measurement-heading"><span>Weight</span></div>
                    <div className="measurement-input-row">
                        {weightInUS ? <input type="number" aria-label="Weight in pounds" inputMode="decimal" min="0.01" step="any" required value={weightPounds} onChange={(e) => changed(setWeightPounds, e.target.value)} placeholder="e.g. 150" />
                            : <input type="number" aria-label="Weight in kilograms" inputMode="decimal" min="50" max="200" step="any" required value={weight} onChange={(e) => changed(setWeight, e.target.value)} placeholder="e.g. 68" />}
                        <UnitSwitch label="Weight" metric="kg" imperial="lb" checked={weightInUS} onClick={toggleWeightUnit} />
                    </div>
                </div>
                <label className="field activity-field">Activity Level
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
            <div className="calorie-result" aria-live="polite">
                <div className="calorie-result-grid">
                    {([
                        ["Estimated maintenance", result?.maintenance_calories, "Maintain your current weight"],
                        ["Mild weight loss", result?.mild_weight_loss, "Gentle daily calorie reduction"],
                        ["Gradual weight loss", result?.gradual_weight_loss, "Moderate daily calorie reduction"],
                        ["Aggressive weight loss", result?.aggressive_weight_loss, "Larger daily calorie reduction"],
                    ] as const).map(([label, calories, caption]) => <div className="calorie-estimate-card" key={label}>
                        <p className="result-label">{label}</p>
                        <div className="calorie-estimate-value">
                            <strong>{calories === undefined ? "-" : calories === null ? "Unavailable" : calories.toLocaleString()}</strong>
                            {calories != null && <span>kcal / day</span>}
                        </div>
                        <p className="estimate-caption">{caption}</p>
                    </div>)}
                </div>
                {result && <small>Estimates only. Plan target availability is checked after generation.</small>}
            </div>
        </section>
    );
}
