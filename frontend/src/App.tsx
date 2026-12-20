import { useState } from "react";

import CalorieCalculator from "./components/CalorieCalculator";
import FoodNutrition from "./components/FoodNutrition";

import "./App.css";

type View = "home" | "calories" | "nutrition";


function App() {

    const [view, setView] = useState<View>("home");

    return (
        <div>

            {view === "home" ? (
                <>
                    <h1>AI Nutrition Assistant</h1>

                    <button onClick={() => setView("nutrition")}>
                        Know Food's Nutrition
                    </button>

                    <button onClick={() => setView("calories")}>
                        Calorie Calculator
                    </button>
                </>
            ) : (
                <>
                    <button onClick={() => setView("home")}>
                        Back to Home
                    </button>

                    {view === "calories" && <CalorieCalculator />}
                    {view === "nutrition" && <FoodNutrition />}
                </>
            )}

        </div>
    );
}

export default App;