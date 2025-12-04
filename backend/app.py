from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

# 🔑 Replace this with your actual OpenWeatherMap API key
API_KEY = "951682c682f69182f1fa482c9fd34241"
BASE_URL = "https://api.openweathermap.org/data/2.5"


def build_suggestion(temp_c, condition, humidity, wind_speed):
    tips = []

    # Temperature based
    if temp_c <= 15:
        tips.append("Wear a jacket or hoodie. It's quite cool outside.")
    elif temp_c >= 32:
        tips.append("It's very hot. Wear light cotton clothes and drink more water.")

    # Condition based
    cond_lower = condition.lower()
    if "rain" in cond_lower or "drizzle" in cond_lower:
        tips.append("Carry an umbrella or raincoat. Roads may be slippery.")
    elif "snow" in cond_lower:
        tips.append("Wear warm layers, gloves and shoes with good grip.")
    elif "clear" in cond_lower:
        tips.append("Nice clear sky. Great time for outdoor activities.")

    # Humidity based
    if humidity >= 70:
        tips.append("High humidity — it may feel hotter than the actual temperature.")
    elif humidity <= 30:
        tips.append("The air is dry. Use moisturizer and stay hydrated.")

    # Wind based
    if wind_speed >= 10:
        tips.append("It's windy — be careful if you're riding a bike or two-wheeler.")

    if not tips:
        tips.append("Weather looks normal. A regular outfit is fine today.")

    return tips


@app.route("/api/weather", methods=["GET"])
def get_weather():
    city = request.args.get("city")
    if not city:
        return jsonify({"error": "City parameter is required"}), 400

    try:
        # Current weather
        current_url = f"{BASE_URL}/weather?q={city}&appid={API_KEY}&units=metric"
        current_response = requests.get(current_url)
        current_data = current_response.json()

        if current_response.status_code != 200:
            return jsonify({"error": current_data.get("message", "City not found")}), current_response.status_code

        # Forecast (next 5 time slots)
        forecast_url = f"{BASE_URL}/forecast?q={city}&appid={API_KEY}&units=metric"
        forecast_response = requests.get(forecast_url)
        forecast_data = forecast_response.json()

        temp = current_data["main"]["temp"]
        humidity = current_data["main"]["humidity"]
        condition = current_data["weather"][0]["main"]
        description = current_data["weather"][0]["description"]
        wind_speed = current_data["wind"]["speed"]

        suggestions = build_suggestion(temp, condition, humidity, wind_speed)

        forecast_list = []
        for item in forecast_data.get("list", [])[:5]:
            forecast_list.append({
                "datetime": item["dt_txt"],
                "temp": item["main"]["temp"],
                "condition": item["weather"][0]["main"],
                "description": item["weather"][0]["description"]
            })

        result = {
            "city": current_data["name"],
            "country": current_data["sys"]["country"],
            "current": {
                "temperature": temp,
                "humidity": humidity,
                "condition": condition,
                "description": description,
                "wind_speed": wind_speed
            },
            "forecast": forecast_list,
            "suggestions": suggestions
        }

        return jsonify(result)
    except Exception as e:
        return jsonify({
            "error": "Something went wrong on the server.",
            "details": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
