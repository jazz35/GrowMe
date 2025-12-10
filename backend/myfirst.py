import os
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI


myfirst = Flask(__name__)
CORS(myfirst)

print("OPENAI_API_KEY detected:", os.getenv("OPENAI_API_KEY") is not None)


try:
    OPENAI_AVAILABLE = True
except Exception:
    OPENAI_AVAILABLE = False




def build_prompt(data: dict) -> str:
    # Basic fields
    plant = data.get("plant_name", "a plant")
    age = data.get("age_weeks")

    # Environment may be provided as a nested dict or as top-level keys (light, humidity, temperature_f, etc.)
    env = dict(data.get("environment", {})) if isinstance(data.get("environment", {}), dict) else {}
    for key in ("light", "humidity", "temperature_f", "water_frequency", "stress_signs"):
        val = data.get(key)
        if val is not None and val != "":
            env[key] = val

    goals = data.get("goals", [])

    # Allow 'problem' or other short descriptions to be appended to notes
    notes_parts = []
    if data.get("notes"):
        notes_parts.append(data.get("notes"))
    if data.get("problem"):
        notes_parts.append("Problem: " + str(data.get("problem")))
    if data.get("stress_signs"):
        notes_parts.append("Stress signs: " + str(data.get("stress_signs")))
    notes = " \n".join(notes_parts)

    prompt = (
        f"Create a practical, step-by-step care regimen for {plant}."
        f"{' Age: ' + str(age) + ' weeks.' if age is not None else ''} "
        f"Environment: {json.dumps(env)}. Goals: {', '.join(goals) if goals else 'general healthy growth'}."
        f" Include watering schedule, light needs, temperature range in fahrenheit, humidity, soil/fertilizer, "
        f"pest watch tips, and a weekly checklist. Keep steps short and actionable. {('Notes: ' + notes) if notes else ''}"
    )
    return prompt

from openai import OpenAI

def generate_regimen_with_openai(prompt: str) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a plant-care expert."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=800
    )
    return response.choices[0].message.content.strip()


   


def generate_regimen_rulebased(data: dict) -> str:
    # Simple fallback generator if OpenAI is not set up.
    plant = data.get("plant_name", "This plant")
    env = data.get("environment", {})
    light = env.get("light", "moderate to bright indirect light")
    temp = env.get("temperature_c", env.get("temperature_f", "stable room temperature"))
    humidity = env.get("humidity", "40-60%")
    watering = "water when the top 2-3 cm of soil is dry" if data.get("age_weeks") is None else (
        "young plants: keep evenly moist, adults: allow slight drying between waterings"
    )
    fertilizer = "balanced houseplant fertilizer once a month during growth season"
    regimen = (
        f"{plant} care regimen:\n\n"
        f"- Light: {light}.\n"
        f"- Temperature: {temp}.\n"
        f"- Humidity: {humidity}.\n"
        f"- Watering: {watering}.\n"
        f"- Soil & Fertilizer: {fertilizer}.\n"
        f"- Pestwatch: inspect leaves weekly, remove pests by hand or use insecticidal soap if needed.\n"
        f"\nWeekly checklist:\n1) Check soil moisture\n2) Rotate plant for even light\n3) Remove dead leaves\n"
    )
    return regimen

@myfirst.route("/api/regimen", methods=["POST"])
def create_regimen():
    try:
        data = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400

    if not isinstance(data, dict):
        return jsonify({"error": "JSON body must be an object"}), 400

    prompt = build_prompt(data)
    try:
        if OPENAI_AVAILABLE and os.getenv("OPENAI_API_KEY"):
            try:
                text = generate_regimen_with_openai(prompt)
                source = "openai"
            except Exception as openai_error:
                # If OpenAI fails (quota, rate limit, auth error), fall back to rule-based
                print(f"Warning: OpenAI failed, falling back to rule-based. Error: {openai_error}")
                text = generate_regimen_rulebased(data)
                source = "rule-based (OpenAI unavailable)"
        else:
            text = generate_regimen_rulebased(data)
            source = "rule-based"
    except Exception as e:
        return jsonify({"error": "generation_failed", "details": str(e)}), 500

    return jsonify({
        "source": source,
        "regimen_text": text,
    }), 200

@myfirst.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    myfirst.run(host="0.0.0.0", port=port, debug=os.getenv("FLASK_DEBUG", "0") == "1")

def main():
    print("Welcome to GrowMe")
    
