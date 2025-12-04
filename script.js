const API_BASE = "http://127.0.0.1:5000";

const cityInput = document.getElementById("cityInput");
const searchBtn = document.getElementById("searchBtn");
const errorMsg = document.getElementById("errorMsg");

const currentCard = document.getElementById("currentCard");
const forecastCard = document.getElementById("forecastCard");
const tipsCard = document.getElementById("tipsCard");

const locationName = document.getElementById("locationName");
const conditionText = document.getElementById("conditionText");
const temperature = document.getElementById("temperature");
const humidity = document.getElementById("humidity");
const windSpeed = document.getElementById("windSpeed");
const description = document.getElementById("description");

const forecastList = document.getElementById("forecastList");
const tipsList = document.getElementById("tipsList");

async function fetchWeather(city) {
    try {
        errorMsg.textContent = "";
        currentCard.style.display = "none";
        forecastCard.style.display = "none";
        tipsCard.style.display = "none";

        const response = await fetch(`${API_BASE}/api/weather?city=${encodeURIComponent(city)}`);
        const data = await response.json();

        if (!response.ok || data.error) {
            errorMsg.textContent = data.error || "Something went wrong.";
            return;
        }

        // Fill current weather
        locationName.textContent = `${data.city}, ${data.country}`;
        conditionText.textContent = data.current.condition;
        temperature.textContent = Math.round(data.current.temperature);
        humidity.textContent = data.current.humidity;
        windSpeed.textContent = data.current.wind_speed;
        description.textContent = data.current.description;

        currentCard.style.display = "block";

        // Fill forecast
        forecastList.innerHTML = "";
        data.forecast.forEach(item => {
            const div = document.createElement("div");
            div.className = "forecast-item";

            const left = document.createElement("span");
            left.textContent = item.datetime;

            const right = document.createElement("span");
            right.textContent = `${Math.round(item.temp)}°C • ${item.condition}`;

            div.appendChild(left);
            div.appendChild(right);
            forecastList.appendChild(div);
        });

        if (data.forecast.length > 0) {
            forecastCard.style.display = "block";
        }

        // Fill tips
        tipsList.innerHTML = "";
        data.suggestions.forEach(tip => {
            const li = document.createElement("li");
            li.textContent = tip;
            tipsList.appendChild(li);
        });

        if (data.suggestions.length > 0) {
            tipsCard.style.display = "block";
        }

    } catch (err) {
        console.error(err);
        errorMsg.textContent = "Unable to reach server. Check if backend is running.";
    }
}

function handleSearch() {
    const city = cityInput.value.trim();
    if (!city) {
        errorMsg.textContent = "Please enter a city name.";
        return;
    }
    fetchWeather(city);
}

// Button click
searchBtn.addEventListener("click", handleSearch);

// Enter key
cityInput.addEventListener("keyup", (e) => {
    if (e.key === "Enter") {
        handleSearch();
    }
});
