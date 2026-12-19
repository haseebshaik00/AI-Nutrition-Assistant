import { useEffect, useState } from "react";

function App() {
  const [status, setStatus] = useState("Connecting...");

  useEffect(() => {
    fetch(`${import.meta.env.VITE_API_URL}/api/health`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("API request failed");
        }

        return response.json();
      })
      .then((data) => setStatus(data.message))
      .catch(() => setStatus("Backend unavailable"));
  }, []);

  return (
    <main>
      <h1>AI Nutrition Assistant</h1>
      <p>{status}</p>
    </main>
  );
}

export default App;