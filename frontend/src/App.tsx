import { useCallback, useState } from "react";
import CalorieCalculator from "./components/CalorieCalculator";
import FoodNutrition from "./components/FoodNutrition";
import DietPlan from "./components/DietPlan";
import CalFit from "./components/CalFit";
import ModuleIcon from "./components/ModuleIcon";
import type { CalorieRequest, CalorieResponse } from "./schemas/calorie";
import "./App.css";

export type Notify = (message: string) => void;
type Calculation = { demographics: CalorieRequest; result: CalorieResponse };

function App() {
    const [calculation, setCalculation] = useState<Calculation | null>(null);
    const [activeTab, setActiveTab] = useState<"nutrition" | "calfit">("nutrition");
    const [toasts, setToasts] = useState<{ id: number; message: string }[]>([]);

    const notify: Notify = useCallback((message) => {
        const id = Date.now() + Math.random();
        setToasts((items) => [...items, { id, message }]);
        window.setTimeout(() => setToasts((items) => items.filter((item) => item.id !== id)), 6000);
    }, []);

    function handleTabKeyDown(event: React.KeyboardEvent<HTMLDivElement>) {
        const next = event.key === "ArrowRight" ? "calfit"
            : event.key === "ArrowLeft" ? "nutrition"
            : event.key === "Home" ? "nutrition"
            : event.key === "End" ? "calfit" : null;
        if (next) {
            event.preventDefault();
            setActiveTab(next);
            document.getElementById(`tab-${next}`)?.focus();
        }
    }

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
                <nav className="workspace-nav" aria-label="NourishAI sections">
                    <div className="workspace-tabs" role="tablist" aria-label="NourishAI sections" onKeyDown={handleTabKeyDown}>
                        <button id="tab-nutrition" type="button" role="tab" aria-controls="panel-nutrition" aria-selected={activeTab === "nutrition"} tabIndex={activeTab === "nutrition" ? 0 : -1} onClick={() => setActiveTab("nutrition")}>Nutrition Analysis</button>
                        <button id="tab-calfit" type="button" role="tab" aria-controls="panel-calfit" aria-selected={activeTab === "calfit"} tabIndex={activeTab === "calfit" ? 0 : -1} onClick={() => setActiveTab("calfit")}>CalFit</button>
                    </div>
                </nav>
                <div className="header-note">A clearer way to eat well <span aria-hidden="true">✦</span></div>
                <a className="github-link" href="https://github.com/haseebshaik00/AI-Nutrition-Assistant"
                    target="_blank" rel="noopener noreferrer" aria-label="View NourishAI on GitHub">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                        <path d="M9 19c-4.3 1.4-4.3-2.5-6-3" />
                        <path d="M15 22v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 19 4.77 5.07 5.07 0 0 0 18.91 1S17.73.65 15 2.48a13.38 13.38 0 0 0-7 0C5.27.65 4.09 1 4.09 1A5.07 5.07 0 0 0 4 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 8 18.13V22" />
                    </svg>
                </a>
            </header>

            <main id="panel-nutrition" role="tabpanel" aria-labelledby="tab-nutrition" className="dashboard-grid" hidden={activeTab !== "nutrition"}>
                <div className="left-column">
                    <div className="module-guides" aria-label="How NourishAI works">
                        <article className="module-guide guide-calorie">
                            <span className="guide-icon"><ModuleIcon name="calorie" /></span>
                            <div className="guide-title-row"><span className="guide-step">01</span><h3>Find your daily target</h3></div>
                            <p>Enter your details to estimate maintenance calories and weight loss options.</p>
                        </article>
                        <article className="module-guide guide-nutrition">
                            <span className="guide-icon"><ModuleIcon name="nutrition" /></span>
                            <div className="guide-title-row"><span className="guide-step">02</span><h3>Explore any food</h3></div>
                            <p>Look up nutrients and get a clear explanation of how a food fits your day.</p>
                        </article>
                        <article className="module-guide guide-diet">
                            <span className="guide-icon"><ModuleIcon name="diet" /></span>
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
            <main id="panel-calfit" role="tabpanel" aria-labelledby="tab-calfit" className="calfit-page" hidden={activeTab !== "calfit"}>
                <CalFit notify={notify} />
            </main>

            <footer className="app-footer">{activeTab === "calfit" ? "Workout estimates grounded in the CalFit research dataset." : "Personalized guidance, grounded in real food data."} <span>For informational use only.</span></footer>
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
