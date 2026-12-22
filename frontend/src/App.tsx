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
            </header>

            <main className="dashboard-grid">
                <div className="left-column">
                    <CalorieCalculator
                        onCalculated={(demographics, result) => setCalculation({ demographics, result })}
                        onInvalidated={() => setCalculation(null)}
                        notify={notify}
                    />
                    <FoodNutrition notify={notify} />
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
