import { useState } from "react";

function App() {
  const [form, setForm] = useState({});
  const [regimen, setRegimen] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const res = await fetch("http://127.0.0.1:5000/api/regimen", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form),
      });
      const data = await res.json();

      if (res.ok) setRegimen(data.regimen_text);
      else setError(data.error || "Something went wrong");
    } catch (err) {
      setError("Could not connect to server: " + err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app">
      <h1> 🌸GrowMe!🌸</h1>
      <h2>Welcome to your personal plant care assistant!🎋</h2>
      <form onSubmit={handleSubmit}>
        <input name="plant_name" placeholder="Plant name" onChange={handleChange} />
        <input name="problem" placeholder="Problem" onChange={handleChange} />
        <input name="age_weeks" placeholder="Age (weeks)" onChange={handleChange} />
        <input name="light" placeholder="Light" onChange={handleChange} />
        <input name="humidity" placeholder="Humidity" onChange={handleChange} />
        <input name="temperature_f" placeholder="Temperature (°F)" onChange={handleChange} />
        <input name ="water_frequency" placeholder="Water Frequency" onChange={handleChange} />
        <input name="stress_signs" placeholder="Signs of stress" onChange={handleChange} />
        <input name="notes" placeholder="Additional Notes" onChange={handleChange} />
        <button type="submit" disabled={loading}>
          {loading ? "Generating..." : "Show me my Regimen!"}
        </button>
      </form>

      {error && <p style={{ color: "red" }}>{error}</p>}
      {regimen && (
        <div className="result">
          <h3>Care Regimen</h3>
          <pre className="result">{regimen}</pre>
        </div>
      )}
    </div>
  );
}

export default App;
