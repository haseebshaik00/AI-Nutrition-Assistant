import { useRef, useState } from "react";
import type { FormEvent } from "react";
import { predictWorkout } from "../services/calfit";
import { errorMessage } from "../services/api";
import type { WorkoutInput, WorkoutPrediction } from "../schemas/calfit";
import type { Notify } from "../App";
import "./CalFit.css";

type Props = { notify: Notify };
type FieldName = Exclude<keyof WorkoutInput, "gender">;

const INITIAL: Record<FieldName, string> = {
    age: "30", height_cm: "170", weight_kg: "70", duration_min: "30",
    heart_rate_bpm: "120", body_temp_c: "38.5",
};

export default function CalFit({ notify }: Props) {
    const [gender, setGender] = useState<WorkoutInput["gender"]>("male");
    const [fields, setFields] = useState(INITIAL);
    const [prediction, setPrediction] = useState<WorkoutPrediction | null>(null);
    const [loading, setLoading] = useState(false);
    const requestId = useRef(0);

    function invalidate() {
        requestId.current += 1;
        setPrediction(null);
        setLoading(false);
    }

    function update(name: FieldName, value: string) {
        setFields((current) => ({ ...current, [name]: value }));
        invalidate();
    }

    async function submit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        const currentRequest = ++requestId.current;
        setLoading(true);
        setPrediction(null);
        const input: WorkoutInput = {
            gender, age: Number(fields.age), height_cm: Number(fields.height_cm),
            weight_kg: Number(fields.weight_kg), duration_min: Number(fields.duration_min),
            heart_rate_bpm: Number(fields.heart_rate_bpm), body_temp_c: Number(fields.body_temp_c),
        };
        try {
            const result = await predictWorkout(input);
            if (currentRequest === requestId.current) setPrediction(result);
        } catch (error) {
            if (currentRequest === requestId.current) notify(errorMessage(error));
        } finally {
            if (currentRequest === requestId.current) setLoading(false);
        }
    }

    return <div className="calfit-layout">
        <div className="calfit-hero">
            <div className="calfit-hero-copy">
                <span className="calfit-kicker">CALFIT · WORKOUT ENERGY</span>
                <h1>Understand the energy behind your movement.</h1>
                <p>Estimate calories burned during one workout from your measurements and exercise signals. CalFit includes a prediction range to show model uncertainty.</p>
            </div>
            <div className="calfit-hero-art" aria-hidden="true"><span className="calfit-orbit orbit-one"/><span className="calfit-orbit orbit-two"/><span className="calfit-art-center">↗</span></div>
        </div>

        <section className="module-card calfit-form-card" aria-labelledby="calfit-form-heading">
            <div className="calfit-section-heading"><span className="calfit-section-number">01</span><div><p className="eyebrow">YOUR WORKOUT</p><h2 id="calfit-form-heading">Enter your details</h2></div></div>
            <p className="module-intro">Use measurements recorded during the workout. The defaults are examples you can replace.</p>
            <form className="calfit-form" onSubmit={submit}>
                <label className="field">Sex recorded in the study
                    <select value={gender} onChange={(event) => { setGender(event.target.value as WorkoutInput["gender"]); invalidate(); }}>
                        <option value="male">Male</option><option value="female">Female</option>
                    </select>
                </label>
                <label className="field">Age <span>years</span>
                    <input type="number" min="18" max="80" step="1" required value={fields.age} onChange={(event) => update("age", event.target.value)} />
                </label>
                <label className="field">Height <span>cm</span>
                    <input type="number" min="140" max="200" step="any" required value={fields.height_cm} onChange={(event) => update("height_cm", event.target.value)} />
                </label>
                <label className="field">Weight <span>kg</span>
                    <input type="number" min="40" max="120" step="any" required value={fields.weight_kg} onChange={(event) => update("weight_kg", event.target.value)} />
                </label>
                <label className="field">Duration <span>minutes</span>
                    <input type="number" min="5" max="120" step="any" required value={fields.duration_min} onChange={(event) => update("duration_min", event.target.value)} />
                </label>
                <label className="field">Heart rate <span>beats/min</span>
                    <input type="number" min="60" max="200" step="any" required value={fields.heart_rate_bpm} onChange={(event) => update("heart_rate_bpm", event.target.value)} />
                </label>
                <label className="field">Body temperature <span>°C</span>
                    <input type="number" min="35" max="41" step="any" required value={fields.body_temp_c} onChange={(event) => update("body_temp_c", event.target.value)} />
                </label>
                <div className="calfit-form-action"><button className="primary-button" disabled={loading} type="submit">{loading ? "Estimating workout…" : "Estimate calories burned"}<span aria-hidden="true">→</span></button><p>Uses the exercise measurements entered above.</p></div>
            </form>
        </section>

        <section className="module-card calfit-result-card" aria-labelledby="calfit-result-heading" aria-live="polite">
            <div className="calfit-section-heading"><span className="calfit-section-number">02</span><div><p className="eyebrow">CALFIT ESTIMATE</p><h2 id="calfit-result-heading">Your workout result</h2></div></div>
            {prediction ? <div className="calfit-result">
                <div className="calfit-estimate"><span>Estimated calories burned</span><strong>{prediction.estimate_kcal.toFixed(1)} <small>kcal</small></strong><p>For this workout</p></div>
                <div className="calfit-range"><div className="calfit-range-top"><span>95% prediction range</span><strong>{prediction.lower_kcal.toFixed(1)}–{prediction.upper_kcal.toFixed(1)} kcal</strong></div><div className="calfit-range-track"><span /></div><div className="calfit-range-ends"><span>{prediction.lower_kcal.toFixed(1)}</span><span>{prediction.upper_kcal.toFixed(1)}</span></div></div>
                <div className="calfit-evidence"><div><strong>{Math.round(prediction.nominal_coverage * 100)}%</strong><span>Target coverage</span></div><div><strong>{(prediction.holdout_coverage * 100).toFixed(1)}%</strong><span>Observed on held out data</span></div></div>
                <p className="calfit-model-note">{prediction.model}. Trained on {prediction.training_samples.toLocaleString()} records, calibrated on {prediction.calibration_samples.toLocaleString()}, and checked on {prediction.holdout_samples.toLocaleString()} held out records.</p>
            </div> : <div className="calfit-empty"><span aria-hidden="true">↗</span><h3>{loading ? "Calculating your range…" : "A clearer view of every workout"}</h3><p>{loading ? "Training the model may take a moment on the first request." : "Enter your workout details to see an estimate and its prediction range."}</p></div>}
            <p className="calfit-disclaimer">Research estimate for a single workout. The interval describes performance on the study dataset and may not reflect uncertainty for every person or activity. It does not change your daily nutrition target.</p>
        </section>
    </div>;
}
