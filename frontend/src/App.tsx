import { useCallback, useState } from "react";
import CalorieCalculator from "./components/CalorieCalculator";
import FoodNutrition from "./components/FoodNutrition";
import DietPlan from "./components/DietPlan";
import type { CalorieRequest, CalorieResponse } from "./schemas/calorie";
import "./App.css";

export type Notify = (message: string) => void;
type Calculation = { demographics: CalorieRequest; result: CalorieResponse };

function App() {
    const [calculation, setCalculation] = useState<Calculation | null>(null);
    const [toasts, setToasts] = useState<{ id: number; message: string }[]>([]);

    const notify: Notify = useCallback((message) => {
        const id = Date.now() + Math.random();
        setToasts((items) => [...items, { id, message }]);
        window.setTimeout(() => setToasts((items) => items.filter((item) => item.id !== id)), 6000);
    }, []);

    return (
        <div className="app-shell min-h-screen">
            <header className="app-header">
                <div className="brand-mark" aria-hidden="true">
                    <svg viewBox="0 0 32 32" fill="none"><path d="M25 6C14 6 7 11 7 20c0 4 3 7 7 7 9 0 13-9 11-21Z" stroke="currentColor" strokeWidth="2"/><path d="M8 25c4-7 8-11 16-14" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/></svg>
                </div>
                <div>
                    <div className="brand-name">Nourish<span>AI</span></div>
                    <p className="brand-tagline">AI-powered Nutrition Guidance</p>
                </div>
                <div className="header-note">A clearer way to eat well <span aria-hidden="true">✦</span></div>
                <a className="github-link" href="https://github.com/haseebshaik00/AI-Nutrition-Assistant"
                    target="_blank" rel="noopener noreferrer" aria-label="View NourishAI on GitHub">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                        <path d="M9 19c-4.3 1.4-4.3-2.5-6-3" />
                        <path d="M15 22v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 19 4.77 5.07 5.07 0 0 0 18.91 1S17.73.65 15 2.48a13.38 13.38 0 0 0-7 0C5.27.65 4.09 1 4.09 1A5.07 5.07 0 0 0 4 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 8 18.13V22" />
                    </svg>
                </a>
            </header>

            <main className="dashboard-grid">
                <div className="left-column">
                    <div className="module-guides" aria-label="How NourishAI works">
                        <article className="module-guide guide-calorie">
                            <span className="guide-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/><circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/></svg></span>
                            <div className="guide-title-row"><span className="guide-step">01</span><h3>Find your daily target</h3></div>
                            <p>Enter your details to estimate maintenance calories and weight loss options.</p>
                        </article>
                        <article className="module-guide guide-nutrition">
                            <span className="guide-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d="M12 8c-2.1-2-6.5-1.6-7.8 2.3-1.5 4.5 1.4 10.2 4.7 10.2 1.1 0 2-.5 3.1-.5s2 .5 3.1.5c3.3 0 6.2-5.7 4.7-10.2C18.5 6.4 14.1 6 12 8Z"/><path d="M12 8c0-2.4 1.1-4.3 3-5"/><path d="M12 7c-1.4-2.3-3.4-2.7-5-2.5"/></svg></span>
                            <div className="guide-title-row"><span className="guide-step">02</span><h3>Explore any food</h3></div>
                            <p>Look up nutrients and get a clear explanation of how a food fits your day.</p>
                        </article>
                        <article className="module-guide guide-diet">
                            <span className="guide-icon" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><rect x="5" y="4" width="14" height="16" rx="2"/><path d="M9 4.5h6M9 10h6M9 14h4"/><path d="m15 16 1.5 1.5L19 15"/></svg></span>
                            <div className="guide-title-row"><span className="guide-step">03</span><h3>Build your meal plan</h3></div>
                            <p>Use your calorie profile and preferences to create a personalized daily plan.</p>
                        </article>
                    </div>
                    <div className="module-columns">
                        <CalorieCalculator
                            onCalculated={(demographics, result) => setCalculation({ demographics, result })}
                            onInvalidated={() => setCalculation(null)}
                            notify={notify}
                        />
                        <FoodNutrition notify={notify} />
                    </div>
                </div>
                <DietPlan key={calculation ? JSON.stringify(calculation.demographics) : "locked"}
                    calculation={calculation} notify={notify} />
            </main>

            <footer className="app-footer">Personalized guidance, grounded in real food data. <span>For informational use only.</span></footer>
            <div className="toast-stack" aria-live="polite">
                {toasts.map(({ id, message }) => (
                    <div className="toast" role="alert" key={id}>
                        <span aria-hidden="true">!</span><p>{message}</p>
                        <button type="button" aria-label="Dismiss notification" onClick={() => setToasts((items) => items.filter((item) => item.id !== id))}>×</button>
                    </div>
                ))}
            </div>
        </div>
    );
}

export default App;
